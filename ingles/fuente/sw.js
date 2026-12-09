/* Service worker: guarda la app en el celular para que funcione sin internet. */
const VERSION = '__VERSION__';
const CACHE_APP = 'saber11ing-app-' + VERSION;
const APP = ['./', 'index.html', 'estilos.css', 'app.js', 'config.js', 'manifest.webmanifest',
  'icons/icono-192.png', 'icons/icono-512.png', 'banco/banco.json', 'banco/ruta.json', 'banco/produccion.json', 'ruta.js', 'habla.js'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE_APP).then(c => c.addAll(APP.map(u => new Request(u, { cache: 'reload' })))));
});
self.addEventListener('message', e => { if (e.data === 'activar') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('saber11ing-app-') && k !== CACHE_APP).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  // lo guardado de esta versión; si no está, internet
  e.respondWith(caches.open(CACHE_APP).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    try { return await fetch(e.request); }
    catch { return (await c.match('index.html')) || Response.error(); }
  }));
});
