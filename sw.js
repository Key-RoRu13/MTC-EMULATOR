// GitHub Actions cambia la versión en cada publicación; así se renueva la copia sin conexión.
const VERSION = "brevete-__VERSION__";
const BASE = ["./", "index.html", "estilos.css", "app.js", "manifest.webmanifest", "fuentes/overpass.woff2", "iconos/icono-192.png", "datos/indice.json", "datos/fuentes.json"];
self.addEventListener("install", (e) => e.waitUntil((async () => {
  const c = await caches.open(VERSION);
  const nuevo = (u) => new Request(u, { cache: "reload" });
  await c.addAll(BASE.map(nuevo));
  const indice = await (await c.match("datos/indice.json")).json();
  await c.addAll(indice.map((i) => nuevo(i.archivo)));
  const fotos = new Set();
  for (const i of indice) {
    const { preguntas } = await (await c.match(i.archivo)).json();
    for (const q of preguntas) [q.imagen, ...(q.opciones_img || [])].forEach((f) => f && fotos.add(f));
  }
  await Promise.all([...fotos].map((f) => c.add(nuevo(f)).catch(() => {})));
  await self.skipWaiting();
})()));
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("brevete-") && k !== VERSION) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(VERSION);
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    try { return await fetch(e.request); }
    catch (err) { if (e.request.mode === "navigate") return c.match("index.html"); throw err; }
  })());
});
