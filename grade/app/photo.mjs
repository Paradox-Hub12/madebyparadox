// JustGrade: reading a phone photo of a DLI Form 6748a sheet (browser version only).
// Scanned PDFs never come here: they keep the scan path in engine.mjs unchanged.
//
// 1. Find the paper, then the black alignment marks: 7 along the top, 20 down the left
//    (as few as 10 when the photo cuts the edge off).
// 2. Fit a perspective transform from the built-in layout's marks to the photo's and
//    straighten the photo onto the layout (300 dpi).
// 3. Line up again on the printed bubbles themselves (the marks sit on two edges only),
//    checking the rows above and below, since bubble rows look alike.
// 4. Fit each column of bubbles and the ID box on its own printed circles.
// 5. Flatten the lighting and read every row with the scan rules.
// 6. Pencil that catches the light looks pale grey: rows read as blank get a second
//    look at how un-green (grey) each bubble is.
// Anything that cannot be lined up safely is refused with a "retake" message.
import { PHOTO_TEMPLATE as TPL } from './photo-template.mjs';
import { getCv, sampleFillScore, applyAffine, detectAllCircles, sheetBlankCutoff, classifyRow,
         npMedian, gradeSheet, matchRoster } from './engine.mjs';

const TPL_W = 2480, TPL_H = 3505, RADIUS = 15;
const MAX_SIDE = 2400;       // phone photos are shrunk to this long side first
const MIN_SIDE = 1200;       // smaller and the bubbles are too small to read
const MIN_BLOCK_MATCH = 60;  // of 80 printed bubbles per column (filled ones aren't found as circles)
const GREY_MARK = 30.0;      // empty rows reach at most ~13 on the greyness measure
const GREY_LEAD = 20.0;
const ID_MARK_LEAD = 40.0;   // a bubbled ID digit reads 100+ above its column's empty bubbles

const REG = TPL.reg_points;                       // 7 top + 20 left
const ANS = TPL.answer_grid.flat(2);              // 480 answer bubbles
const ALL_BUBBLES = [...ANS, ...TPL.scn_grid.flat()];
const ROW_PITCH = (TPL.answer_grid[0][19][0][1] - TPL.answer_grid[0][0][0][1]) / 19.0;

export class Retake extends Error { constructor(m) { super(m); this.name = 'Retake'; } }

