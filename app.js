"use strict";
// Sin dependencias ni API. Todo se guarda solo en el navegador de cada persona.
// Reglas del examen: Directiva 004-2016-MTC/15 (R.D. 3748-2016-MTC/15), numerales 7 y 9.
const N = 40, MINIMO = 35, MINUTOS = 40, ALERTA = 300, SOLO_GENERALES = ["A-I", "B-IIa", "B-IIb"], LETRAS = "ABCDE", CLAVE = "practica-brevete-1";
const app = document.getElementById("app"), dlg = document.getElementById("dialogo");
let indice = [], fuentes = null, cat, banco = [], examen = null, reloj, teclas = null, instalar = null;
let datos = { cat: null, falladas: {}, historial: [], examen: null };
try { datos = { ...datos, ...JSON.parse(localStorage.getItem(CLAVE)) }; } catch {}
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(datos)); } catch {} };

// h("button.btn", {onclick}, "texto") crea elementos; el texto nunca se interpreta como HTML.
function h(sel, at = {}, ...hijos) {
  const [tag, ...cl] = sel.split("."), e = document.createElement(tag);
  if (cl.length) e.className = cl.join(" ");
  for (const [k, v] of Object.entries(at)) k.startsWith("on") ? (e[k] = v) : v === true ? e.setAttribute(k, "") : v !== false && v != null && e.setAttribute(k, v);
  e.append(...hijos.flat().filter((x) => x != null && x !== false));
  return e;
}
const flecha = (d) => { const t = document.createElement("template"); t.innerHTML = `<svg viewBox="0 0 34 34" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="5"/></svg>`; return t.content.firstChild; };
const RECTO = "M17 33V6M5 17 17 5l12 12", GIRO = "M7 33V15h20M18 4l11 11-11 11", VUELTA = "M27 33V15a8 8 0 0 0-16 0v13M1 19l10 10 10-10";
const mezclar = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const porId = (id) => banco.find((q) => q.id === id);
const fallas = () => (datos.falladas[cat.id] || []).filter(porId);
function anotar(id, bien) {
  if (porId(id).fuera) return;
  const s = new Set(datos.falladas[cat.id]); bien ? s.delete(id) : s.add(id);
  datos.falladas[cat.id] = [...s];
}
function pintar(...n) { clearInterval(reloj); teclas = null; if (dlg.open) dlg.close(); app.replaceChildren(...n); scrollTo(0, 0); app.focus({ preventScroll: true }); }
function abrir(...n) { dlg.replaceChildren(...n.filter(Boolean)); if (!dlg.open) dlg.showModal(); }
const cerrar = (t = "Cerrar") => h("button.btn", { onclick: () => dlg.close() }, t);
const mmss = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

async function cargar(id) {
  cat = indice.find((c) => c.id === id) || indice[0];
  const r = await fetch(cat.archivo); if (!r.ok) throw Error(r.status);
  banco = (await r.json()).preguntas; datos.cat = cat.id;
  if (datos.examen && (datos.examen.cat !== cat.id || !datos.examen.ids.every(porId))) datos.examen = null;
  guardar();
}
const oficial = () => cat.oficial
  ? h("p.nota", {}, "Preguntas del balotario publicado por el MTC. Algunas normas cambiaron después: la app avisa en los casos detectados. Compara siempre con el documento oficial.")
  : h("p.aviso", {}, "Estas son preguntas de muestra, escritas para probar la app. No son el balotario oficial del MTC.");

