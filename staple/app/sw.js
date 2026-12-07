// JustStaple web app: works offline from its own cache. A new version waits until the person presses Update now.
const CACHE = 'juststaple-1.4.0-2c9cff77e5', FILES = ["./","credits.html","icons/apple-touch-icon.png","icons/icon-192.png","icons/icon-512.png","icons/icon.svg","icons/maskable-192.png","icons/maskable-512.png","icons/maskable.svg","lib/Sortable.min.js","lib/pdf-lib.min.js","lib/pdf.min.js","lib/pdf.worker.min.js","licenses/bricolage.txt","licenses/inter.txt","licenses/jetbrains-mono.txt","licenses/pdf-lib.txt","licenses/pdfjs.txt","licenses/sortablejs.txt","manifest.webmanifest","privacy.html","version.json"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))));
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.endsWith('/version.json')) { e.respondWith(fetch(r, { cache: 'no-store' }).catch(() => caches.match(r, { ignoreSearch: true }))); return; } // always ask the site
  e.respondWith(caches.match(r, { ignoreSearch: true }).then(hit => hit || fetch(r).catch(() => r.mode === 'navigate' ? caches.match('./') : Response.error())));
});