// ---------- small maths ----------
const hyp = (a, b) => Math.hypot(a, b);
function matmul3(A, B) {
  const C = new Array(9).fill(0);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) C[i * 3 + j] += A[i * 3 + k] * B[k * 3 + j];
  return C;
}
const persp = (H, [x, y]) => { const w = H[6] * x + H[7] * y + H[8]; return [(H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w]; };
const ptsMat = (cv, pts) => cv.matFromArray(pts.length, 1, cv.CV_64FC2, pts.flatMap(p => [p[0], p[1]]));

function findHomography(src, dst, method = 0, thr = 3) {
  const cv = getCv();
  const a = ptsMat(cv, src), b = ptsMat(cv, dst);
  const H = cv.findHomography(a, b, method, thr);
  a.delete(); b.delete();
  if (H.empty()) { H.delete(); return null; }
  const out = Array.from(H.data64F); H.delete();
  return out;
}
function estimateAffine(src, dst, method, thr) {
  const cv = getCv();
  const a = ptsMat(cv, src), b = ptsMat(cv, dst), inl = new cv.Mat();
  const M = cv.estimateAffine2D(a, b, inl, method, thr, 2000, 0.99, 10);
  a.delete(); b.delete(); inl.delete();
  if (M.empty()) { M.delete(); return null; }
  const d = M.data64F, out = [[d[0], d[1], d[2]], [d[3], d[4], d[5]]];
  M.delete();
  return out;
}
// nearest circle to each predicted point: [index, distance]
function nearest(C, pred) {
  return pred.map(([px, py]) => {
    let bi = -1, bd = Infinity;
    for (let i = 0; i < C.length; i++) { const d = hyp(C[i][0] - px, C[i][1] - py); if (d < bd) { bd = d; bi = i; } }
    return [bi, bd];
  });
}

// ---------- photo in ----------
function prepare(rgba) {
  const cv = getCv();
  const { width: w, height: h } = rgba;
  if (Math.max(w, h) < MIN_SIDE) throw new Retake('The photo is too small. Use the full camera resolution.');
  const src = cv.matFromImageData(rgba);
  const bgr = new cv.Mat(); cv.cvtColor(src, bgr, cv.COLOR_RGBA2BGR); src.delete();
  if (Math.max(w, h) <= MAX_SIDE) return bgr;
  const f = MAX_SIDE / Math.max(w, h), out = new cv.Mat();
  cv.resize(bgr, out, new cv.Size(Math.round(w * f), Math.round(h * f)), 0, 0, cv.INTER_AREA);
  bgr.delete();
  return out;
}

function paperMask(img) {
  const cv = getCv();
  const hsv = new cv.Mat(); cv.cvtColor(img, hsv, cv.COLOR_BGR2HSV);
  const ch = new cv.MatVector(); cv.split(hsv, ch); const v = ch.get(2);
  const tmp = new cv.Mat();
  const otsu = cv.threshold(v, tmp, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU);
  const bright = new cv.Mat(); cv.threshold(v, bright, Math.min(140, otsu), 1, cv.THRESH_BINARY);
  const lab = new cv.Mat(), st = new cv.Mat(), cen = new cv.Mat();
  const n = cv.connectedComponentsWithStats(bright, lab, st, cen, 8, cv.CV_32S);
  let k = 1, best = -1;
  for (let i = 1; i < n; i++) { const a = st.intAt(i, cv.CC_STAT_AREA); if (a > best) { best = a; k = i; } }
  const m = cv.Mat.zeros(img.rows, img.cols, cv.CV_8U);
  const L = lab.data32S, md = m.data;
  for (let i = 0; i < L.length; i++) if (L[i] === k) md[i] = 255;
  const cnts = new cv.MatVector(), hier = new cv.Mat();
  cv.findContours(m, cnts, hier, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);
  let bi = 0, ba = -1;
  for (let i = 0; i < cnts.size(); i++) { const a = cv.contourArea(cnts.get(i)); if (a > ba) { ba = a; bi = i; } }
  const hull = new cv.Mat(); cv.convexHull(cnts.get(bi), hull, false, true);
  const out = cv.Mat.zeros(img.rows, img.cols, cv.CV_8U);
  const hv = new cv.MatVector(); hv.push_back(hull);
  cv.fillPoly(out, hv, new cv.Scalar(255));
  [hsv, ch, v, tmp, bright, lab, st, cen, m, cnts, hier, hull, hv].forEach(x => x.delete());
  return out;
}

function markCandidates(img, mask) {
  const cv = getCv();
  const W = img.cols, H = img.rows, d = img.data, md = mask.data;
  const bw = cv.Mat.zeros(H, W, cv.CV_8U), b = bw.data;
  for (let i = 0, p = 0; i < W * H; i++, p += 3) {
    const mx = Math.max(d[p], d[p + 1], d[p + 2]);      // black ink is dark in every channel; green print is not
    if (mx < 110 && md[i] > 0) b[i] = 1;
  }
  const lab = new cv.Mat(), st = new cv.Mat(), cen = new cv.Mat();
  const n = cv.connectedComponentsWithStats(bw, lab, st, cen, 8, cv.CV_32S);
  const L = lab.data32S, out = [];
  for (let i = 1; i < n; i++) {
    const x = st.intAt(i, 0), y = st.intAt(i, 1), w = st.intAt(i, 2), h = st.intAt(i, 3), a = st.intAt(i, 4);
    if (a < 20 || a > 2500) continue;
    const pts = [];
    for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) if (L[yy * W + xx] === i) pts.push(xx, yy);
    const pm = cv.matFromArray(pts.length / 2, 1, cv.CV_32FC2, pts);
    const r = cv.minAreaRect(pm); pm.delete();
    const rw = r.size.width, rh = r.size.height;
    const lng = Math.max(rw, rh), sht = Math.min(rw, rh);
    if (sht < 4 || sht > 30 || lng / Math.max(sht, 1) < 1.15 || lng / sht > 5) continue;
    if (a / (rw * rh + 1e-6) < 0.82) continue;          // a solid bar, not a pencil scribble
    out.push([cen.doubleAt(i, 0), cen.doubleAt(i, 1)]);
  }
  [bw, lab, st, cen].forEach(m => m.delete());
  return out;
}

