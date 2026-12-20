// JustGrade in the browser: answers the page's /api/... calls locally, so the
// interface is the same one the Windows app uses. Grading runs in Web Workers
// on this computer; files, rosters and scores never leave it. The last session
// is kept in this browser's own storage (IndexedDB) until the next batch, for
// 30 days at most, or until "Forget" is clicked.
(function () {
  'use strict';
  const VERSION = window.APP_VERSION;   // set once, in index.html
  const KEEP_DAYS = 30;
  const realFetch = window.fetch.bind(window);
  let enginePromise = null;
  const engine = () => (enginePromise ||= import('./engine.mjs'));
  let excelPromise = null;
  const loadExcel = () => (excelPromise ||= new Promise((res, rej) => {
    if (window.ExcelJS) return res(window.ExcelJS);
    const s = document.createElement('script');
    s.src = 'lib/exceljs.min.js'; s.onload = () => res(window.ExcelJS); s.onerror = () => rej(new Error('could not load the Excel library'));
    document.head.appendChild(s);
  }));

  // ---------- storage (IndexedDB) ----------
  let dbp = null;
  function db() {
    return dbp ||= new Promise((res, rej) => {
      const r = indexedDB.open('justgrade', 1);
      r.onupgradeneeded = () => { r.result.createObjectStore('runs'); r.result.createObjectStore('overlays'); };
      r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
    });
  }
  async function tx(stores, mode, fn) {
    const d = await db();
    return new Promise((res, rej) => {
      const t = d.transaction(stores, mode);
      let out;
      Promise.resolve(fn(...stores.map(s => t.objectStore(s)))).then(v => { out = v; });
      t.oncomplete = () => res(out); t.onerror = () => rej(t.error); t.onabort = () => rej(t.error);
    });
  }
  const req = r => new Promise((res, rej) => { r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  async function clearAll() { try { await tx(['runs', 'overlays'], 'readwrite', (a, b) => { a.clear(); b.clear(); }); } catch (e) {} }
  async function getRun(id) { return tx(['runs'], 'readonly', s => req(s.get(id))); }
  async function latestRun() {
    const all = await tx(['runs'], 'readonly', s => req(s.getAll()));
    if (!all || !all.length) return null;
    all.sort((a, b) => (b.saved || 0) - (a.saved || 0));
    const run = all[0];
    if (Date.now() - (run.saved || 0) > KEEP_DAYS * 864e5) { await clearAll(); return null; }
    return run;
  }
  window.JustGradeForget = clearAll;

  // review images: kept as object URLs while the page is open
  const urlCache = new Map();
  window.setOverlaySrc = async function (img, runId, sheetId) {
    img.removeAttribute('src');
    const k = runId + '/' + sheetId;
    if (!urlCache.has(k)) {
      try {
        const blob = await tx(['overlays'], 'readonly', s => req(s.get(k)));
        if (blob) urlCache.set(k, URL.createObjectURL(blob));
      } catch (e) {}
    }
    if (urlCache.has(k)) img.src = urlCache.get(k);
  };

  // ---------- helpers ----------
  const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json' } });
  const newId = () => Array.from(crypto.getRandomValues(new Uint8Array(6)), b => b.toString(16).padStart(2, '0')).join('');
  async function sha256(buf) {
    if (!crypto.subtle) return null;
    const h = await crypto.subtle.digest('SHA-256', buf);
    return Array.from(new Uint8Array(h), b => b.toString(16).padStart(2, '0')).join('');
  }
  function workerCount(totalBytes) {
    const cores = navigator.hardwareConcurrency || 2;
    let n = Math.max(1, Math.min(cores - 1, 4));
    const mem = navigator.deviceMemory || 8;
    if (mem <= 4) n = Math.min(n, 2);
    if (totalBytes * n > 400e6) n = Math.max(1, Math.floor(400e6 / Math.max(totalBytes, 1)));
    return n;
  }
  function makeWorker() { return new Worker('worker.js'); }
  function call(w, msg, transfer) {
    return new Promise((res, rej) => {
      w.onmessage = ev => (ev.data.type === 'error' ? rej(new Error(ev.data.error)) : res(ev.data));
      w.onerror = ev => { ev.preventDefault && ev.preventDefault(); rej(new Error(ev.message || 'a grading worker stopped')); };
      w.postMessage(msg, transfer || []);
    });
  }

  // ---------- grading (mirrors api_grade + run_batch) ----------
  const JOBS = new Map();

  async function startGrade(fd) {
    const E = await engine();
    const keyFile = fd.get('key');
    const templateFile = fd.get('template');
    const rosterFile = fd.get('roster');
    const studentFiles = fd.getAll('students').filter(f => f && f.name);
    if (!keyFile || !keyFile.name || !studentFiles.length) return json({ error: 'An answer key and at least one student PDF are required.' }, 400);

    let sections = E.DEFAULT_SECTIONS;
    const le = String(fd.get('listening_end') || '').trim(), re = String(fd.get('reading_end') || '').trim();
    if (le && re) {
      if (!/^\d+$/.test(le) || !/^\d+$/.test(re)) return json({ error: 'The Listening and Reading question numbers must be whole numbers.' }, 400);
      if (!(1 <= +le && +le < +re && +re <= 120)) return json({ error: 'Listening must end before Reading ends, and Reading must end at Q120 or earlier.' }, 400);
      sections = [['Listening', 1, +le], ['Reading', +le + 1, +re]];
    }
    const catFields = { Vocabulary: 'cat_vocabulary', Grammar: 'cat_grammar', Skill: 'cat_skill', Function: 'cat_function' };
    const cats = Object.entries(catFields).map(([n, f]) => [n, E.parseQuestionList(String(fd.get(f) || ''))]).filter(([, s]) => s.size);
    const categories = cats.length ? Object.fromEntries(cats) : null;
    const checks = fd.getAll('secondary').map(String);

    // the same file added twice is skipped; two files with the same name are both graded
    const students = [], skipped = [], seen = new Map(), nameCounts = new Map();
    for (const f of studentFiles) {
      const buf = await f.arrayBuffer();
      const digest = await sha256(buf);
      let shown = f.name;
      if (digest && seen.has(digest)) { skipped.push({ file: shown, same_as: seen.get(digest) }); continue; }
      nameCounts.set(shown, (nameCounts.get(shown) || 0) + 1);
      if (nameCounts.get(shown) > 1) {
        const dot = shown.lastIndexOf('.');
        shown = dot > 0 ? `${shown.slice(0, dot)} (${nameCounts.get(f.name)})${shown.slice(dot)}` : `${shown} (${nameCounts.get(f.name)})`;
      }
      if (digest) seen.set(digest, shown);
      students.push({ name: shown, buf });
    }
    const meta = {
      quiz_type: String(fd.get('quiz_type') || 'alcpt'),
      test_name: String(fd.get('test_name') || '').trim().slice(0, 80),
      listening_end: sections[0][2],
      graded_at: new Date().toISOString().slice(0, 19),
    };
    const job = { status: 'running', done: 0, total: 0, message: 'Starting' };
    const jobId = newId();
    JOBS.set(jobId, job);
    runJob(job, { keyBuf: await keyFile.arrayBuffer(), tplBuf: templateFile && templateFile.name ? await templateFile.arrayBuffer() : null,
                  rosterBuf: rosterFile && rosterFile.name ? await rosterFile.arrayBuffer() : null,
                  students, sections, categories, checks, meta, skipped });
    return json({ job_id: jobId });
  }

  async function runJob(job, a) {
    const workers = [];
    try {
      const E = await engine();
      job.message = 'Loading the grader';
      const runId = newId();
      const roster = a.rosterBuf ? await E.loadRoster(await loadExcel(), a.rosterBuf) : new Map();
      job.message = 'Reading the answer key';
      const first = makeWorker(); workers.push(first);
      const k = await call(first, { type: 'key', key: a.keyBuf, template: a.tplBuf, students: a.students.map(s => s.buf) });
      const keyDecoded = k.keyDecoded;
      const tasks = [];
      a.students.forEach((s, fi) => { for (let p = 0; p < k.counts[fi]; p++) tasks.push({ idx: tasks.length, fileIdx: fi, page: p, meta: { sheet_id: 's' + String(tasks.length + 1).padStart(4, '0'), file: s.name } }); });
      job.total = tasks.length; job.done = 0; job.message = 'Grading sheets';

      await clearAll();   // only the newest batch is kept on this computer
      const overlays = [];
      if (k.overlay) overlays.push(['KEY', k.overlay]);

      const ctx = { template: k.template, key: keyDecoded.answers, sections: a.sections,
                    categories: a.categories ? Object.entries(a.categories).map(([n, s]) => [n, [...s]]) : null,
                    roster: [...roster], checks: a.checks };
      const totalBytes = a.students.reduce((n, s) => n + s.buf.byteLength, 0);
      const nW = Math.min(workerCount(totalBytes), Math.max(1, tasks.length));
      // contiguous share of pages per worker; each worker gets only the files its pages are in
      const per = Math.ceil(tasks.length / nW);
      const shares = [];
      for (let w = 0; w < nW; w++) shares.push(tasks.slice(w * per, (w + 1) * per));
      while (workers.length < shares.length) workers.push(makeWorker());

      const slots = new Array(tasks.length).fill(null);
      const runShare = async (w, share) => {
        const files = [...new Set(share.map(t => t.fileIdx))].map(fi => [fi, a.students[fi].buf.slice(0)]);
        await call(w, { type: 'init', files, ctx }, files.map(f => f[1]));
        for (const t of share) {
          let r;
          try { r = await call(w, { type: 'page', idx: t.idx, fileIdx: t.fileIdx, page: t.page, meta: t.meta }); }
          catch (e) { r = { entry: { sheet_id: t.meta.sheet_id, file: t.meta.file, page: t.page + 1, error: e.message, student_id: null, name: null }, statuses: null }; }
          slots[t.idx] = r;
          if (r.overlay) overlays.push([t.meta.sheet_id, r.overlay]);
          job.done++;
        }
      };
      await Promise.all(shares.map((sh, i) => (sh.length ? runShare(workers[i], sh) : null)));

      job.message = 'Finishing';
      const results = slots.map(s => s.entry), statusesList = slots.map(s => s.statuses);
      const result = E.finishBatch({ results, statusesList, roster, keyDecoded, sections: a.sections, categories: a.categories, checks: a.checks });
      result.run_id = runId;
      result.skipped_duplicates = a.skipped;
      result.meta = a.meta;
      // review images (JPEG); raw pixels only when this browser can't make JPEGs in a worker
      const blobs = [];
      for (const [sid, o] of overlays) blobs.push([sid, o.blob || await rawToJpeg(o.raw)]);
      await tx(['runs', 'overlays'], 'readwrite', (runs, ov) => {
        runs.put({ run_id: runId, result, edits: {}, saved: Date.now() }, runId);
        for (const [sid, b] of blobs) if (b) ov.put(b, runId + '/' + sid);
      });
      job.status = 'done'; job.result = result;
    } catch (e) {
      job.status = 'error'; job.error = (e && e.message) || String(e);
    } finally {
      workers.forEach(w => w.terminate());
    }
  }

  function rawToJpeg(px) {
    return new Promise(res => {
      const c = document.createElement('canvas'); c.width = px.width; c.height = px.height;
      c.getContext('2d').putImageData(new ImageData(px.data, px.width, px.height), 0, 0);
      c.toBlob(b => res(b), 'image/jpeg', 0.85);
    });
  }

  // ---------- camera mode (browser only): answer key photo, then sheet by sheet ----------
  // One worker stays open for the session. Each sheet is read as soon as its photo is taken;
  // a photo that can't be read safely is refused ("retake") and nothing is added.
  // Scores are worked out with the settings on the page at the time, and again at Done.
  let PH = null;

  async function photoSettings(fd, E) {
    let sections = E.DEFAULT_SECTIONS;
    const le = String(fd.get('listening_end') || '').trim(), re = String(fd.get('reading_end') || '').trim();
    if (le && re && /^\d+$/.test(le) && /^\d+$/.test(re) && 1 <= +le && +le < +re && +re <= 120) sections = [['Listening', 1, +le], ['Reading', +le + 1, +re]];
    const catFields = { Vocabulary: 'cat_vocabulary', Grammar: 'cat_grammar', Skill: 'cat_skill', Function: 'cat_function' };
    const cats = Object.entries(catFields).map(([n, f]) => [n, E.parseQuestionList(String(fd.get(f) || ''))]).filter(([, st]) => st.size);
    const categories = cats.length ? Object.fromEntries(cats) : null;
    let roster = new Map();
    const rf = fd.get('roster');
    if (rf && rf.name) {
      const sig = rf.name + '|' + rf.size + '|' + rf.lastModified;
      if (PH && PH.rosterSig === sig) roster = PH.roster;
      else { roster = await E.loadRoster(await loadExcel(), await rf.arrayBuffer()); if (PH) { PH.roster = roster; PH.rosterSig = sig; } }
    }
    const meta = { quiz_type: String(fd.get('quiz_type') || 'alcpt'), test_name: String(fd.get('test_name') || '').trim().slice(0, 80),
                   listening_end: sections[0][2], graded_at: new Date().toISOString().slice(0, 19), source: 'camera' };
    return { sections, categories, roster, meta };
  }
  function scoreSheet(E, sh, set) {
    const grade = E.gradeSheet(sh.answers, sh.statuses, PH.keyDecoded.answers, set.sections, set.categories);
    const [name, matchStatus, matchedId] = E.matchRoster(sh.entry.student_id, set.roster);
    return Object.assign({}, sh.entry, { name, roster_status: matchStatus, matched_id: matchedId,
      overall: grade.overall, sections: grade.sections, categories: grade.categories, detail: grade.detail });
  }
  function photoSummary(E, sh, set) {
    const r = scoreSheet(E, sh, set);
    const flags = r.detail.filter(d => d.result === 'blank' || d.result === 'multiple').length;
    return { sheet_id: r.sheet_id, n: sh.n, student_id: r.student_id, name: r.name, roster_status: r.roster_status,
             overall: r.overall.correct, out_of: r.overall.graded, quiz_type: set.meta.quiz_type, flags, notes: r.scan_notes };
  }
  const imagePart = async fd => { const f = fd.get('image'); return { bytes: await f.arrayBuffer(), mime: f.type || 'image/jpeg' }; };

  async function photoKey(fd) {
    const E = await engine();
    if (PH) { PH.worker.terminate(); PH = null; }
    const set = await photoSettings(fd, E);
    const lastQ = Math.max(...set.sections.map(x => x[2]));
    const worker = makeWorker();
    const { bytes, mime } = await imagePart(fd);
    let k;
    try { k = await call(worker, { type: 'photoKey', bytes, mime, lastQ }, [bytes]); }
    catch (e) { worker.terminate(); throw e; }
    if (k.type === 'retake') { worker.terminate(); return json({ retake: k.message }); }
    PH = { worker, keyDecoded: k.keyDecoded, keyOverlay: k.overlay, sheets: [], seq: 0, roster: set.roster };
    const kd = k.keyDecoded, inRange = kd.statuses.slice(0, lastQ);
    return json({ ok: true, answered: inRange.filter(x => x === 'single').length, out_of: lastQ,
                  blank: inRange.map((x, i) => (x === 'blank' ? i + 1 : 0)).filter(Boolean),
                  multiple: inRange.map((x, i) => (x === 'multiple' ? i + 1 : 0)).filter(Boolean),
                  letters: kd.answers.slice(0, lastQ).map((a, i) => (kd.statuses[i] === 'single' ? 'ABCD'[a] : kd.statuses[i] === 'blank' ? '–' : '*')).join(''),
                  notes: kd.scan_notes || [] });
  }

  async function photoSheet(fd) {
    if (!PH) return json({ error: 'Take a photo of the answer key first.' }, 400);
    const E = await engine();
    const set = await photoSettings(fd, E);
    const { bytes, mime } = await imagePart(fd);
    const n = PH.seq + 1;
    const meta = { sheet_id: 'p' + String(n).padStart(4, '0'), file: 'Photo ' + n };
    const ctx = { key: PH.keyDecoded.answers, sections: set.sections };
    const r = await call(PH.worker, { type: 'photo', bytes, mime, meta, ctx }, [bytes]);
    if (r.type === 'retake') return json({ retake: r.message });
    PH.seq = n;
    const sh = { n, entry: r.entry, answers: r.answers, statuses: r.statuses, overlay: r.overlay };
    PH.sheets.push(sh);
    return json({ ok: true, sheet: photoSummary(E, sh, set), count: PH.sheets.length });
  }

  async function photoFinish(fd) {
    if (!PH || !PH.sheets.length) return json({ error: 'Take a photo of at least one student sheet first.' }, 400);
    const E = await engine();
    const set = await photoSettings(fd, E);
    const results = PH.sheets.map(sh => scoreSheet(E, sh, set));
    const result = E.finishBatch({ results, statusesList: PH.sheets.map(sh => sh.statuses), roster: set.roster,
                                   keyDecoded: PH.keyDecoded, sections: set.sections, categories: set.categories, checks: [] });
    const runId = newId();
    result.run_id = runId; result.skipped_duplicates = []; result.meta = set.meta;
    const overlays = [['KEY', PH.keyOverlay], ...PH.sheets.map(sh => [sh.entry.sheet_id, sh.overlay])];
    const blobs = [];
    for (const [sid, o] of overlays) if (o) blobs.push([sid, o.blob || await rawToJpeg(o.raw)]);
    await clearAll();   // only the newest batch is kept on this computer
    await tx(['runs', 'overlays'], 'readwrite', (runs, ov) => {
      runs.put({ run_id: runId, result, edits: {}, saved: Date.now() }, runId);
      for (const [sid, b] of blobs) if (b) ov.put(b, runId + '/' + sid);
    });
    PH.worker.terminate(); PH = null;
    return json({ result });
  }

  async function photoApi(path, opts) {
    const fd = opts.body instanceof FormData ? opts.body : new FormData();
    if (path === '/api/photo/key') return photoKey(fd);
    if (path === '/api/photo/sheet') return photoSheet(fd);
    if (path === '/api/photo/finish') return photoFinish(fd);
    if (path === '/api/photo/remove') {
      if (PH) PH.sheets = PH.sheets.filter(sh => sh.entry.sheet_id !== String(fd.get('sheet_id')));
      return json({ ok: true, count: PH ? PH.sheets.length : 0 });
    }
    if (path === '/api/photo/cancel') { if (PH) { PH.worker.terminate(); PH = null; } return json({ ok: true }); }
    return json({ error: 'not found' }, 404);
  }

  // ---------- Excel export (mirrors api_export_excel) ----------
  async function exportExcel(payload) {
    const ExcelJS = await loadExcel();
    const rows = payload.rows || [], unreadable = payload.unreadable || [];
    const sections = payload.sections || ['Listening', 'Reading'], categories = payload.categories || [];
    const title = String(payload.title || '').trim();
    const extra = [...sections, ...categories];
    const wb = new ExcelJS.Workbook();
    const ws = wb.addWorksheet('Results');
    const navy = 'FF1F3A5F', navyDark = 'FF152944', zebra = 'FFE9EDF5', redBg = 'FFFBEAEA';
    const thin = { style: 'thin', color: { argb: 'FF999999' } };
    const border = { top: thin, left: thin, bottom: thin, right: thin };
    const headers = ['Student ID', 'Name', 'Overall (/100)', ...extra];
    const ncols = headers.length;
    let headerRow = 1;
    if (title) {
      const c = ws.getCell(1, 1); c.value = title; c.font = { bold: true, size: 14, color: { argb: navyDark } };
      ws.mergeCells(1, 1, 1, ncols); ws.getRow(1).height = 24; headerRow = 3;
    }
    headers.forEach((h, i) => {
      const c = ws.getCell(headerRow, i + 1); c.value = h;
      c.font = { bold: true, color: { argb: 'FFFFFFFF' }, size: 11 };
      c.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: navy } };
      c.alignment = { horizontal: 'center', vertical: 'middle' }; c.border = border;
    });
    ws.getRow(headerRow).height = 20;
    let er = headerRow;
    rows.forEach((r, i) => {
      er++;
      const vals = [r.student_id ?? '', r.name ?? '', r.overall_score ?? ''];
      for (const s of extra) {
        const k = s.toLowerCase(), sc = r[k + '_correct'], tot = r[k + '_total'];
        vals.push(sc != null && tot != null ? `${sc}/${tot}` : '');
      }
      vals.forEach((v, j) => {
        const c = ws.getCell(er, j + 1); c.value = v; c.border = border;
        c.alignment = { horizontal: j === 1 ? 'left' : 'center' };
        if (i % 2 === 1) c.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: zebra } };
        if (j === 2) c.font = { bold: true, color: { argb: navyDark } };
      });
    });
    for (const u of unreadable) {
      er++;
      const label = `Could not read: ${u.file ?? ''}, page ${u.page ?? ''}`;
      for (let col = 1; col <= ncols; col++) {
        const c = ws.getCell(er, col); c.value = col === 2 ? label : ''; c.border = border;
        c.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: redBg } };
        c.font = { italic: true, color: { argb: 'FFC23B3B' } };
        c.alignment = { horizontal: col === 2 ? 'left' : 'center' };
      }
    }
    [14, 34, 16, ...extra.map(() => 14)].forEach((w, i) => { ws.getColumn(i + 1).width = w; });
    ws.views = [{ state: 'frozen', ySplit: headerRow }];
    const buf = await wb.xlsx.writeBuffer();
    return new Response(new Blob([buf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
  }

  // ---------- the /api router ----------
  async function api(path, opts) {
    const method = (opts.method || 'GET').toUpperCase();
    let m;
    if (path === '/api/info') return json({ version: VERSION });
    if (path === '/api/grade' && method === 'POST') return startGrade(opts.body);
    if ((m = path.match(/^\/api\/grade_status\/([\w-]+)$/))) {
      const job = JOBS.get(m[1]);
      if (!job) return json({ status: 'error', error: 'Unknown grading job.' }, 404);
      const out = { status: job.status, done: job.done, total: job.total, message: job.message };
      if (job.status === 'done' || job.status === 'error') { out.result = job.result; out.error = job.error; JOBS.delete(m[1]); }
      return json(out);
    }
    if (path === '/api/last_session') {
      const run = await latestRun();
      if (!run) return json({ available: false });
      const edits = run.edits || {};
      const nEdits = Object.values(edits).reduce((n, e) => n + Object.keys(e.overrides || {}).length + (e.student_id != null ? 1 : 0), 0);
      const meta = run.result.meta || {};
      return json({ available: true, run_id: run.run_id, sheets: (run.result.results || []).length, edits: nEdits,
                    graded_at: meta.graded_at, quiz_type: meta.quiz_type, test_name: meta.test_name });
    }
    if ((m = path.match(/^\/api\/session\/([\w-]+)$/))) {
      const run = await getRun(m[1]);
      if (method === 'POST') {
        if (!run) return json({ error: 'unknown run' }, 404);
        run.edits = (JSON.parse(opts.body || '{}').edits) || {};
        run.saved = Date.now();
        await tx(['runs'], 'readwrite', s => { s.put(run, run.run_id); });
        return json({ ok: true });
      }
      if (!run) return json({ error: 'That session is no longer available.' }, 404);
      return json({ result: run.result, edits: run.edits || {} });
    }
    if (path === '/api/export_excel' && method === 'POST') return exportExcel(JSON.parse(opts.body || '{}'));
    if (path.startsWith('/api/photo/') && method === 'POST') return photoApi(path, opts);
    return json({ error: 'not found' }, 404);
  }

  window.fetch = function (input, opts = {}) {
    const url = typeof input === 'string' ? input : input.url;
    const path = url.startsWith(location.origin) ? url.slice(location.origin.length) : url;
    if (path.startsWith('/api/')) {
      return api(path.split('?')[0], opts).catch(e => json({ error: (e && e.message) || String(e) }, 500));
    }
    return realFetch(input, opts);
  };
})();
