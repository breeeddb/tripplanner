/* Tripplanner – Service Worker
   Macht die Seite installierbar und offline nutzbar. Daten (Firebase) laufen NIE über diesen Zwischenspeicher:
   Firestore hat einen eigenen Offline-Speicher im Browser. Hier landen nur die Seite selbst, Bibliotheken,
   Symbole, Flaggen und Kartenbilder.
   Bei Änderungen an dieser Datei VERSION erhöhen – dann bekommen alle den Hinweis „Neue Version“. */
const VERSION = 'v2';
const SHELL = 'tp-shell-' + VERSION, LIBS = 'tp-libs-v1', TILES = 'tp-tiles-v1';
const SHELL_FILES = ['./', './index.html', './host.html', './firebase-config.js', './manifest-crew.webmanifest', './manifest-host.webmanifest',
  './icons/crew-192.png?v=2', './icons/host-192.png?v=2', './icons/crew-512.png?v=2', './icons/host-512.png?v=2'];
const TILE_MAX = 4000;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => Promise.all(SHELL_FILES.map(u => c.add(new Request(u, { cache: 'reload' })).catch(() => {})))));
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('tp-shell-') && k !== SHELL) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('message', e => { if (e.data === 'skipWaiting') self.skipWaiting(); });

const isLib = u => /^(unpkg\.com|www\.gstatic\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/.test(u.host) && !/firestore|identitytoolkit|securetoken/.test(u.href);
const isTile = u => /(arcgisonline\.com|server\.arcgis|basemaps\.cartocdn\.com|tile\.opentopomap\.org|tiles\.openrailwaymap\.org|tile\.openstreetmap\.org)$/.test(u.host);

async function trimTiles() {
  const c = await caches.open(TILES), keys = await c.keys();
  for (let i = 0; i < keys.length - TILE_MAX; i++) await c.delete(keys[i]);
}

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  // Eigene Seite: erst Netz (immer aktuell), ohne Netz die gespeicherte Fassung
  if (u.origin === location.origin) {
    if (u.pathname.endsWith('/sw.js')) return;
    const isPage = r.mode === 'navigate' || /\.(html|js|webmanifest)$/.test(u.pathname) || u.pathname.endsWith('/');
    if (isPage) {
      e.respondWith((async () => {
        try {
          const res = await fetch(r);
          if (res.ok) { const c = await caches.open(SHELL); c.put(r, res.clone()); if (r.mode === 'navigate') c.put(u.pathname, res.clone()); }
          return res;
        } catch (err) {
          const c = await caches.open(SHELL);
          return (await c.match(r, { ignoreSearch: true })) || (await c.match(u.pathname)) ||
            (await c.match(u.pathname.endsWith('host.html') ? './host.html' : './index.html')) || Response.error();
        }
      })());
      return;
    }
    // Symbole, Flaggen usw.: gespeicherte Fassung, sonst Netz
    e.respondWith(caches.open(LIBS).then(async c => (await c.match(r)) || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; })));
    return;
  }
  // Bibliotheken mit fester Version und Schriften: einmal laden, dann aus dem Speicher
  if (isLib(u)) {
    e.respondWith(caches.open(LIBS).then(async c => (await c.match(r)) || fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; })));
    return;
  }
  // Kartenbilder: sofort aus dem Speicher, im Hintergrund auffrischen
  if (isTile(u)) {
    e.respondWith(caches.open(TILES).then(async c => {
      const hit = await c.match(r);
      const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') { c.put(r, res.clone()); if (Math.random() < .02) trimTiles(); } return res; }).catch(() => hit);
      return hit || net;
    }));
  }
  // alles andere (Datenbank, Routen, Suche, Orte): normal übers Netz
});