function evenRun(pts, n) {
  const s = [...pts].sort((p, q) => p[1] - q[1]);
  let best = null;
  for (let i = 0; i + n <= s.length; i++) {
    const w = s.slice(i, i + n);
    const gaps = [];
    for (let j = 0; j + 1 < w.length; j++) gaps.push(hyp(w[j + 1][0] - w[j][0], w[j + 1][1] - w[j][1]));
    if (Math.min(...gaps) <= 0) continue;
    let score = 0;
    for (let j = 1; j < gaps.length; j++) score = Math.max(score, Math.abs(Math.log(gaps[j] / gaps[j - 1])));
    if (best === null || score < best[0]) best = [score, w];
  }
  return best;
}
function lineInliers(c, p, q, tol) {
  const dx = q[0] - p[0], dy = q[1] - p[1], len = hyp(dx, dy) + 1e-9, nx = -dy / len, ny = dx / len;
  return c.filter(x => Math.abs((x[0] - p[0]) * nx + (x[1] - p[1]) * ny) <= tol);
}

function findMarks(img) {
  const mask = paperMask(img);
  const cands = markCandidates(img, mask);
  let left = Infinity, top = Infinity, right = -1, bottom = -1;
  const md = mask.data, W = mask.cols;
  for (let i = 0; i < md.length; i++) if (md[i]) { const x = i % W, y = (i - x) / W; if (x < left) left = x; if (x > right) right = x; if (y < top) top = y; if (y > bottom) bottom = y; }
  mask.delete();
  const pw = right - left, ph = bottom - top;
  // left column: the full 20 if possible; a photo with the edge cut off may show fewer
  const L = cands.filter(c => c[0] < left + 0.3 * pw);
  let bestCol = null;
  for (let a = 0; a < L.length; a++) for (let b = a + 1; b < L.length; b++) {
    const p = L[a], q = L[b];
    if (Math.abs(q[1] - p[1]) < 0.2 * ph || Math.abs(q[0] - p[0]) > 0.5 * Math.abs(q[1] - p[1])) continue;
    const inl = lineInliers(L, p, q, 6);
    for (let n = Math.min(20, inl.length); n > 9; n--) {
      const r = evenRun(inl, n);
      if (r && r[0] < 0.25) {
        if (bestCol === null || n > bestCol.n || (n === bestCol.n && -r[0] > -bestCol.score)) bestCol = { n, score: r[0], pts: r[1] };
        break;
      }
    }
  }
  // top row: 5 evenly spaced + the pair about 11 gaps to the right
  const T = cands.filter(c => c[1] < top + 0.12 * ph);
  let bestTop = null;
  for (let i = 0; i < T.length; i++) for (let j = 0; j < T.length; j++) {
    if (i === j || T[j][0] <= T[i][0] + 0.2 * pw) continue;
    const xs = lineInliers(T, T[i], T[j], 5).sort((p, q) => p[0] - q[0]);
    if (xs.length < 7) continue;
    for (let s = 0; s + 5 <= xs.length; s++) {
      const five = xs.slice(s, s + 5);
      const gaps = [];
      for (let k = 0; k < 4; k++) gaps.push(hyp(five[k + 1][0] - five[k][0], five[k + 1][1] - five[k][1]));
      if (Math.max(...gaps) / Math.min(...gaps) > 1.3) continue;
      const g0 = gaps.reduce((x, y) => x + y, 0) / 4;
      const rest = xs.slice(s + 5);
      for (let k = 0; k + 1 < rest.length; k++) {
        const gp = hyp(rest[k + 1][0] - rest[k][0], rest[k + 1][1] - rest[k][1]);
        const far = hyp(rest[k][0] - five[4][0], rest[k][1] - five[4][1]);
        if (0.8 < gp / g0 && gp / g0 < 1.25 && 8 < far / g0 && far / g0 < 14) {
          const sc = Math.abs(Math.log(gp / g0)) + Math.abs(Math.log((far / g0) / 11.1));
          if (bestTop === null || sc < bestTop.score) bestTop = { score: sc, pts: [...five, rest[k], rest[k + 1]] };
          break;
        }
      }
    }
  }
  return { top: bestTop, col: bestCol };
}

