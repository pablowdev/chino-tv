/* Service Worker de Zimu Subtitler — permite abrir la app y ver tus videos guardados sin conexion. */
const CACHE_NAME = "chinotv-shell-v2140";
const APP_SHELL = [
  "/app/",
  "/app/styles.css?v=19",
  "/app/offline.js?v=19",
  "/app/app.js?v=19",
  "/app/mandarin-dict.json",
  "/youtube/icono-192.png",
  "/youtube/icono-512.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // No cachear endpoints dinamicos de API ni streaming MP4 (los MP4 offline van a IndexedDB)
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/youtube/video/")) {
    return;
  }

  // Navegacion principal (/app/, /, /youtube/): red primero con respaldo instantaneo sin conexion
  if (req.mode === "navigate" || url.pathname === "/app/" || url.pathname === "/" || url.pathname === "/youtube/") {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put("/app/", copy)).catch(() => {});
          }
          return res;
        })
        .catch(() => caches.match("/app/").then((r) => r || caches.match(req)))
    );
    return;
  }

  // Assets estaticos (/app/*, iconos, diccionario): red con actualizacion de cache y respaldo offline
  event.respondWith(
    caches.match(req).then((cached) => {
      const net = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy)).catch(() => {});
          }
          return res;
        })
        .catch(() => cached);
      return cached || net;
    })
  );
});
