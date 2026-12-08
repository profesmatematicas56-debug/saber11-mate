/* Service worker: guarda la app en el celular para que funcione sin internet. */
const VERSION = '__VERSION__';
const CACHE_APP = 'saber11-app-' + VERSION;
const CACHE_IMG = 'saber11-img-v1'; // las imágenes se nombran por su huella: no cambian, se conservan entre versiones
const APP = ['./', 'index.html', 'estilos.css', 'app.js', 'config.js', 'manifest.webmanifest',
  'icons/icono-192.png', 'icons/icono-512.png', 'banco/banco.json', 'oficial/oficial.json',
  'fuentes/Outfit-Regular.woff2', 'fuentes/Outfit-Bold.woff2', 'fuentes/BricolageGrotesque-Bold.woff2'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE_APP).then(c => c.addAll(APP.map(u => new Request(u, { cache: 'reload' })))));
});
self.addEventListener('message', e => { if (e.data === 'activar') self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('saber11-app-') && k !== CACHE_APP).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (/\/img\//.test(url.pathname)) {           // imágenes: primero lo guardado
    e.respondWith(caches.open(CACHE_IMG).then(async c => {
      const hit = await c.match(e.request);
      if (hit) return hit;
      const r = await fetch(e.request); if (r.ok) c.put(e.request, r.clone()); return r;
    }));
    return;
  }
  // app y bancos: lo guardado de esta versión; si no está, internet
  e.respondWith(caches.open(CACHE_APP).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    try { return await fetch(e.request); }
    catch { return (await c.match('index.html')) || Response.error(); }
  }));
});