// ---------- straightening ----------
function warp(img, H, cubic) {
  const cv = getCv();
  const Hm = cv.matFromArray(3, 3, cv.CV_64F, H), out = new cv.Mat();
  cv.warpPerspective(img, out, Hm, new cv.Size(TPL_W, TPL_H), (cubic ? cv.INTER_CUBIC : cv.INTER_LINEAR) | cv.WARP_INVERSE_MAP,
                     cv.BORDER_CONSTANT, new cv.Scalar(255, 255, 255, 255));
  Hm.delete();
  return out;
}
function toGray(bgr) { const cv = getCv(); const g = new cv.Mat(); cv.cvtColor(bgr, g, cv.COLOR_BGR2GRAY); return g; }

function refineOnBubbles(gray) {
  const C = detectAllCircles(gray);
  if (C.length < 50) return null;
  let H = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  for (const radius of [60, 30, 15, 8]) {
    const nn = nearest(C, ALL_BUBBLES.map(p => persp(H, p)));
    const src = [], dst = [];
    nn.forEach(([i, d], k) => { if (d <= radius) { src.push(ALL_BUBBLES[k]); dst.push(C[i]); } });
    if (src.length < 40) return radius === 60 ? null : H;
    const H2 = findHomography(src, dst, getCv().RANSAC, 5.0);
    if (!H2) break;
    H = H2;
  }
  // rows of bubbles look alike: keep the row shift where the most printed bubbles line up
  let best = null;
  for (const k of [-3, -2, -1, 0, 1, 2, 3]) {
    const Hk = matmul3(H, [1, 0, 0, 0, 1, k * ROW_PITCH, 0, 0, 1]);
    const n = nearest(C, ANS.map(p => persp(Hk, p))).filter(([, d]) => d <= 8).length;
    if (best === null || n > best.n) best = { n, k, Hk };
  }
  if (best.k !== 0) {
    H = best.Hk;
    const nn = nearest(C, ALL_BUBBLES.map(p => persp(H, p)));
    const src = [], dst = [];
    nn.forEach(([i, d], k) => { if (d <= 8) { src.push(ALL_BUBBLES[k]); dst.push(C[i]); } });
    const H2 = src.length >= 4 ? findHomography(src, dst, getCv().RANSAC, 5.0) : null;
    if (H2) H = H2;
  }
  return H;
}
function bubbleFit(gray) {
  const C = detectAllCircles(gray);
  if (!C.length) return 0;
  return nearest(C, ANS).filter(([, d]) => d <= 6).length;
}

function flattenLight(gray) {
  const cv = getCv();
  // worked out at a quarter of the size: the lighting changes slowly, and this is ~50x faster
  const small = new cv.Mat();
  cv.resize(gray, small, new cv.Size(Math.trunc(gray.cols / 4), Math.trunc(gray.rows / 4)), 0, 0, cv.INTER_AREA);
  const bg = new cv.Mat(), k = cv.getStructuringElement(cv.MORPH_ELLIPSE, new cv.Size(11, 11));
  cv.morphologyEx(small, bg, cv.MORPH_CLOSE, k);
  const bg2 = new cv.Mat(); cv.GaussianBlur(bg, bg2, new cv.Size(0, 0), 3.75);
  const bg3 = new cv.Mat(); cv.resize(bg2, bg3, new cv.Size(gray.cols, gray.rows), 0, 0, cv.INTER_LINEAR);
  const out = new cv.Mat(); cv.divide(gray, bg3, out, 255);
  [small, bg, k, bg2, bg3].forEach(m => m.delete());
  return out;
}
function greyness(bgr) {
  const cv = getCv();
  const out = new cv.Mat(bgr.rows, bgr.cols, cv.CV_8U), d = bgr.data, o = out.data;
  for (let i = 0, p = 0; i < o.length; i++, p += 3) {
    const a = d[p], b = d[p + 1], c = d[p + 2];
    const sat = Math.max(a, b, c) - Math.min(a, b, c);
    o[i] = Math.max(0, Math.min(255, 255 - 3 * sat));
  }
  return out;
}

