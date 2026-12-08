// JustGrade grading worker: reads pages with the same MuPDF + OpenCV builds as
// the engine tests, entirely inside this browser. Nothing is sent anywhere.
/* global importScripts */
let E = null, mupdf = null, ready = null;
const docs = new Map();      // file index -> opened PDF
let ctx = null;

function loadLibs() {
  if (ready) return ready;
  ready = (async () => {
    importScripts('lib/opencv.js');
    let cvMod = self.cv;
    if (cvMod instanceof Promise) cvMod = await cvMod;
    else if (!cvMod.Mat) await new Promise(r => { cvMod.onRuntimeInitialized = () => r(); });
    mupdf = await import('./lib/mupdf/mupdf.js');
    E = await import('./engine.mjs');
    E.setLibs(cvMod, mupdf);
  })();
  return ready;
}

async function toJpeg(px) {
  if (!px) return null;
  if (typeof OffscreenCanvas === 'undefined') return { raw: px };
  const c = new OffscreenCanvas(px.width, px.height);
  c.getContext('2d').putImageData(new ImageData(px.data, px.width, px.height), 0, 0);
  return { blob: await c.convertToBlob({ type: 'image/jpeg', quality: 0.85 }) };
}

self.onmessage = async ev => {
  const m = ev.data;
  try {
    await loadLibs();
    if (m.type === 'hello') { self.postMessage({ type: 'ready' }); return; }
    if (m.type === 'key') {
      // template + key answers, and page counts of every student file
      const keyDoc = E.openPdf(new Uint8Array(m.key));
      const tplDoc = m.template ? E.openPdf(new Uint8Array(m.template)) : null;
      const { template, keyDecoded, overlay } = E.readKey(keyDoc, tplDoc, true);
      const counts = m.students.map(b => { const d = E.openPdf(new Uint8Array(b)); const n = d.countPages(); d.destroy(); return n; });
      keyDoc.destroy(); if (tplDoc) tplDoc.destroy();
      const { M, fills, ...kd } = keyDecoded;
      self.postMessage({ type: 'key', template, keyDecoded: { ...kd, M }, counts, overlay: await toJpeg(overlay) });
      return;
    }
    if (m.type === 'init') {
      for (const d of docs.values()) d.destroy();
      docs.clear();
      for (const [idx, bytes] of m.files) docs.set(idx, E.openPdf(new Uint8Array(bytes)));
      ctx = { ...m.ctx, roster: new Map(m.ctx.roster),
              categories: m.ctx.categories ? Object.fromEntries(m.ctx.categories.map(([n, qs]) => [n, new Set(qs)])) : null };
      self.postMessage({ type: 'inited' });
      return;
    }
    if (m.type === 'page') {
      const { entry, statuses, overlay } = E.gradePage(docs.get(m.fileIdx), m.page, ctx, m.meta, true);
      self.postMessage({ type: 'page', idx: m.idx, entry, statuses, overlay: await toJpeg(overlay) });
      return;
    }
  } catch (e) {
    self.postMessage({ type: 'error', idx: m.idx, error: String((e && e.message) || e) });
  }
};