function inicio() {
  const f = fallas().length, ex = datos.examen, hist = datos.historial.filter((x) => x.cat === cat.id).slice(0, 5);
  const ruta = (d, t, s, n, fn, extra = "") => h("button.ruta" + extra, { onclick: fn, disabled: !fn }, flecha(d), h("span", {}, t, h("small", {}, s)), h("b", {}, n));
  const sel = h("select", { id: "categoria", onchange: async () => { try { await cargar(sel.value); inicio(); } catch { fallo(); } } },
    indice.map((c) => h("option", { value: c.id, selected: c.id === cat.id }, `${c.nombre}: ${c.detalle}`)));
  pintar(h("header.panel", {}, h("div", {},
      h("h1", {}, "Practica para tu brevete"),
      h("p", {}, "Simulacro del examen de reglas, gratis y sin registro."),
      ex && ruta(RECTO, "Continuar simulacro", `${Object.keys(ex.resp).length} respondidas; el reloj sigue corriendo`, "", seguir, ".sigue"),
      ruta(RECTO, ex ? "Empezar otro simulacro" : "Simulacro completo", `${N} preguntas, apruebas con ${MINIMO}`, `${MINUTOS} min`, previo),
      ruta(GIRO, "Practicar por tema", "Ves la respuesta al instante", `${banco.length}`, temas),
      ruta(VUELTA, "Repasar falladas", f ? "Salen de la lista cuando aciertas" : "Aquí aparecerán las que falles", `${f}`, f ? () => practicar(mezclar(fallas()), "Repaso") : null))),
    h("div.ancho", {},
      h("section.sec", {}, h("h2", {}, h("label", { for: "categoria" }, "Categoría de licencia")), sel, oficial()),
      hist.length > 0 && h("section.sec", {}, h("h2", {}, "Tus últimos simulacros"),
        h("ul.hist", {}, hist.map((x) => h("li", {}, h("span", {}, new Date(x.fecha).toLocaleDateString("es-PE", { day: "numeric", month: "short" })), barra(x.bien / N, x.bien >= MINIMO), h("b", {}, `${x.bien}/${N}`)))),
        h("p.nota", {}, `La marca vertical es el mínimo para aprobar: ${MINIMO}.`)),
      referencias(),
      h("footer", {},
        instalar ? h("button.btn", { onclick: async () => { instalar.prompt(); await instalar.userChoice; instalar = null; inicio(); } }, "Instalar en este dispositivo")
          : h("p.nota", {}, "Para tenerla como app: en iPhone, Compartir y “Agregar a inicio”. En Android, menú del navegador e “Instalar app”."),
        h("p.nota", {}, "Proyecto independiente y de código abierto, sin relación con el MTC. No sirve como constancia ni reemplaza el examen oficial. Tu avance se guarda solo en este dispositivo."))));
}
// Al final del inicio: de dónde sale cada balotario y su descarga.
function referencias() {
  if (!fuentes) return null;
  const enlace = (u, t, extra = {}) => h("a.bajar", { href: u, ...extra }, t);
  return h("section.sec", {}, h("h2", {}, "Referencias y descargas"),
    h("p.nota", {}, `Las preguntas salen de los balotarios del Ministerio de Transportes y Comunicaciones. Enlaces consultados en ${fuentes.consultado}.`),
    h("ul.refs", {}, fuentes.categorias.map((c) => {
      const i = indice.find((x) => x.id === c.id);
      return h("li", {}, h("div", {}, h("b", {}, c.id), ` ${c.detalle}`, h("small", {}, [i ? `${i.total} preguntas en la app` : "Aún no está en la app", c.norma].filter(Boolean).join(". "))),
        i?.pdf ? enlace(i.pdf, "Descargar PDF", { download: true }) : enlace(c.url, c.url.endsWith(".pdf") ? "Ver PDF" : "Ver en gob.pe", { target: "_blank", rel: "noopener" }));
    })),
    h("h2.sub", {}, "Normas y fuentes oficiales"),
    h("ul.refs", {}, fuentes.normas.map((n) => h("li", {}, h("div", {}, n.titulo, h("small", {}, n.fuente)), enlace(n.url, "Abrir", { target: "_blank", rel: "noopener" })))));
}
const barra = (p, ok) => { const i = h("i" + (ok ? ".ok" : "")); i.style.width = p * 100 + "%"; return h("div.barra", {}, i); };