// ---------- reading ----------
function fitRegion(C, P, M0 = null) {
  const cv = getCv();
  let M = M0 || [[1, 0, 0], [0, 1, 0]], n = 0;
  if (!C.length) return { M, n };
  for (const radius of [40, 20, 10, 6]) {
    const pred = P.map(p => applyAffine(M, p));
    const nn = nearest(C, pred);
    const src = [], dst = [];
    nn.forEach(([i, d], k) => { if (d <= radius) { src.push(P[k]); dst.push(C[i]); } });
    if (src.length < 8) break;
    const M2 = radius >= 20 ? estimateAffine(src, dst, cv.RANSAC, 4) : estimateAffine(src, dst, cv.LMEDS, 3);
    if (!M2) break;
    M = M2; n = src.length;
  }
  return { M, n };
}
// The ID box's rows (digits 0-9) look alike too: start one row up, level and one row down,
// and keep the fit where the most printed circles line up.
function fitIdRegion(C, grid) {
  const pitch = (grid[9][0][1] - grid[0][0][1]) / 9.0;
  let best = null;
  for (const k of [0, -1, 1]) {
    const r = fitRegion(C, grid.flat(), [[1, 0, 0], [0, 1, k * pitch]]);
    if (best === null || r.n > best.n) best = r;
  }
  return best;
}
function decodeIdPhoto(gray, M, grid) {
  let out = '';
  for (let c = 0; c < grid[0].length; c++) {
    const f = [];
    for (let r = 0; r < 10; r++) { const [x, y] = applyAffine(M, grid[r][c]); f.push(sampleFillScore(gray, x, y, RADIUS)); }
    const med = npMedian(f);
    const o = [...f.keys()].sort((a, b) => f[b] - f[a]);
    const top = f[o[0]] - med, sec = f[o[1]] - med;
    if (top < ID_MARK_LEAD) continue;
    out += sec >= 0.45 * top ? '?' : String(o[0]);
  }
  return out;
}

function decodeWarped(flat, grey, questionsUsed) {
  const C = detectAllCircles(flat);
  const rows = [], blockM = [], matched = [], centres = [];
  for (const block of TPL.answer_grid) {
    const { M, n } = fitRegion(C, block.flat());
    blockM.push(M); matched.push(n);
    for (const row of block) {
      const cr = row.map(p => applyAffine(M, p));
      centres.push(cr);
      rows.push(cr.map(([x, y]) => sampleFillScore(flat, x, y, RADIUS)));
    }
  }
  const base = npMedian(rows.flat());
  const cutoff = sheetBlankCutoff(rows);
  const answers = [], statuses = [];
  for (const f of rows) { const [a, s] = classifyRow(f, base, cutoff); answers.push(a); statuses.push(s); }
  // shiny pencil: rows read as blank get a second look at how grey (un-green) each bubble is
  const rescued = [];
  for (let qi = 0; qi < rows.length; qi++) {
    if (statuses[qi] !== 'blank') continue;
    const gf = centres[qi].map(([x, y]) => sampleFillScore(grey, x, y, RADIUS));
    const o = [...gf.keys()].sort((a, b) => gf[a] - gf[b]);
    const spread = Math.max(...gf) - gf[o[0]], lead = gf[o[1]] - gf[o[0]];
    if (spread >= GREY_MARK && lead >= GREY_LEAD) { answers[qi] = o[0]; statuses[qi] = 'single'; rescued.push(qi + 1); }
  }
  const s = fitIdRegion(C, TPL.scn_grid), t = fitIdRegion(C, TPL.tcn_grid);
  const need = Math.ceil(Math.min(Math.max(questionsUsed, 1), 120) / 20);
  const bad = [];
  for (let i = 0; i < need; i++) if (matched[i] < MIN_BLOCK_MATCH) bad.push(i + 1);
  if (bad.length) throw new Retake(`Part of the sheet could not be lined up (column${bad.length > 1 ? 's' : ''} ${bad.join(', ')}). Get the whole sheet in the photo, flat, with no shadow over it.`);
  return { answers, statuses, scn: decodeIdPhoto(flat, s.M, TPL.scn_grid), tcn: decodeIdPhoto(flat, t.M, TPL.tcn_grid),
           blank_cutoff: cutoff, rescued, matched, centres };
}

