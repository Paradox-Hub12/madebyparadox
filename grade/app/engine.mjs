// JustGrade grading engine (browser + Node). A line-for-line port of the
// Windows version's omr_lib.py and grade_core.py (v1.2.2). It uses the same
// PDF renderer (MuPDF) and image library (OpenCV) builds, so every page is
// read from the same pixels with the same rules. Made by Paradox.

export const CHOICE_LABELS = ['a', 'b', 'c', 'd'];
const DPI = 300;
const NUM_BLOCKS = 6;
const QUESTIONS_PER_BLOCK = 20;
const RADIUS = 15;
const BLANK_SPREAD = 22.0;
const MARGIN = 10.0;
const SECOND_MARK_RATIO = 0.45;
const SECOND_MARK_MIN = 15.0;
const FAINT_FLOOR = 15.0;
const FAINT_K = 0.3;
const FAINT_MIN_ROWS = 10;
const MAX_ALIGN_MISFIT_PX = 15.0;
const RESCUE_ANGLES = [];
for (const a of [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5]) for (const s of [1, -1]) RESCUE_ANGLES.push(a * s);
const DARK_PAPER_LEVEL = 230;
const BLURRY_SHARPNESS = 50;
const LOCAL_SEARCH_OFFSETS = [-6, -3, 0, 3, 6];
const BLOCK6_START_Q = 100;
const BLOCK6_RELIABILITY_MIN_BLANK_FRACTION = 0.90;
export const DEFAULT_SECTIONS = [['Listening', 1, 66], ['Reading', 67, 100]];

let cv = null, mupdf = null;
export function setLibs(opencv, mupdfLib) { cv = opencv; mupdf = mupdfLib; }
export const getCv = () => cv;

// ---------- numpy-compatible helpers ----------

const f32 = Math.fround;

// numpy's pairwise summation (float64, or float32 when f32 = true), so means
// and medians come out bit-for-bit as in the Windows version.
function npSum(a, lo = 0, n = a.length, single = false) {
  const add = single ? (x, y) => f32(x + y) : (x, y) => x + y;
  if (n < 8) {
    let res = single ? f32(-0) : -0;
    for (let i = 0; i < n; i++) res = add(res, a[lo + i]);
    return res;
  }
  if (n <= 128) {
    const r = [];
    for (let j = 0; j < 8; j++) r[j] = single ? f32(a[lo + j]) : a[lo + j];
    let i = 8;
    for (; i < n - (n % 8); i += 8) for (let j = 0; j < 8; j++) r[j] = add(r[j], a[lo + i + j]);
    let res = add(add(add(r[0], r[1]), add(r[2], r[3])), add(add(r[4], r[5]), add(r[6], r[7])));
    for (; i < n; i++) res = add(res, a[lo + i]);
    return res;
  }
  let n2 = Math.floor(n / 2);
  n2 -= n2 % 8;
  return add(npSum(a, lo, n2, single), npSum(a, lo + n2, n - n2, single));
}
function npMean(a, single = false) {
  const s = npSum(a, 0, a.length, single);
  return single ? f32(s / a.length) : s / a.length;
}
export function npMedian(a) {
  const s = Float64Array.from(a).sort();
  const n = s.length;
  if (n % 2) return s[(n - 1) / 2];
  return npMean([s[n / 2 - 1], s[n / 2]]);
}
function npVar(a) {
  const m = npMean(a);
  return npMean(a.map(v => (v - m) * (v - m)));
}
// numpy.percentile (linear) of a uint8 image, via a histogram.
function npPercentileU8(data, q) {
  const hist = new Float64Array(256);
  for (let i = 0; i < data.length; i++) hist[data[i]]++;
  const n = data.length;
  const virt = (q / 100) * (n - 1);
  const lo = Math.floor(virt), hi = Math.min(lo + 1, n - 1);
  const t = virt - lo;
  const kth = k => { let c = 0; for (let v = 0; v < 256; v++) { c += hist[v]; if (c > k) return v; } return 255; };
  const a = kth(lo), b = kth(hi);
  const d = b - a;
  return t >= 0.5 ? b - d * (1 - t) : a + d * t;
}
const pyInt = x => Math.trunc(x);

// A real, continuous copy of part of an image. (In OpenCV.js, clone() of a
// region keeps the parent's row stride, so its .data can't be indexed simply.)
function crop(mat, x, y, w, h) {
  const roi = mat.roi(new cv.Rect(x, y, w, h));
  const out = new cv.Mat(); roi.copyTo(out); roi.delete();
  return out;
}
function copyMat(mat) { const out = new cv.Mat(); mat.copyTo(out); return out; }

// ---------- rendering ----------

export function openPdf(bytes) {
  return mupdf.Document.openDocument(bytes, 'application/pdf');
}

