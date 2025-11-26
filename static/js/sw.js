// Minimal service worker: cache basic assets and enable offline fallback
const CACHE_NAME = 'hungryho-cache-v1';
const URLS_TO_CACHE = [
  '/',
  '/static/manifest.json',
  '/static/images/logo.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(URLS_TO_CACHE))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (event) => {
  // Try cache first, then network
  event.respondWith(
    caches.match(event.request)
      .then((response) => response || fetch(event.request))
      .catch(() => caches.match('/'))
  );
});