// Read one photo. rgba: ImageData-like {width, height, data}. Returns the decoded page and
// the straightened colour page (BGR Mat, caller deletes) for the review image.
export function readPhoto(rgba, questionsUsed = 100) {
  const cv = getCv();
  const img = prepare(rgba);
  // a phone held sideways, or a sheet upside down: when the marks aren't found, turn the photo and look again
  let first = null;
  try {
    for (const rot of [null, cv.ROTATE_180, cv.ROTATE_90_CLOCKWISE, cv.ROTATE_90_COUNTERCLOCKWISE]) {
      let im = img;
      if (rot !== null) { im = new cv.Mat(); cv.rotate(img, im, rot); }
      try { return readOriented(im, questionsUsed, rot !== null); }
      catch (e) {
        if (!(e instanceof Retake) || !e.noMarks) throw e;
        first = first || e;
      } finally { if (im !== img) im.delete(); }
    }
    throw first;
  } finally { img.delete(); }
}

function readOriented(img, questionsUsed, turned) {
  {
    const { top, col } = findMarks(img);
    if (!top || !col) { const e = new Retake('Could not find the black marks along the top and left edge. Get the whole sheet in the photo, flat and in focus.'); e.noMarks = true; throw e; }
    const n = col.pts.length;
    const span = hyp(col.pts[n - 1][0] - col.pts[0][0], col.pts[n - 1][1] - col.pts[0][1]) * 19.0 / Math.max(n - 1, 1);
    if (span < 0.35 * Math.max(img.rows, img.cols)) throw new Retake('The sheet is too small in the photo. Move closer so the sheet fills the picture.');
    const page = [...top.pts, ...col.pts];
    // where does the visible run start? the gap from the top row to its first mark, counted in mark
    // spacings, is about 10.2 for row 1 on whole-sheet photos: try that row and its neighbours
    const t5 = top.pts.slice(0, 5), dvx = t5[4][0] - t5[0][0], dvy = t5[4][1] - t5[0][1], dl = hyp(dvx, dvy);
    const est = Math.abs((col.pts[0][0] - t5[0][0]) * (-dvy / dl) + (col.pts[0][1] - t5[0][1]) * (dvx / dl))
              / hyp(col.pts[1][0] - col.pts[0][0], col.pts[1][1] - col.pts[0][1]);
    const k0 = Math.round(est - 10.2);
    let ks = n === 20 ? [0] : [k0, k0 - 1, k0 + 1].filter(k => k >= 0 && k <= 20 - n);
    if (!ks.length) ks = Array.from({ length: 21 - n }, (_, i) => i);
    let best = null;
    for (const k of ks) {
      const src = [...REG.slice(0, 7), ...REG.slice(7 + k, 7 + k + n)];
      let Hk = findHomography(src, page, 0);
      if (!Hk) continue;
      if (n === 20) { best = { Hk }; break; }
      // with a partial column, which rows are these marks? keep the one where the bubbles line up
      let w = warp(img, Hk, false), g = toGray(w); w.delete();
      const Hb = refineOnBubbles(g); g.delete();
      if (!Hb) continue;
      Hk = matmul3(Hk, Hb);
      w = warp(img, Hk, false); g = toGray(w); w.delete();
      const sc = bubbleFit(g); g.delete();
      if (!best || sc > best.sc) best = { Hk, sc };
    }
    if (!best) throw new Retake('The photo is blurred or the sheet is partly hidden. Hold the phone still and get the whole sheet in.');
    let H = best.Hk;
    let warped = warp(img, H, true), gray = toGray(warped);
    const Hb = refineOnBubbles(gray);
    if (Hb) { H = matmul3(H, Hb); warped.delete(); gray.delete(); warped = warp(img, H, true); gray = toGray(warped); }
    const grey = greyness(warped), flat = flattenLight(gray);
    gray.delete();
    try {
      const decoded = decodeWarped(flat, grey, questionsUsed);
      decoded.turned = turned;
      return { decoded, page: warped };
    } catch (e) { warped.delete(); throw e; }
    finally { grey.delete(); flat.delete(); }
  }
}