// The page as a colour (BGR) image plus its greyscale, like render_page + to_gray.
export function renderPage(doc, pageIdx) {
  const page = doc.loadPage(pageIdx);
  const z = DPI / 72;
  const pix = page.toPixmap(mupdf.Matrix.scale(z, z), mupdf.ColorSpace.DeviceRGB, false, true);
  const w = pix.getWidth(), h = pix.getHeight();
  const rgb = new cv.Mat(h, w, cv.CV_8UC3);
  const px = pix.getPixels();
  const stride = pix.getStride();
  if (stride === w * 3) rgb.data.set(px);
  else for (let y = 0; y < h; y++) rgb.data.set(px.subarray(y * stride, y * stride + w * 3), y * w * 3);
  pix.destroy(); page.destroy();
  mupdf.emptyStore();   // drop MuPDF's image cache: each page is read once, and the cache would fill memory
  const img = new cv.Mat(); cv.cvtColor(rgb, img, cv.COLOR_RGB2BGR); rgb.delete();
  const gray = new cv.Mat(); cv.cvtColor(img, gray, cv.COLOR_BGR2GRAY);
  return { img, gray };
}

// ---------- registration marks ----------

function blobsInStrip(gray, x0, x1, y0, y1, thresh = 150, minArea = 20, requireDarkCenter = true) {
  const strip = crop(gray, x0, y0, x1 - x0, y1 - y0);
  const th = new cv.Mat();
  cv.threshold(strip, th, thresh, 255, cv.THRESH_BINARY_INV);
  const contours = new cv.MatVector(), hier = new cv.Mat();
  cv.findContours(th, contours, hier, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);
  const boxes = [];
  const sw = strip.cols, sh = strip.rows;
  for (let i = 0; i < contours.size(); i++) {
    const c = contours.get(i);
    const area = cv.contourArea(c);
    if (area < minArea) { c.delete(); continue; }
    const r = cv.boundingRect(c); c.delete();
    if (requireDarkCenter) {
      const cy = r.y + Math.floor(r.height / 2), cx = r.x + Math.floor(r.width / 2);
      if (!(cy >= 0 && cy < sh && cx >= 0 && cx < sw)) continue;
      if (strip.data[cy * sw + cx] > 120) continue;
    }
    boxes.push([r.x + x0, r.y + y0, r.width, r.height]);
  }
  contours.delete(); hier.delete(); th.delete(); strip.delete();
  return boxes;
}

function longestConsistentRun(values, tol = 0.25) {
  values = [...values].sort((a, b) => a - b);
  if (values.length < 3) return values;
  let best = values.slice(0, 1);
  let cur = [values[0]];
  for (let i = 1; i < values.length; i++) {
    const gap = values[i] - values[i - 1];
    if (cur.length === 1) cur.push(values[i]);
    else {
      const avg = (cur[cur.length - 1] - cur[0]) / (cur.length - 1);
      if (avg > 0 && Math.abs(gap - avg) <= tol * avg) cur.push(values[i]);
      else {
        if (cur.length > best.length) best = cur;
        cur = [values[i - 1], values[i]];
      }
    }
  }
  if (cur.length > best.length) best = cur;
  return best;
}

export function detectRowMarks(gray, expectedRows, xMargin = 110) {
  const h = gray.rows;
  let boxes = blobsInStrip(gray, 0, xMargin, 0, h);
  boxes = boxes.filter(b => b[3] >= 10 && b[3] <= 30 && b[2] >= 20 && b[2] <= 70);
  const centers = boxes.map(([x, y, bw, bh]) => [y + bh / 2, x + bw / 2])
    .sort((p, q) => p[0] - q[0] || p[1] - q[1]);
  const run = new Set(longestConsistentRun(centers.map(c => c[0]), 0.3));
  let pts = centers.filter(c => run.has(c[0])).sort((p, q) => p[0] - q[0]);
  if (pts.length !== expectedRows && pts.length > expectedRows) {
    let best = null;
    for (let i = 0; i <= pts.length - expectedRows; i++) {
      const win = pts.slice(i, i + expectedRows);
      const gaps = [];
      for (let j = 0; j < win.length - 1; j++) gaps.push(win[j + 1][0] - win[j][0]);
      const v = npVar(gaps);
      if (best === null || v < best[0]) best = [v, win];
    }
    pts = best[1];
  }
  return pts.map(([y, x]) => [x, y]);
}

export function detectTopMarks(gray, yLimit = 400) {
  let boxes = blobsInStrip(gray, 0, gray.cols, 0, yLimit, 150, 15);
  boxes = boxes.filter(b => b[3] >= 20 && b[3] <= 45 && b[2] >= 25 && b[2] <= 60);
  if (!boxes.length) return [];
  const centers = boxes.map(([x, y, bw, bh]) => [x + bw / 2, y + bh / 2]).sort((p, q) => p[1] - q[1]);
  let best = [], cur = [centers[0]];
  for (const p of centers.slice(1)) {
    if (Math.abs(p[1] - cur[cur.length - 1][1]) <= 8) cur.push(p);
    else { if (cur.length > best.length) best = cur; cur = [p]; }
  }
  if (cur.length > best.length) best = cur;
  return best.sort((p, q) => p[0] - q[0]);
}