function sortear() {
  // Numeral 7.3: 20 generales y 20 específicas; en A-I, B-IIa y B-IIb las 40 son generales.
  // Van en dos partes, en el orden del balotario.
  // Las preguntas desactualizadas ("fuera") se practican, pero no entran al simulacro.
  const vale = banco.filter((q) => !q.fuera), g = vale.filter((q) => q.grupo === "general"), e = vale.filter((q) => q.grupo === "especifica");
  if (enPartes() && g.length >= N / 2 && e.length >= N / 2) return [...mezclar(g).slice(0, N / 2), ...mezclar(e).slice(0, N / 2)];
  return mezclar(g.length >= N ? g : vale).slice(0, N);
}
const enPartes = () => !SOLO_GENERALES.includes(cat.id) && banco.some((q) => q.grupo === "especifica");
function previo() {
  abrir(h("h2", {}, "Antes de comenzar"), datos.examen && h("p.aviso", {}, "Se perderá el simulacro que tienes en curso."),
    h("ul.reglas", {}, [`Categoría ${cat.nombre}: ${N} preguntas al azar${enPartes() ? `, ${N / 2} de materias generales y ${N / 2} específicas` : " de materias generales"}.`,
      `Tienes ${MINUTOS} minutos. Te avisaremos cuando falten 5.`, `Apruebas con ${MINIMO} correctas. Las que dejes en blanco no suman.`,
      "No se puede retroceder: cuando pasas a la siguiente, tu respuesta queda fija.",
      "En el examen real no puedes usar celular, apuntes ni hacer consultas."].map((t) => h("li", {}, t))),
    h("button.btn.lleno", { onclick: nuevo }, "Comenzar simulacro"), cerrar("Todavía no"));
}
function nuevo() {
  datos.examen = { cat: cat.id, ids: sortear().map((q) => q.id), resp: {}, pos: 0, fin: Date.now() + MINUTOS * 60000 };
  guardar(); seguir();
}
function seguir() { examen = datos.examen; if (Date.now() >= examen.fin) return terminar(true); preguntaExamen(); }

function opciones(q, elegir, marcada, corregir) {
  return h("div.ops", {}, q.opciones.map((t, i) => {
    const bien = corregir && i === q.correcta, falla = corregir && i === marcada && !bien && !q.fuera;
    return h("button.op" + (bien && !q.fuera ? ".bien" : falla ? ".falla" : !corregir && i === marcada ? ".sel" : ""),
      { onclick: () => elegir(i), disabled: corregir, "aria-pressed": String(i === marcada) },
      h("span", {}, LETRAS[i]), h("span", {}, t, q.opciones_img?.[i] && h("img", { src: q.opciones_img[i], alt: `Imagen de la opción ${LETRAS[i]}`, decoding: "sync" }),
        bien && h("em", {}, q.fuera ? "Respuesta del balotario, ya no vigente" : "Respuesta correcta"), falla && h("em", {}, "Tu respuesta")));
  }));
}
const foto = (q) => q.imagen && h("button.foto", { "aria-label": "Ampliar la imagen", onclick: () => abrir(h("img", { src: q.imagen, alt: "Imagen de la pregunta, ampliada" }), cerrar()) }, h("img", { src: q.imagen, alt: "Imagen de la pregunta", decoding: "sync" }));
const avance = (p) => { const i = h("i"); i.style.width = p * 100 + "%"; return h("div.av", {}, i); };

const hora = (ms) => new Date(ms).toLocaleTimeString("es-PE", { hour: "numeric", minute: "2-digit" });
const materia = (q) => q.grupo && h("p.nota", {}, q.grupo === "especifica" ? "Materias específicas" : "Materias generales");

// Como en el simulador del MTC: las letras marcan y Enter avanza. En el examen no hay forma de retroceder.
function teclado(e) {
  const i = e.key.length === 1 ? LETRAS.indexOf(e.key.toUpperCase()) : -1;
  if (i >= 0) app.querySelectorAll(".op")[i]?.click();
  else if (e.key === "Enter" && !document.activeElement.closest("button")) { e.preventDefault(); app.querySelector(".pie .lleno").click(); }
}
const ayuda = () => h("p.nota.teclas", {}, "Teclado: ", h("kbd", {}, "A"), " ", h("kbd", {}, "B"), " ", h("kbd", {}, "C"), " ", h("kbd", {}, "D"), " para marcar y ", h("kbd", {}, "Enter"), " para avanzar.");

