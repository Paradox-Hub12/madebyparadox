const CACHE = 'juststaple-1.0.0-d69869697a', FILES = ["./","credits.html","icons/apple-touch-icon.png","icons/icon-192.png","icons/icon-512.png","icons/icon.svg","icons/maskable-192.png","icons/maskable-512.png","icons/maskable.svg","lib/Sortable.min.js","lib/pdf-lib.min.js","lib/pdf.min.js","lib/pdf.worker.min.js","licenses/bricolage.txt","licenses/inter.txt","licenses/jetbrains-mono.txt","licenses/pdf-lib.txt","licenses/pdfjs.txt","licenses/sortablejs.txt","manifest.webmanifest","privacy.html"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  e.respondWith(caches.match(r, { ignoreSearch: true }).then(hit => hit || fetch(r).catch(() => r.mode === 'navigate' ? caches.match('./') : Response.error())));
});