// Least-squares affine fit (template -> page) over all marks, as fit_affine.
export function fitAffine(tmpl, page) {
  const solve3 = (A, b) => { // Householder QR on the n x 3 system
    const n = A.length, m = 3;
    const R = A.map(r => r.slice()), y = b.slice();
    for (let k = 0; k < m; k++) {
      let norm = 0; for (let i = k; i < n; i++) norm += R[i][k] * R[i][k];
      norm = Math.sqrt(norm);
      if (norm === 0) continue;
      const alpha = R[k][k] > 0 ? -norm : norm;
      const v = new Array(n).fill(0);
      v[k] = R[k][k] - alpha; for (let i = k + 1; i < n; i++) v[i] = R[i][k];
      let vv = 0; for (let i = k; i < n; i++) vv += v[i] * v[i];
      if (vv === 0) continue;
      for (let j = k; j < m; j++) {
        let s = 0; for (let i = k; i < n; i++) s += v[i] * R[i][j];
        s = 2 * s / vv; for (let i = k; i < n; i++) R[i][j] -= s * v[i];
      }
      let s = 0; for (let i = k; i < n; i++) s += v[i] * y[i];
      s = 2 * s / vv; for (let i = k; i < n; i++) y[i] -= s * v[i];
    }
    const x = [0, 0, 0];
    for (let i = m - 1; i >= 0; i--) {
      let s = y[i]; for (let j = i + 1; j < m; j++) s -= R[i][j] * x[j];
      x[i] = s / R[i][i];
    }
    return x;
  };
  const A = tmpl.map(([x, y]) => [x, y, 1]);
  return [solve3(A, page.map(p => p[0])), solve3(A, page.map(p => p[1]))];
}

export function applyAffine(M, [x, y]) {
  return [M[0][0] * x + M[0][1] * y + M[0][2], M[1][0] * x + M[1][1] * y + M[1][2]];
}

// ---------- bubble darkness (sample_fill_score) ----------

export function sampleFillScore(gray, cx, cy, radius) {
  const w = gray.cols, h = gray.rows, data = gray.data;
  const x0 = Math.max(0, pyInt(cx - radius)), y0 = Math.max(0, pyInt(cy - radius));
  const x1 = Math.min(w, pyInt(cx + radius) + 1), y1 = Math.min(h, pyInt(cy + radius) + 1);
  if (x1 <= x0 || y1 <= y0) return 0.0;
  const r2 = radius ** 2;
  const lcx = cx - x0, lcy = cy - y0;
  let sum = 0, n = 0;
  for (let yy = 0; yy < y1 - y0; yy++) {
    const dy2 = (yy - lcy) ** 2;
    const row = (y0 + yy) * w + x0;
    for (let xx = 0; xx < x1 - x0; xx++) {
      if ((xx - lcx) ** 2 + dy2 <= r2) { sum += data[row + xx]; n++; }
    }
  }
  if (n === 0) return 0.0;
  return 255.0 - sum / n;
}

// ---------- template (bubble grid from the key or a blank sheet) ----------

export function detectAllCircles(gray, minR = 11, maxR = 20) {
  const blur = new cv.Mat(); cv.medianBlur(gray, blur, 3);
  const circ = new cv.Mat();
  cv.HoughCircles(blur, circ, cv.HOUGH_GRADIENT, 1, 20, 60, 22, minR, maxR);
  const out = [];
  for (let i = 0; i < circ.cols; i++) out.push([circ.data32F[i * 3], circ.data32F[i * 3 + 1], circ.data32F[i * 3 + 2]]);
  blur.delete(); circ.delete();
  return out;
}

function cluster1d(values, gapTol) {
  values = [...values].sort((a, b) => a - b);
  const groups = [];
  for (const v of values) {
    const g = groups[groups.length - 1];
    if (g && v - g[g.length - 1] <= gapTol) g.push(v); else groups.push([v]);
  }
  return groups.map(g => npMean(g));
}

function buildAnswerGrid(gray, rowMarks, numBlocks, choices) {
  const circles = detectAllCircles(gray);
  const row1y = f32(rowMarks[0][1]);
  const band = circles.filter(c => Math.abs(f32(c[1] - row1y)) < 15);
  const cols = cluster1d(band.map(c => c[0]), 15);
  const expected = numBlocks * choices;
  if (cols.length !== expected)
    throw new Error(`expected ${expected} bubble columns in row 1, found ${cols.length}`);
  const grid = [];
  for (let b = 0; b < numBlocks; b++) {
    const bc = cols.slice(b * choices, (b + 1) * choices);
    grid.push(rowMarks.map(([, ry]) => bc.map(x => [x, ry])));
  }
  return grid;
}

function buildIdGrid(gray, xRange, yTop = 150, yBottom = 1080, ndigits = null) {
  const circles = detectAllCircles(gray);
  const sub = circles.filter(c => c[1] > yTop && c[1] < yBottom && c[0] > xRange[0] && c[0] < xRange[1]);
  const xs = cluster1d(sub.map(c => c[0]), 15);
  const ys = cluster1d(sub.map(c => c[1]), 15);
  if (ndigits !== null && xs.length !== ndigits) throw new Error(`expected ${ndigits} digit columns, found ${xs.length}`);
  if (ys.length !== 10) throw new Error(`expected 10 digit rows (0-9), found ${ys.length}`);
  return ys.map(y => xs.map(x => [x, y]));
}

