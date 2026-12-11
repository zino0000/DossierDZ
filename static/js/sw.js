/* DossierDZ service worker: offline shell + last visited pages */
const VERSION = 'dz-v1';
const STATIC = 'dz-static-' + VERSION;
const PAGES = 'dz-pages-' + VERSION;
const OFFLINE_URL = '/offline/';

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(STATIC).then((c) =>
      c.addAll([OFFLINE_URL, '/static/css/app.css', '/static/js/app.js', '/static/icons/icon-192.png'])
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => !k.endsWith(VERSION)).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  // personal pages are never cached (shared devices)
  if (url.pathname.startsWith('/dossiers') || url.pathname.startsWith('/accounts') ||
      url.pathname.startsWith('/admin') || url.pathname.startsWith('/dashboard') ||
      url.pathname.startsWith('/api') || url.pathname.endsWith('.pdf') ||
      url.pathname.endsWith('.ics') || url.pathname.startsWith('/assistant/ask')) return;

  if (url.pathname.startsWith('/static/')) {
    event.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(STATIC).then((c) => c.put(req, copy));
        return res;
      }))
    );
    return;
  }

  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(PAGES).then((c) => c.put(req, copy));
        return res;
      }).catch(() => caches.match(req).then((hit) => hit || caches.match(OFFLINE_URL)))
    );
  }
});
