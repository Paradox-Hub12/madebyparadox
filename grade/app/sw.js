// JustGrade web app: opens offline from its own cache. The page is fetched fresh when online, so updates arrive by themselves.
const CACHE = 'justgrade-1.3.0-2c48849d69', FILES = ["./", "LICENSES.txt", "alcpt_score_manager.html", "engine.mjs", "fonts/bricolage-grotesque-latin-700-normal.woff2", "fonts/bricolage-grotesque-latin-800-normal.woff2", "fonts/inter-latin-400-normal.woff2", "fonts/inter-latin-500-normal.woff2", "fonts/inter-latin-600-normal.woff2", "fonts/inter-latin-700-normal.woff2", "fonts/jetbrains-mono-latin-400-normal.woff2", "fonts/jetbrains-mono-latin-500-normal.woff2", "fonts/jetbrains-mono-latin-700-normal.woff2", "fonts/jetbrains-mono-latin-800-normal.woff2", "icon.png", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon.svg", "icons/maskable-192.png", "icons/maskable-512.png", "lib/exceljs.min.js", "lib/mupdf/LICENSE", "lib/mupdf/mupdf-wasm.js", "lib/mupdf/mupdf-wasm.wasm", "lib/mupdf/mupdf.js", "lib/opencv.js", "lib/papaparse.min.js", "lib/xlsx.full.min.js", "local-api.js", "manifest.webmanifest", "photo-template.mjs", "photo.mjs", "worker.js"];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('justgrade-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || !u.pathname.startsWith(new URL('./', self.registration.scope).pathname)) return;
  if (r.mode === 'navigate') {   // the app itself: newest when online, cached copy when offline
    e.respondWith(fetch(r).then(res => { const c = res.clone(); if (res.ok) caches.open(CACHE).then(x => x.put('./', c)); return res; }).catch(() => caches.match('./')));
    return;
  }
  e.respondWith(caches.match(r, { ignoreSearch: true }).then(hit => hit || fetch(r)));
});