export function buildTemplate(doc, pageIdx = 0) {
  const { img, gray } = renderPage(doc, pageIdx);
  img.delete();
  try {
    const rowMarks = detectRowMarks(gray, QUESTIONS_PER_BLOCK);
    const topMarks = detectTopMarks(gray);
    if (rowMarks.length !== QUESTIONS_PER_BLOCK)
      throw new Error(`Could not find all ${QUESTIONS_PER_BLOCK} row timing marks on the template (found ${rowMarks.length}).`);
    if (topMarks.length < 3)
      throw new Error(`Could not find the top registration marks on the template (found ${topMarks.length}).`);
    return {
      reg_points: [...topMarks, ...rowMarks],
      answer_grid: buildAnswerGrid(gray, rowMarks, NUM_BLOCKS, CHOICE_LABELS.length),
      scn_grid: buildIdGrid(gray, [1650, 2080], 300, 1080, 7),
      tcn_grid: buildIdGrid(gray, [2080, 2320], 300, 1080, 3),
    };
  } finally { gray.delete(); }
}

// ---------- reading a page ----------

export function registerPage(gray, template) {
  const rowMarks = detectRowMarks(gray, QUESTIONS_PER_BLOCK);
  const topMarks = detectTopMarks(gray);
  const pagePts = [...topMarks, ...rowMarks];
  if (pagePts.length !== template.reg_points.length)
    throw new Error(`registration mark mismatch: expected ${template.reg_points.length} marks, found ${pagePts.length} (${topMarks.length} top + ${rowMarks.length} row)`);
  const M = fitAffine(template.reg_points, pagePts);
  let misfit = 0;
  template.reg_points.forEach((a, i) => {
    const p = applyAffine(M, a);
    misfit = Math.max(misfit, Math.hypot(p[0] - pagePts[i][0], p[1] - pagePts[i][1]));
  });
  if (misfit > MAX_ALIGN_MISFIT_PX)
    throw new Error(`page alignment does not fit (a registration mark is ${Math.round(misfit)} px out)`);
  return M;
}

const orderDesc = fills => [...fills.keys()].sort((i, j) => fills[j] - fills[i]); // stable, like sorted(key=-x)

export function classify(fills, base = null) {
  const order = orderDesc(fills);
  const top1 = order[0], top2 = order[1];
  const rowMin = Math.min(...fills);
  if (fills[top1] - rowMin < BLANK_SPREAD) {
    if (base === null || fills[top1] - base < BLANK_SPREAD) return [null, 'blank'];
    return [top1, 'multiple'];
  }
  if (fills[top1] - fills[top2] < MARGIN) return [top1, 'multiple'];
  if (base !== null) {
    const first = fills[top1] - base, second = fills[top2] - base;
    if (second >= SECOND_MARK_MIN && second >= SECOND_MARK_RATIO * first) return [top1, 'multiple'];
  }
  return [top1, 'single'];
}

export function sheetBlankCutoff(rows) {
  const marked = rows.map(r => Math.max(...r) - Math.min(...r)).filter(sp => sp >= FAINT_FLOOR);
  if (marked.length < FAINT_MIN_ROWS) return BLANK_SPREAD;
  return Math.min(Math.max(FAINT_K * npMedian(marked), FAINT_FLOOR), BLANK_SPREAD);
}

export function classifyRow(fills, base, cutoff) {
  const spread = Math.max(...fills) - Math.min(...fills);
  if (cutoff >= BLANK_SPREAD || spread >= BLANK_SPREAD || spread < cutoff) return classify(fills, base);
  const order = orderDesc(fills);
  const top1 = order[0], top2 = order[1];
  const rowMin = Math.min(...fills);
  const first = fills[top1] - rowMin, second = fills[top2] - rowMin;
  const scale = cutoff / BLANK_SPREAD;
  if (fills[top1] - fills[top2] < MARGIN * scale || (second >= SECOND_MARK_RATIO * first && second >= FAINT_FLOOR * 0.6))
    return [top1, 'multiple'];
  return [top1, 'single'];
}

// Line each answer block up with the bubbles actually printed on this page: a key or
// blank from another scan can put the measuring spots a few pixels off-centre.
const SNAP_MAX_PX = 8, SNAP_MIN_MATCHES = 10;
function snapOffsets(gray, M, template) {
  const circles = detectAllCircles(gray);
  const offsets = [];
  for (const block of template.answer_grid) {
    const dx = [], dy = [];
    if (circles.length) for (const row of block) for (const p of row) {
      const [px, py] = applyAffine(M, p);
      let bi = 0, bd = Infinity;
      for (let i = 0; i < circles.length; i++) {
        const d = Math.hypot(circles[i][0] - px, circles[i][1] - py);
        if (d < bd) { bd = d; bi = i; }
      }
      if (bd <= SNAP_MAX_PX) { dx.push(circles[bi][0] - px); dy.push(circles[bi][1] - py); }
    }
    offsets.push(dx.length >= SNAP_MIN_MATCHES ? [npMedian(dx), npMedian(dy)] : [0, 0]);
  }
  return offsets;
}
function bubbleCentres(M, template, offsets) {
  const out = [];
  template.answer_grid.forEach((block, bi) => {
    const [ox, oy] = offsets ? offsets[bi] : [0, 0];
    for (const row of block) out.push(row.map(p => { const [x, y] = applyAffine(M, p); return [x + ox, y + oy]; }));
  });
  return out;
}