function photoNotes(decoded) {
  const n = [];
  if (decoded.rescued.length) n.push(`${decoded.rescued.length === 1 ? 'Question ' + decoded.rescued[0] + ' was' : 'Questions ' + decoded.rescued.join(', ') + ' were'} pale (pencil catching the light) and read from colour: check ${decoded.rescued.length === 1 ? 'it' : 'them'}.`);
  return n;
}

function overlay(page, decoded, key) {
  const cv = getCv();
  const ov = new cv.Mat(); page.copyTo(ov);
  decoded.centres.forEach((row, qi) => {
    const a = decoded.answers[qi], st = decoded.statuses[qi], k = qi < key.length ? key[qi] : null;
    if (a !== null) {
      const [x, y] = row[a];
      const color = k !== null ? (a === k ? [0, 150, 0, 255] : [0, 0, 220, 255]) : [180, 130, 0, 255];
      cv.circle(ov, new cv.Point(Math.trunc(x), Math.trunc(y)), 17, new cv.Scalar(...color), 5);
    }
    if (st !== 'single') {
      const [x, y] = row[0];
      cv.putText(ov, st, new cv.Point(Math.max(0, Math.trunc(x) - 40), Math.trunc(y) - 22), cv.FONT_HERSHEY_SIMPLEX, 0.8, new cv.Scalar(0, 140, 255, 255), 3);
    }
  });
  const small = new cv.Mat(); cv.resize(ov, small, new cv.Size(0, 0), 0.5, 0.5, cv.INTER_AREA);
  const rgba = new cv.Mat(); cv.cvtColor(small, rgba, cv.COLOR_BGR2RGBA);
  const out = { width: rgba.cols, height: rgba.rows, data: new Uint8ClampedArray(rgba.data) };
  [ov, small, rgba].forEach(m => m.delete());
  return out;
}

// The answer key, from a photo.
export function readPhotoKey(rgba, questionsUsed = 100) {
  const { decoded, page } = readPhoto(rgba, questionsUsed);
  decoded.scan_notes = photoNotes(decoded);
  const ov = overlay(page, decoded, decoded.answers);
  page.delete();
  const { centres, ...kd } = decoded;
  return { keyDecoded: kd, overlay: ov };
}

// One student sheet, from a photo: the same entry a scanned page gets (gradePage).
export function gradePhoto(rgba, ctx, meta) {
  const entry = { sheet_id: meta.sheet_id, file: meta.file, page: 1 };
  const lastQ = ctx.sections.length ? Math.max(...ctx.sections.map(s => s[2])) : 100;
  const { decoded: d, page } = readPhoto(rgba, lastQ);   // a Retake is thrown to the caller: nothing is added
  const grade = gradeSheet(d.answers, d.statuses, ctx.key, ctx.sections, ctx.categories);
  const [name, matchStatus, matchedId] = matchRoster(d.scn, ctx.roster);
  Object.assign(entry, {
    student_id: d.scn, test_id: d.tcn, name, roster_status: matchStatus, matched_id: matchedId,
    overall: grade.overall, sections: grade.sections, categories: grade.categories, detail: grade.detail,
    secondary: {}, scan_notes: photoNotes(d),
  });
  const ov = overlay(page, d, ctx.key);
  page.delete();
  return { entry, statuses: d.statuses, answers: d.answers, overlay: ov };
}