function preguntaExamen() {
  const x = examen, q = porId(x.ids[x.pos]), ultima = x.pos === N - 1, hecha = q.id in x.resp;
  const t = h("span.t", { role: "timer" });
  const tic = () => { const s = Math.max(0, Math.ceil((x.fin - Date.now()) / 1000)); t.textContent = mmss(s); t.classList.toggle("poco", s <= ALERTA); if (!s) return terminar(true);
    if (s <= ALERTA && !x.alerta) { x.alerta = true; guardar(); navigator.vibrate?.(300); const m = Math.ceil(s / 60); app.querySelector(".cab").append(h("p.alerta", { role: "alert" }, m > 1 ? `Quedan ${m} minutos para terminar.` : "Queda menos de 1 minuto.")); } };
  pintar(h("header.cab", {}, h("div.ancho", {},
      h("button", { onclick: inicio }, "Salir"),
      h("b", {}, `${x.pos + 1} de ${N}`), t),
      h("p.horas.ancho", {}, `Inicio ${hora(x.fin - MINUTOS * 60000)} – Término ${hora(x.fin)}`), avance(x.pos / N)),
    h("div.ancho.preg", {}, materia(q), h("h1", {}, q.pregunta), foto(q),
      opciones(q, (i) => { x.resp[q.id] = i; guardar(); const y = scrollY; preguntaExamen(); scrollTo(0, y); }, x.resp[q.id]),
      ayuda()),
    h("nav.pie", { "aria-label": "Preguntas" }, h("div.ancho", {},
      h("button.btn.lleno", { onclick: () => { if (ultima) return acabar(); x.pos++; guardar(); preguntaExamen(); } },
        ultima ? "Terminar examen" : !hecha ? "Siguiente sin responder" : "Siguiente"))));
  teclas = teclado;
  reloj = setInterval(tic, 500); tic();
}
function acabar() {
  const faltan = N - Object.keys(examen.resp).length;
  abrir(h("h2", {}, "¿Terminar el examen?"), h("p", {}, faltan ? `Dejaste ${faltan} sin responder. No suman puntos.` : "Respondiste todas las preguntas."),
    h("button.btn.lleno", { onclick: () => terminar(false) }, "Terminar"), cerrar("Volver a la pregunta"));
}
function terminar(tiempo) {
  const x = datos.examen; if (!x) return; datos.examen = examen = null;
  const qs = x.ids.map(porId), acierto = (q) => x.resp[q.id] === q.correcta, bien = qs.filter(acierto).length;
  qs.forEach((q) => { if (!acierto(q)) anotar(q.id, false); });
  datos.historial = [{ cat: cat.id, fecha: Date.now(), bien }, ...datos.historial].slice(0, 50); guardar();
  resultado(qs, x.resp, bien, tiempo);
}
// Anillo de porcentaje: verde lo acertado, rojo lo fallado.
function aro(bien, total, rotulo) {
  const p = Math.round(bien / total * 100), largo = 2 * Math.PI * 43, t = document.createElement("template");
  t.innerHTML = `<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="43"/><circle cx="50" cy="50" r="43" stroke-dasharray="${bien / total * largo} ${largo}"/></svg>`;
  return h("div.aro", { role: "img", "aria-label": `${rotulo}: ${p} % de aciertos` }, t.content.firstChild, h("b", {}, `${p}%`));
}
// "¡Correcto! Tu respuesta fue la A", con el mismo criterio en la práctica y en el simulacro.
function veredicto(q, m) {
  if (m === q.correcta) return h("p.dice.ok", {}, `¡Correcto! Tu respuesta fue la ${LETRAS[m]}.`);
  return h("p.dice.mal", {}, m === undefined ? `Sin responder. La respuesta correcta es la ${LETRAS[q.correcta]}.` : `Incorrecto. Tu respuesta fue la ${LETRAS[m]}; la correcta es la ${LETRAS[q.correcta]}.`);
}
function resultado(qs, resp, bien, tiempo) {
  const ok = bien >= MINIMO, acierto = (q) => resp[q.id] === q.correcta, malas = qs.filter((q) => !acierto(q)), grupos = [...new Set(qs.map((q) => q.tema))];
  const blanco = qs.filter((q) => !(q.id in resp)).length, sobre = (t, g) => { const a = qs.filter((q) => q.grupo === g); return a.length > 0 && [h("dt", {}, t), h("dd", {}, `${a.filter(acierto).length} de ${a.length}`)]; };
  // Numeral 9.1 y Anexo 1: correctas, incorrectas, sin contestar y aciertos por materia.
  const cuenta = h("dl.cuenta", {}, h("dt.ok", {}, "Correctas"), h("dd", {}, bien), h("dt.mal", {}, "Incorrectas"), h("dd", {}, N - bien - blanco), h("dt", {}, "Sin contestar"), h("dd", {}, blanco),
    [sobre("Materias generales", "general"), sobre("Materias específicas", "especifica")].flat().filter(Boolean));
  const ficha = (q, n) => h("article.rev", {}, h("h3", {}, `Pregunta Nro ${n + 1}`), h("p", {}, q.pregunta),
    q.imagen && h("img", { src: q.imagen, alt: "Imagen de la pregunta", loading: "lazy" }),
    h("ol", {}, q.opciones.map((t, i) => h("li" + (i === q.correcta ? ".bien" : i === resp[q.id] ? ".falla" : ""), {}, h("span", {}, `${LETRAS[i]})`), h("span", {}, t), q.opciones_img?.[i] && h("img", { src: q.opciones_img[i], alt: `Imagen de la opción ${LETRAS[i]}` })))),
    veredicto(q, resp[q.id]), q.explicacion && h("p.nota", {}, q.explicacion), q.aviso && h("p.aviso", {}, q.aviso));
  const lista = h("div"), todas = qs.map((q, n) => [q, n]);
  const ver = (soloMalas) => { lista.replaceChildren(...todas.filter(([q]) => !soloMalas || !acierto(q)).map(([q, n]) => ficha(q, n))); bt.setAttribute("aria-pressed", String(!soloMalas)); bm.setAttribute("aria-pressed", String(soloMalas)); };
  const bt = h("button", { onclick: () => ver(false) }, `Todas (${N})`), bm = h("button", { onclick: () => ver(true) }, `Falladas (${malas.length})`);
  pintar(h("header.res", {}, h("div.ancho", {}, h("h1", {}, "Resultados del simulacro"), h("p", {}, `Categoría ${cat.nombre}`))),
    h("div.ancho", {},
      h("section.total", {}, aro(bien, N, "Total"), h("div", {},
        h("h2." + (ok ? "ok" : "mal"), {}, ok ? "Habrías aprobado" : "No alcanza para aprobar"),
        h("p", {}, (tiempo ? "Se acabó el tiempo. " : "") + `Nota final: ${bien} de ${N}; el mínimo es ${MINIMO}.`), cuenta)),
      h("div.fila", {}, malas.length > 0 && h("button.btn.lleno", { onclick: () => practicar(malas.map((q) => q.id), "Repaso") }, `Repasar las ${malas.length} falladas`), h("button.btn", { onclick: inicio }, "Volver al inicio")),
      h("section.sec", {}, h("h2", {}, "Porcentaje de aciertos por tema"), h("div.temas", {}, grupos.map((g) => { const a = qs.filter((q) => q.tema === g), b = a.filter(acierto).length;
        return h("div", {}, aro(b, a.length, g), h("div", {}, h("b", {}, g), h("small", {}, `${b} de ${a.length} correctas`))); }))),
      h("section.sec", {}, h("h2", {}, "Verificar respuestas"), h("div.filtro", {}, bt, bm), lista),
      h("footer", {}, h("button.btn", { onclick: inicio }, "Volver al inicio"), oficial())));
  ver(false);
}
function temas() {
  const g = [...new Set(banco.map((q) => q.tema))];
  const it = (t, qs) => h("button", { onclick: () => practicar(mezclar(qs.map((q) => q.id)), t) }, t, h("small", {}, `${qs.length} preguntas`));
  abrir(h("h2", {}, "¿Qué quieres practicar?"), h("div.lista", {}, it("Todos los temas", banco), g.map((t) => it(t, banco.filter((q) => q.tema === t)))), cerrar());
}
function practicar(ids, titulo, pos = 0, bien = 0) {
  if (pos >= ids.length) return pintar(h("header.res", {}, h("div.ancho", {}, h("h1", {}, "Terminaste"), h("p.n", {}, bien, h("small", {}, ` de ${ids.length}`)), h("p", {}, titulo))),
    h("div.ancho", {}, h("div.fila", {}, h("button.btn.lleno", { onclick: inicio }, "Volver al inicio"))));
  const q = porId(ids[pos]);
  const ver = (m) => {
    const listo = m !== undefined, y = scrollY;
    const sig = h("button.btn.lleno", { disabled: !listo, onclick: () => practicar(ids, titulo, pos + 1, bien + (m === q.correcta)) }, !listo ? "Elige una respuesta" : pos + 1 < ids.length ? "Siguiente" : "Ver resultado");
    pintar(h("header.cab", {}, h("div.ancho", {}, h("button", { onclick: inicio }, "Salir"), h("span", { style: "margin-inline-start:auto;font-weight:700" }, `${pos + 1} de ${ids.length}`)), avance((pos + listo) / ids.length)),
      h("div.ancho.preg", {}, h("p.nota", {}, titulo), h("h1", {}, q.pregunta), q.fuera && h("p.aviso", {}, q.aviso), foto(q), opciones(q, (i) => { anotar(q.id, i === q.correcta); guardar(); ver(i); }, m, listo),
        listo && h("div.exp" + (q.fuera ? ".gris" : ""), { role: "status" }, q.fuera ? `El balotario marca la ${LETRAS[q.correcta]}, pero la norma vigente es la del aviso.` : veredicto(q, m), q.explicacion && h("p.nota", {}, q.explicacion), q.aviso && !q.fuera && h("p.aviso", {}, q.aviso)), ayuda()),
      h("nav.pie", {}, h("div.ancho", {}, sig)));
    teclas = teclado;
    if (listo) { scrollTo(0, y); app.querySelector(".exp").scrollIntoView({ block: "nearest" }); }
  };
  ver();
}
function fallo() { pintar(h("div.ancho.sec", {}, h("h2", {}, "No se pudieron cargar las preguntas"), h("p", {}, "Revisa tu conexión e inténtalo otra vez."), h("div.fila", {}, h("button.btn.lleno", { onclick: () => location.reload() }, "Reintentar")))); }

addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); instalar = e; if (app.querySelector(".panel")) inicio(); });
addEventListener("keydown", (e) => {
  if (e.repeat && e.key === "Enter") return e.preventDefault(); // dejar Enter apretado no salta preguntas ni termina el examen
  if (teclas && !dlg.open && !e.ctrlKey && !e.metaKey && !e.altKey && !e.repeat) teclas(e);
});
dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
(async () => {
  try { const r = await fetch("datos/indice.json"); if (!r.ok) throw Error(r.status); indice = await r.json(); fuentes = await fetch("datos/fuentes.json").then((x) => x.json()).catch(() => null); 
    // Enlace directo a una categoría: ?categoria=A-IIb
    const pedida = (new URLSearchParams(location.search).get("categoria") || "").toLowerCase(), directa = indice.find((c) => c.id.toLowerCase() === pedida);
    if (pedida) history.replaceState(null, "", location.pathname);
    await cargar(directa?.id || datos.cat); inicio(); }
  catch { fallo(); }
})();