function decodeAnswers(gray, M, template, offsets) {
  const rows = bubbleCentres(M, template, offsets).map(row => row.map(([x, y]) => sampleFillScore(gray, x, y, RADIUS)));
  const base = npMedian(rows.flat());
  const cutoff = sheetBlankCutoff(rows);
  const answers = [], statuses = [];
  for (const fills of rows) { const [a, s] = classifyRow(fills, base, cutoff); answers.push(a); statuses.push(s); }
  return { answers, statuses, cutoff, rows };
}

function decodeId(gray, M, grid) {
  let digits = '';
  for (let c = 0; c < grid[0].length; c++) {
    const fills = [];
    for (let r = 0; r < 10; r++) { const [x, y] = applyAffine(M, grid[r][c]); fills.push(sampleFillScore(gray, x, y, RADIUS)); }
    const [d, s] = classify(fills);
    if (s === 'single') digits += String(d);
    else if (s === 'multiple') digits += '?';
  }
  return digits;
}

export function decodePage(gray, template) {
  const M = registerPage(gray, template);
  const offsets = snapOffsets(gray, M, template);
  const { answers, statuses, cutoff, rows } = decodeAnswers(gray, M, template, offsets);
  return { answers, statuses, scn: decodeId(gray, M, template.scn_grid), tcn: decodeId(gray, M, template.tcn_grid),
           M, blank_cutoff: cutoff, fills: rows, offsets };
}

// ---------- upside-down, pale and crooked pages ----------

function stretch(gray) {
  const lo = npPercentileU8(gray.data, 0.5), hi = npPercentileU8(gray.data, 95);
  const flo = f32(lo), den = f32(Math.max(hi - lo, 1.0));
  const out = new cv.Mat(gray.rows, gray.cols, cv.CV_8UC1);
  const lut = new Uint8Array(256);
  for (let v = 0; v < 256; v++) {
    let t = f32(f32(f32(v - flo) * 255) / den);
    t = Math.min(255, Math.max(0, t));
    lut[v] = Math.trunc(t);
  }
  const src = gray.data, dst = out.data;
  for (let i = 0; i < src.length; i++) dst[i] = lut[src[i]];
  return out;
}

function rotate(mat, angle) {
  const R = cv.getRotationMatrix2D(new cv.Point(mat.cols / 2, mat.rows / 2), angle, 1.0);
  const out = new cv.Mat();
  const border = mat.channels() === 1 ? new cv.Scalar(255) : new cv.Scalar(255, 255, 255, 255);
  cv.warpAffine(mat, out, R, new cv.Size(mat.cols, mat.rows), cv.INTER_LINEAR, cv.BORDER_CONSTANT, border);
  R.delete();
  return out;
}

function rotate180(mat) { const out = new cv.Mat(); cv.rotate(mat, out, cv.ROTATE_180); return out; }

// Returns {decoded, img, gray, notes}; img/gray are the versions actually read
// (new Mats the caller deletes when they differ from the inputs).
export function decodeWithRescue(img, gray, template) {
  let original;
  try { return { decoded: decodePage(gray, template), img, gray, notes: [] }; }
  catch (e) { original = e; }
  for (const flipped of [false, true]) {
    const gr = flipped ? rotate180(gray) : gray;
    const st = stretch(gr);
    const tries = [];
    if (flipped) tries.push(() => [gr, [], false]);
    tries.push(() => [st, ['pale'], false]);
    for (const ang of RESCUE_ANGLES) {
      tries.push(() => [rotate(gr, ang), [ang], true]);
      tries.push(() => [rotate(st, ang), [ang, 'pale'], true]);
    }
    for (const t of tries) {
      const [gr2, what, owned] = t();
      let decoded;
      try { decoded = decodePage(gr2, template); }
      catch { if (owned) gr2.delete(); continue; }
      const notes = [];
      if (flipped) notes.push('Sheet was upside down; it was turned round and read.');
      const ang = what.find(w => w !== 'pale');
      if (ang !== undefined) notes.push(`Sheet was tilted about ${Math.abs(ang)}°; it was straightened and read.`);
      if (what.includes('pale')) notes.push('Scan was too pale to read as it was; it was brightened first. Check the answers.');
      const baseImg = flipped ? rotate180(img) : img;
      let im2 = baseImg;
      if (ang !== undefined) { im2 = rotate(baseImg, ang); if (baseImg !== img) baseImg.delete(); }
      if (gr2 !== st) st.delete();
      if (gr !== gray && gr !== gr2) gr.delete();
      return { decoded, img: im2, gray: gr2, notes };
    }
    st.delete();
    if (gr !== gray) gr.delete();
  }
  throw original;
}

export function scanWarnings(gray) {
  const h = gray.rows, w = gray.cols;
  const r = new cv.Rect(pyInt(w * 0.05), pyInt(h * 0.30), pyInt(w * 0.95) - pyInt(w * 0.05), pyInt(h * 0.95) - pyInt(h * 0.30));
  const core = crop(gray, r.x, r.y, r.width, r.height);
  const notes = [];
  if (npPercentileU8(core.data, 90) < DARK_PAPER_LEVEL)
    notes.push('Scan is dark; light marks may be misread. Check the answers, or rescan lighter.');
  const lap = new cv.Mat(); cv.Laplacian(core, lap, cv.CV_64F);
  const mean = new cv.Mat(), sd = new cv.Mat(); cv.meanStdDev(lap, mean, sd);
  const variance = sd.data64F[0] ** 2;
  if (variance < BLURRY_SHARPNESS) notes.push('Scan is blurry; check the answers, or rescan.');
  lap.delete(); mean.delete(); sd.delete(); core.delete();
  return notes;
}

// ---------- double-checks ----------

function localSearch(gray, M, template, answers, statuses, offsets) {
  const allRows = [];
  for (const row of bubbleCentres(M, template, offsets)) {
    allRows.push(row.map(([px, py]) => {
      let best = sampleFillScore(gray, px, py, RADIUS);
      for (const dx of LOCAL_SEARCH_OFFSETS) for (const dy of LOCAL_SEARCH_OFFSETS) {
        if (dx === 0 && dy === 0) continue;
        const cand = sampleFillScore(gray, px + dx, py + dy, RADIUS);
        if (cand > best) best = cand;
      }
      return best;
    }));
  }
  const base = npMedian(allRows.flat());
  const cutoff = sheetBlankCutoff(allRows);
  const flags = [];
  allRows.forEach((scores, qi) => {
    const [a2, s2] = classifyRow(scores, base, cutoff);
    if (s2 !== statuses[qi] || a2 !== answers[qi])
      flags.push({ q: qi + 1, primary: [answers[qi], statuses[qi]], secondary: [a2, s2] });
  });
  return flags;
}

function block6Check(gray, M, template) {
  const pred = template.answer_grid[5].flat().map(p => applyAffine(M, p));
  const xs = pred.map(p => p[0]), ys = pred.map(p => p[1]);
  const pcx = npMean(xs), pcy = npMean(ys);
  const margin = 60;
  const x0 = Math.max(0, pyInt(Math.min(...xs) - margin)), y0 = Math.max(0, pyInt(Math.min(...ys) - margin));
  const x1 = Math.min(gray.cols, pyInt(Math.max(...xs) + margin)), y1 = Math.min(gray.rows, pyInt(Math.max(...ys) + margin));
  const part = crop(gray, x0, y0, x1 - x0, y1 - y0);
  const circles = detectAllCircles(part); part.delete();
  if (circles.length < 20) return { status: 'inconclusive', detected_n: circles.length, offset_px: null };
  const dcx = npMean(circles.map(c => c[0]), true) + x0, dcy = npMean(circles.map(c => c[1]), true) + y0;
  const offset = Math.hypot(dcx - pcx, dcy - pcy);
  return { status: offset > 25 ? 'drift' : 'ok', detected_n: circles.length, offset_px: Math.round(offset * 10) / 10 };
}

export function block6IsReliable(allStatuses) {
  let total = 0, blank = 0;
  for (const st of allStatuses) for (const s of st.slice(BLOCK6_START_Q, BLOCK6_START_Q + 20)) { total++; if (s === 'blank') blank++; }
  if (!total) return [false, 0];
  const frac = blank / total;
  return [frac >= BLOCK6_RELIABILITY_MIN_BLANK_FRACTION, frac];
}

// ---------- scoring ----------

export function parseQuestionList(text) {
  const out = new Set();
  if (!text) return out;
  for (let part of text.split(',')) {
    part = part.trim();
    if (!part) continue;
    if (part.includes('-')) {
      const bits = part.split('-');
      if (bits.length === 2 && /^\d+$/.test(bits[0].trim()) && /^\d+$/.test(bits[1].trim())) {
        const s = +bits[0], e = +bits[1];
        if (s <= e) for (let q = s; q <= e; q++) out.add(q);
      }
    } else if (/^\d+$/.test(part)) out.add(+part);
  }
  return out;
}

// round(100 * c / n, 1) exactly as Python does it (halves go to the even digit).
function pctRound(c, n) {
  const num = 1000 * c, q = Math.floor(num / n), rem = num - q * n;
  const up = 2 * rem > n || (2 * rem === n && q % 2 === 1);
  return (q + (up ? 1 : 0)) / 10;
}

export function gradeSheet(answers, statuses, key, sections = DEFAULT_SECTIONS, categories = null) {
  const lastQ = sections.length ? Math.max(...sections.map(s => s[2])) : key.length;
  const detail = [];
  for (let qi = 0; qi < key.length; qi++) {
    const k = qi + 1 <= lastQ ? key[qi] : null;
    const a = answers[qi], s = statuses[qi];
    let result;
    if (k === null) result = 'no-key';
    else if (s === 'blank') result = 'blank';
    else if (s === 'multiple') result = 'multiple';
    else if (a === k) result = 'correct';
    else result = 'incorrect';
    detail.push({ q: qi + 1, marked: a !== null ? CHOICE_LABELS[a].toUpperCase() : null,
                  correct_answer: k !== null ? CHOICE_LABELS[k].toUpperCase() : null, status: s, result });
  }
  const summarize = items => {
    const c = t => items.filter(d => d.result === t).length;
    const correct = c('correct'), incorrect = c('incorrect'), blank = c('blank'), multiple = c('multiple');
    const graded = correct + incorrect + blank + multiple;
    return { correct, incorrect, blank, multiple, graded, percent: graded ? pctRound(correct, graded) : null };
  };
  const sectionScores = {};
  for (const [name, s, e] of sections) sectionScores[name] = summarize(detail.filter(d => d.q >= s && d.q <= e));
  const categoryScores = {};
  if (categories) for (const [name, qset] of Object.entries(categories)) categoryScores[name] = summarize(detail.filter(d => qset.has(d.q)));
  return { overall: summarize(detail), sections: sectionScores, categories: categoryScores, detail };
}

// roster: a Map of ID -> name, in the roster's own order (like a Python dict).
export function matchRoster(scn, roster) {
  if (!roster || !roster.size) return [null, 'no-roster', null];
  if (roster.has(scn)) return [roster.get(scn), 'matched', scn];
  if (scn && scn.includes('?')) {
    const fits = [...roster.keys()].filter(rid => rid.length === scn.length && [...scn].every((c, i) => c === '?' || c === rid[i]));
    if (fits.length === 1) return [roster.get(fits[0]), 'matched-uncertain', fits[0]];
    const clean = scn.replaceAll('?', '');
    if (clean && roster.has(clean)) return [roster.get(clean), 'matched-uncertain', clean];
  }
  return [null, 'unmatched', null];
}

// Reads an Excel roster (load_roster): an ID column and a Name column, found by header.
// `ExcelJS` is passed in so this works in the page and in Node.
export async function loadRoster(ExcelJS, bytes) {
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.load(bytes);
  const ws = wb.worksheets[0];
  const text = v => {
    if (v === null || v === undefined) return '';
    if (typeof v === 'object') {
      if (v.richText) return v.richText.map(t => t.text).join('');
      if ('result' in v) return text(v.result);
      if (v.text !== undefined) return String(v.text);
      if (v instanceof Date) return v.toISOString().replace('T', ' ').slice(0, 19);
    }
    return String(v);
  };
  const header = [];
  ws.getRow(1).eachCell({ includeEmpty: true }, (c, col) => { header[col] = text(c.value); });
  const cols = {};
  header.forEach((h, col) => { if (h !== undefined) { const k = h.toLowerCase().trim(); if (!(k in cols)) cols[k] = col; } });
  const idCol = ['student id', 'scn', 'id', 'cadet id', 'student_id'].map(c => cols[c]).find(c => c !== undefined);
  const nameCol = ['name', 'student name', 'cadet name', 'full name'].map(c => cols[c]).find(c => c !== undefined);
  if (idCol === undefined || nameCol === undefined)
    throw new Error(`Could not find ID/Name columns in the roster. Found columns: ${header.filter(h => h !== undefined).join(', ')}. Expected something like 'Student ID' and 'Name'.`);
  const roster = new Map();
  for (let r = 2; r <= ws.rowCount; r++) {
    const row = ws.getRow(r);
    const raw = row.getCell(idCol).value;
    if (raw === null || raw === undefined || raw === '') continue;
    const sid = text(raw).trim();
    const nm = row.getCell(nameCol).value;
    const name = (nm === null || nm === undefined || nm === '') ? 'nan' : text(nm).trim();
    if (sid && sid.toLowerCase() !== 'nan') roster.set(sid, name);
  }
  return roster;
}

// ---------- review image ----------

export function makeReviewOverlay(img, template, decoded, key) {
  const ov = copyMat(img);
  let qi = 0;
  const cents = bubbleCentres(decoded.M, template, decoded.offsets);
  for (const row of cents) {
    const a = decoded.answers[qi], st = decoded.statuses[qi];
    const k = qi < key.length ? key[qi] : null;
    if (a !== null) {
      const [px, py] = row[a];
      const color = k !== null ? (a === k ? [0, 150, 0, 255] : [0, 0, 220, 255]) : [180, 130, 0, 255];
      cv.circle(ov, new cv.Point(pyInt(px), pyInt(py)), 17, new cv.Scalar(...color), 5);
    }
    if (st !== 'single') {
      const [px, py] = row[0];
      cv.putText(ov, st, new cv.Point(Math.max(0, pyInt(px) - 40), pyInt(py) - 22), cv.FONT_HERSHEY_SIMPLEX, 0.8, new cv.Scalar(0, 140, 255, 255), 3);
    }
    qi++;
  }
  return ov;
}

// Half-size RGBA pixels for the review image (the caller turns them into a JPEG).
export function overlayPixels(ov) {
  const small = new cv.Mat();
  cv.resize(ov, small, new cv.Size(0, 0), 0.5, 0.5, cv.INTER_AREA);
  const rgba = new cv.Mat(); cv.cvtColor(small, rgba, cv.COLOR_BGR2RGBA);
  const out = { width: rgba.cols, height: rgba.rows, data: new Uint8ClampedArray(rgba.data) };
  small.delete(); rgba.delete();
  return out;
}

// ---------- one page, start to finish (_grade_page) ----------

export function gradePage(doc, pageIdx, ctx, meta, wantOverlay = true) {
  const { img, gray } = renderPage(doc, pageIdx);
  const entry = { sheet_id: meta.sheet_id, file: meta.file, page: pageIdx + 1 };
  let r;
  try { r = decodeWithRescue(img, gray, ctx.template); }
  catch (e) {
    img.delete(); gray.delete();
    Object.assign(entry, { error: String(e.message || e), student_id: null, name: null });
    return { entry, statuses: null, overlay: null };
  }
  const notes = [...r.notes, ...scanWarnings(r.gray)];
  const d = r.decoded;
  const grade = gradeSheet(d.answers, d.statuses, ctx.key, ctx.sections, ctx.categories);
  const [name, matchStatus, matchedId] = matchRoster(d.scn, ctx.roster);
  const secondary = {};
  if (ctx.checks.includes('local')) secondary.local_flags = localSearch(r.gray, d.M, ctx.template, d.answers, d.statuses, d.offsets);
  if (ctx.checks.includes('block6')) secondary.block6_raw = block6Check(r.gray, d.M, ctx.template);
  Object.assign(entry, {
    student_id: d.scn, test_id: d.tcn, name, roster_status: matchStatus, matched_id: matchedId,
    overall: grade.overall, sections: grade.sections, categories: grade.categories, detail: grade.detail,
    secondary, scan_notes: notes,
  });
  let overlay = null;
  if (wantOverlay) { const ov = makeReviewOverlay(r.img, ctx.template, d, ctx.key); overlay = overlayPixels(ov); ov.delete(); }
  if (r.img !== img) r.img.delete();
  if (r.gray !== gray) r.gray.delete();
  img.delete(); gray.delete();
  return { entry, statuses: d.statuses, overlay, fills: d.fills };
}

// The key: template + key answers (build_template + load_key).
export function readKey(keyDoc, templateDoc, wantOverlay = true) {
  const template = buildTemplate(templateDoc || keyDoc, 0);
  const { img, gray } = renderPage(keyDoc, 0);
  const r = decodeWithRescue(img, gray, template);
  const decoded = r.decoded;
  decoded.scan_notes = [...r.notes, ...scanWarnings(r.gray)];
  let overlay = null;
  if (wantOverlay) { const ov = makeReviewOverlay(r.img, template, decoded, decoded.answers); overlay = overlayPixels(ov); ov.delete(); }
  if (r.img !== img) r.img.delete();
  if (r.gray !== gray) r.gray.delete();
  img.delete(); gray.delete();
  return { template, keyDecoded: decoded, overlay };
}

// Everything after the pages are read (the end of run_batch).
export function finishBatch({ results, statusesList, roster, keyDecoded, sections, categories, checks }) {
  const key = keyDecoded.answers, keyStatus = keyDecoded.statuses;
  const seen = new Set();
  for (const r of results) { if (r.matched_id != null) seen.add(r.matched_id); delete r.matched_id; }
  let block6Summary = null;
  if (checks.includes('block6')) {
    const [reliable, frac] = block6IsReliable(statusesList.filter(Boolean));
    block6Summary = { reliable, blank_fraction: Math.round(frac * 1000) / 1000 };
    for (const r of results) {
      const raw = r.secondary && r.secondary.block6_raw;
      if (!raw) continue;
      r.secondary.block6 = reliable ? raw : { status: 'disabled', detected_n: raw.detected_n, offset_px: null };
      delete r.secondary.block6_raw;
    }
  }
  for (const r of results) {
    const sec = r.secondary || {};
    r.secondary_flag_count = (sec.local_flags || []).length + ((sec.block6 || {}).status === 'drift' ? 1 : 0);
  }
  const absentees = roster && roster.size ? [...roster].filter(([sid]) => !seen.has(sid)).map(([student_id, name]) => ({ student_id, name })) : [];
  const qToCat = {};
  if (categories) for (const [n, qs] of Object.entries(categories)) for (const q of qs) qToCat[q] = n;
  const lastQ = sections.length ? Math.max(...sections.map(s => s[2])) : key.length;
  const qStats = [];
  for (let qi = 0; qi < Math.min(key.length, lastQ); qi++) {
    if (key[qi] === null) continue;
    let correct = 0, incorrect = 0, blank = 0, multiple = 0;
    for (const r of results) {
      if (!r.detail) continue;
      const res = r.detail[qi].result;
      if (res === 'correct') correct++; else if (res === 'incorrect') incorrect++;
      else if (res === 'blank') blank++; else if (res === 'multiple') multiple++;
    }
    const n = correct + incorrect + blank + multiple;
    qStats.push({ q: qi + 1, correct, incorrect, blank, multiple, n, pct_correct: n ? pctRound(correct, n) : null, category: qToCat[qi + 1] ?? null });
  }
  const keyBlankInRange = [];
  for (let q = 1; q <= Math.min(lastQ, keyStatus.length); q++) if (keyStatus[q - 1] === 'blank') keyBlankInRange.push(q);
  const keyFlagged = [];
  keyStatus.slice(0, lastQ).forEach((s, i) => { if (s === 'multiple') keyFlagged.push(i + 1); });
  return {
    key_flagged: keyFlagged, key_blank_in_range: keyBlankInRange, key_scan_notes: keyDecoded.scan_notes || [],
    key_sheet_id: 'KEY', results, absentees, question_stats: qStats,
    sections: sections.map(s => s[0]), category_names: categories ? Object.keys(categories) : [],
    category_defs: categories ? Object.fromEntries(Object.entries(categories).map(([n, qs]) => [n, [...qs].sort((a, b) => a - b)])) : {},
    secondary_checks_run: [...checks].sort(), block6_summary: block6Summary, roster: roster ? Object.fromEntries(roster) : {},
  };
}
