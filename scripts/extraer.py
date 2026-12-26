"""Convierte los PDF de balotarios/ en datos/*.json y recorta las imágenes.

  pip install pdfplumber
  python scripts/extraer.py

Entiende dos formatos del MTC:
  - tabla (clase A): Nº | materia | ... | descripción | alternativas 1-4 | respuesta
  - texto (clase B): "1.- pregunta", "a) opción", "Respuesta: b"
La separata de El Peruano trae toda la clase B en un PDF: súbela como clase-B.pdf.
Si el JSON de una categoría dice "revisado": true, el PDF no lo reemplaza: se compara
con él y las diferencias salen en el informe.
Escribe revision.md con todo lo que conviene mirar a mano.
"""
import functools, json, math, re, shutil, sys, tempfile, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image, ImageChops, ImageFilter, ImageMath, ImageStat

R = Path(__file__).resolve().parent.parent
DATOS = R / "datos"
CATS = ["A-I", "A-IIa", "A-IIb", "A-IIIa", "A-IIIb", "A-IIIc", "B-IIa", "B-IIb", "B-IIc"]
DESC = {"A-I": "Autos y camionetas particulares", "A-IIa": "Profesional", "A-IIb": "Profesional", "A-IIIa": "Profesional",
        "A-IIIb": "Profesional", "A-IIIc": "Profesional", "B-IIa": "Vehículos menores", "B-IIb": "Motocicletas", "B-IIc": "Mototaxis"}
plano = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
clave = lambda s: re.sub(r"[^a-z]", "", plano(s))

def categoria(nombre):
    m = re.search(r"(?<![a-z])([ab])[\s_-]*(iii|ii|i)[\s_-]*([abc])?(?![a-z])", re.sub(r"clase|categoria", " ", plano(nombre)))
    k = clave("".join(x or "" for x in m.groups())) if m else ""
    return next((c for c in CATS if clave(c) == k), None)

def limpiar(s):
    s = re.sub(r"([^\W\d_])-\n([a-záéíóúñ])", r"\1\2", s or "")  # palabra partida al final de la línea
    s = re.sub(r"(\w)-\n(\w)", r"\1-\2", s)  # guion propio: P-59, Clase A-Categoría II
    s = re.sub(r"\s*_{3,}\s*", " ______ ", s)  # espacios para completar, siempre del mismo largo
    s = re.sub(r"(______) (?=[,.;:)])", r"\1", s)
    s = re.sub(r",(?=[^\W\d_])", ", ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"¿([^¿?]{1,120})¿", r"“\1”", s)

quitar_letra = lambda s: re.sub(r"^\s*[a-e]\s*[\).]\s*", "", s, flags=re.I)

def tema(pregunta, opciones=()):
    """Tema para practicar. Se decide por la pregunta y, si no basta, por las opciones."""
    pats = [
        ("Señales de tránsito", r"\b(señal(es)? )?\(?[rpi]-\s?\d|señal(es)? (vertical|preventiva|reguladora)|señal de .?(pare|ceda)|semáforo.*zona"),
        ("Velocidad", r"velocidad|km/h"),
        ("Semáforos y marcas viales", r"semáforo|línea|marca(s|ción)? |luz (intermitente|roja|verde|ámbar)|señalética|frente o de espaldas|canalizadoras"),
        ("Documentos, seguro e infracciones", r"licencia|soat|documento|seguros|alcohol|multa|infracci|sanci|inspecci|puntos|placa|tarjeta de|reincidencia|intoxicación"),
        ("Señales de tránsito", r"señales|gráfico muestra"),
        ("Emergencias y mecánica", r"accidente|herid|auxilio|deja de funcionar|neumátic|llanta|freno|aceite|batería|combustible|colisión|triángulo"),
    ]
    for t in (pregunta.lower(), " ".join(opciones).lower()):
        for nombre, pat in pats:
            if re.search(pat, t): return nombre
    return "Circulación y preferencia de paso"

def tema_pdf(texto):
    """Tema según la columna TEMA del PDF. Las reglas de tránsito son muchas y las reparte tema()."""
    k = clave(texto)
    for parte, nombre in (("mercancias", "Mercancías peligrosas"), ("mecanica", "Mecánica"), ("eficiente", "Conducción eficiente"),
                          ("funcionamient", "Licencias de conducir"), ("seguros", "Documentos, seguro e infracciones"), ("actividaddetransporte", "Servicio de transporte"),
                          ("inspecciontecnica", "Vehículos e inspección técnica"), ("nacionaldevehiculos", "Vehículos e inspección técnica")):
        if parte in k: return nombre

def dentro(im, b):
    x, y = (im["x0"] + im["x1"]) / 2, (im["top"] + im["bottom"]) / 2
    return b[0] <= x <= b[2] and b[1] <= y <= b[3]

def imagenes(pdf, tiras=False):
    """Imágenes útiles: sin fondos escaneados, adornos diminutos ni logos repetidos.
    Con tiras=True deja pasar las diminutas: algunos PDF cortan cada imagen en tiras."""
    pos = lambda i: (round(i["x0"]), round(i["top"]), round(i["width"]))
    rep = Counter(pos(i) for p in pdf.pages for i in p.images)
    tope = max(3, len(pdf.pages) // 2)
    return {p.page_number: [i for i in p.images if (tiras or i["width"] > 12 and i["height"] > 12)
            and i["width"] * i["height"] < p.width * p.height * .5 and rep[pos(i)] < tope] for p in pdf.pages}

def nitida(im, k=4):
    """Amplía una imagen pequeña y define sus bordes: cada punto se acerca al tono claro u oscuro de su entorno."""
    k = max(1, min(k, 1000 // max(im.size)))
    im = im.convert("RGB").resize((im.width * k, im.height * k), Image.LANCZOS)
    if k > 1:
        borde = lambda c, f: c.filter(f(2 * k - 1)).filter(ImageFilter.GaussianBlur(k / 2))
        def canal(c):
            lo, hi = borde(c, ImageFilter.MinFilter), borde(c, ImageFilter.MaxFilter)
            return ImageMath.lambda_eval(lambda a: a["convert"](a["min"](a["max"](a["float"](a["c"]) * 2 - (a["float"](a["lo"]) + a["hi"]) / 2, a["lo"]), a["hi"]), "L"), c=c, lo=lo, hi=hi)
        im = Image.merge("RGB", [canal(c) for c in im.filter(ImageFilter.GaussianBlur(k * .35)).split()])
    # El fondo casi blanco del JPEG queda blanco.
    im = im.point([255 if v >= 238 else v if v < 200 else round(200 + (v - 200) * 55 / 38) for v in range(256)] * 3)
    # Sin márgenes blancos, la señal ocupa todo el espacio en la pantalla.
    tinta = ImageChops.darker(ImageChops.darker(*im.split()[:2]), im.split()[2]).point([255] * 225 + [0] * 31)
    b, m = tinta.filter(ImageFilter.MedianFilter(5)).getbbox(), 3 * k
    return im.crop((max(0, b[0] - m), max(0, b[1] - m), min(im.width, b[2] + m), min(im.height, b[3] + m))) if b else im

abierto = functools.lru_cache(1)(lambda pdf: pdfium.PdfDocument(pdf.stream))

def original(pag, ims, caja):
    """Une las imágenes con sus píxeles originales. None si encima hay texto o dibujos que se perderían."""
    x0, y0, x1, y1 = caja; d = max(i["srcsize"][0] / i["width"] for i in ims)
    hoja = Image.new("RGB", (round((x1 - x0) * d), round((y1 - y0) * d)), "white")
    for o in abierto(pag.pdf)[pag.page_number - 1].get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_IMAGE]):
        l, b, r, t = o.get_bounds()
        l, t, r, b = (b, l, t, r) if pag.rotation == 90 else (l, pag.height - t, r, pag.height - b)
        if not any(abs(i["x0"] - l) < 1 and abs(i["top"] - t) < 1 and abs(i["x1"] - r) < 1 and abs(i["bottom"] - b) < 1 for i in ims): continue
        izq, sup = round((l - x0) * d), round((t - y0) * d); im = o.get_bitmap(render=False).to_pil().convert("RGB")
        tam = round((r - x0) * d) - izq, round((b - y0) * d) - sup
        if len(ims) == 1:  # el PDF estira algunas: vale la forma más cercana al cuadrado, como son las señales
            forma, (w, h) = (r - l) / (b - t), im.size
            if abs(math.log(forma)) < abs(math.log(w / h)) - .05: im = im.resize((w, round(w / forma)) if forma < w / h else (round(h * forma), h), Image.LANCZOS)
            hoja = im; break
        hoja.paste(im if im.size == tam else im.resize(tam, Image.LANCZOS), (izq, sup))
    ref = pag.crop(caja).to_image(resolution=300).original.convert("L"); borroso, gris = ImageFilter.GaussianBlur(4), hoja.convert("L").resize(ref.size, Image.BICUBIC)
    letra = [c for c in pag.chars if c["text"].strip() and c["x1"] > x0 and c["x0"] < x1 and c["bottom"] > y0 and c["top"] < y1]
    if re.fullmatch(r"[a-e]?\)?", "".join(c["text"] for c in letra)):  # la "a)" de la opción sobra
        for c in letra:
            zona = [round(v * 300 / 72) for v in (c["x0"] - x0 - 1, c["top"] - y0 - 1, c["x1"] - x0 + 1, c["bottom"] - y0 + 1)]
            for m in (ref, gris): m.paste(255, zona)
    dif = ImageStat.Stat(ImageChops.difference(ref.filter(borroso), gris.filter(borroso)))
    return hoja if dif.mean[0] < 9 and dif.extrema[0][1] < 70 else None

pendientes = {}

def recortar(pag, ims, destino):
    """Anota la imagen; se guarda al final y solo si alguna pregunta la usa."""
    ruta = destino.relative_to(R).as_posix(); pendientes[ruta] = pag, ims, destino
    return ruta

def guardar_imagen(pag, ims, destino):
    x0, y0, x1, y1 = pag.bbox
    caja = (max(x0, min(i["x0"] for i in ims)), max(y0, min(i["top"] for i in ims)),
            min(x1, max(i["x1"] for i in ims)), min(y1, max(i["bottom"] for i in ims)))
    destino.parent.mkdir(parents=True, exist_ok=True)
    im = original(pag, ims, caja)
    im = nitida(im) if im else pag.crop(caja).to_image(resolution=300).original.convert("RGB")
    im.save(destino, quality=82, method=6)

def columnas(tabla, textos):
    """Dónde empieza cada columna, según dónde están a), b), c), d) y la respuesta.
    No depende de la cabecera: falta en algunas páginas y las columnas cambian de ancho."""
    votos = defaultdict(Counter)
    for fila, cel in zip(tabla.rows, textos):
        llenas = [(c, limpiar(t)) for c, t in zip(fila.cells, cel) if c and limpiar(t)]
        for i, (c, t) in enumerate(llenas):
            alt, cab = re.match(r"([a-d])\s*\)", t, re.I), re.match(r"alternativa\s*([1-4])", plano(t))
            letra = alt[1].lower() if alt else "abcd"[int(cab[1]) - 1] if cab else None
            if letra:
                votos[letra][round(c[0])] += 1; votos["fin_" + letra][round(c[2])] += 1
                if letra == "a" and i > 1: votos["desc"][round(llenas[i - 1][0][0])] += 1; votos["tema"][round(llenas[i - 2][0][0])] += 1
            elif re.fullmatch(r"[a-d]", t, re.I) or clave(t).startswith("respuesta"):
                votos["resp"][round(c[0])] += 1; votos["ley"][round(c[2])] += 1
            elif clave(t).startswith("materias"): votos["mat"][round(c[0])] += 1
    x = {k: v.most_common(1)[0][0] for k, v in votos.items()}
    if "d" not in x and "fin_c" in x: x["d"] = x["fin_c"]
    orden = ["mat", "tema", "desc", "a", "b", "c", "d", "resp", "ley"]
    if any(k not in x for k in orden) or any(x[p] >= x[q] for p, q in zip(orden, orden[1:])): return None
    ini = [tabla.bbox[0] - 1] + [x[k] for k in orden]
    return dict(zip(["num"] + orden, zip(ini, ini[1:] + [tabla.bbox[2] + 1])))

def leer_tabla(pdf, carpeta):
    """Lee cada celda por su posición: hay celdas que find_tables devuelve vacías y sí tienen texto."""
    ims, filas, col, base = imagenes(pdf, tiras=True), [], None, 0
    for pag in pdf.pages:
        tablas = pag.find_tables(); letras = pag.chars
        for tabla in tablas:
            x0, y0, x1, y1 = tabla.bbox
            if any(o is not tabla and o.bbox[0] <= x0 and o.bbox[1] <= y0 and o.bbox[2] >= x1 and o.bbox[3] >= y1 for o in tablas): continue
            col = columnas(tabla, tabla.extract()) or col
            if not col: continue
            # A veces la primera o la última fila queda dibujada fuera de la tabla.
            techo = max([o.bbox[3] for o in tablas if o.bbox[3] <= y0], default=0)
            suelo = min([o.bbox[1] for o in tablas if o.bbox[1] >= y1], default=pag.height)
            altos = [m for c in letras if x0 <= c["x0"] <= x1 and c["text"].strip() and techo < (m := (c["top"] + c["bottom"]) / 2) < suelo]
            sueltas = [(min(altos) - 1, y0), (y1, max(altos) + 1)] if altos else []
            fondo = 0
            for arriba, abajo in sorted({(f.bbox[1], f.bbox[3]) for f in tabla.rows} | {b for b in sueltas if b[1] - b[0] > 4}, key=lambda b: (b[0], -b[1])):
                if abajo <= fondo + 1: continue  # subdivisión de la fila anterior
                fondo = abajo
                caja = lambda k: (col[k][0], arriba, col[k][1], abajo)
                renglon = [c for c in letras if arriba <= (c["top"] + c["bottom"]) / 2 < abajo]
                if re.match(r"(primera|segunda)parte", clave("".join(c["text"] for c in renglon))): continue
                def texto(k):
                    sel = [c for c in renglon if col[k][0] <= (c["x0"] + c["x1"]) / 2 < col[k][1]]
                    return pdfplumber.utils.extract_text(sel, x_tolerance=1) if sel else ""  # 1: el texto justificado pega palabras
                cel = {k: texto(k) for k in col}
                if clave(cel["resp"]).startswith("respuesta"): continue
                num = re.fullmatch(r"\s*(\d{1,3})\s*", cel["num"])
                if (arriba, abajo) in sueltas and not (num and re.match(r"\s*a\s*\)", cel["a"], re.I)): continue
                if num:
                    n = int(num[1])
                    if filas and n + base < filas[-1]["id"] and n <= 3: base = filas[-1]["id"]
                    filas.append(dict(id=n + base, cel=cel, img=None, oimg={}, parte=2 if base else 1))
                elif filas and re.match(r"\s*a\s*\)", cel["a"], re.I):  # el PDF no trae el número
                    filas.append(dict(id=filas[-1]["id"] + 1, cel=cel, img=None, oimg={}, parte=2 if base else 1))
                elif filas: filas[-1]["cel"] = {k: (v + "\n" + cel[k]).strip() for k, v in filas[-1]["cel"].items()}
                else: continue
                q = filas[-1]
                def imagen(k, nombre):
                    mias = [i for i in ims[pag.page_number] if dentro(i, caja(k))]
                    if mias and max(i["x1"] for i in mias) - min(i["x0"] for i in mias) > 12 and max(i["bottom"] for i in mias) - min(i["top"] for i in mias) > 12:
                        return recortar(pag, mias, carpeta / f"{nombre}.webp")
                for n, k in enumerate("abcd"):
                    r = imagen(k, f"{q['id']}-{k}")
                    if r: q["oimg"][n] = r
                q["img"] = imagen("desc", q["id"]) or q["img"]
    out = []
    for f in filas:
        c = f["cel"]; ops, oimg = [], []
        for n, k in enumerate("abcd"):
            ops.append(quitar_letra(limpiar(c[k]))); oimg.append(f["oimg"].get(n))
        while ops and not ops[-1] and not oimg[-1]: ops.pop(); oimg.pop()  # hay preguntas de 3 opciones
        q = dict(id=f["id"], pregunta=limpiar(c["desc"]), opciones=ops, resp=limpiar(c["resp"]).lower()[:1], imagen=f["img"])
        if any(oimg): q["opciones_img"] = oimg
        # Las específicas van en una segunda tabla que vuelve a empezar en 1.
        q["grupo"] = "especifica" if f["parte"] == 2 or "especific" in clave(c["mat"]) else "general"
        suyo = tema_pdf(c["tema"])
        if suyo: q["tema"] = suyo
        ley = limpiar(c["ley"])
        if len(ley) > 5: q["explicacion"] = f"Fundamento: {ley}"
        out.append(q)
    return out

def leer_texto(pdf, carpeta, parte=0):
    partes = []
    ims, out, q, campo, tramos = imagenes(pdf), [], None, None, []
    for pag in pdf.pages:
        for ln in pag.extract_text_lines():
            t = ln["text"].strip()
            if re.search(r"NORMAS LEGALES|El Peruano|^ANEXO\b", t): continue
            m = re.match(r"(\d{1,3})\s*\.\s*[-–]\s*(.*)", t)
            ultimo = out[-1]["id"] if out else 0
            nuevo = m and int(m[1]) == 1 and ultimo >= 40  # empieza otro anexo
            if m and (ultimo < int(m[1]) <= ultimo + 5 or nuevo):
                if nuevo: partes.append(out); out = []
                q = dict(id=int(m[1]), pregunta=m[2], opciones=[], resp="", imagen=None); out.append(q); campo = "p"
                tramos.append((q, pag.page_number, ln["top"])); continue
            if not q: continue
            r = re.match(r"respuesta\s*:?\s*([a-e])\b", t, re.I)
            o = re.match(r"([a-e])\s*\)\s*(.*)", t)
            if r: q["resp"] = r[1].lower(); campo = None
            elif o and campo and "abcde".index(o[1]) == len(q["opciones"]): q["opciones"].append(o[2]); campo = "o"
            elif campo == "p": q["pregunta"] += "\n" + t
            elif campo == "o" and not re.fullmatch(r"\d{1,3}", t): q["opciones"][-1] += "\n" + t
    partes.append(out); out = partes[parte] if parte < len(partes) else []
    for n, (q, p, y) in enumerate(tramos):
        if not any(q is o for o in out): continue
        fin = tramos[n + 1][1:] if n + 1 < len(tramos) else (10**6, 0)
        for pag in pdf.pages[p - 1:min(fin[0], len(pdf.pages))]:
            k = pag.page_number
            mias = [i for i in ims[k] if (k, i["bottom"]) > (p, y) and (k, (i["top"] + i["bottom"]) / 2) < fin]
            if mias: q["imagen"] = recortar(pag, mias, carpeta / f"{q['id']}.webp"); break
    for q in out: q["pregunta"] = limpiar(q["pregunta"]); q["opciones"] = [limpiar(o) for o in q["opciones"]]
    return out

def desactualizada(q):
    """Límites urbanos anteriores al D.S. 025-2021-MTC: se practican con aviso, fuera del simulacro."""
    t, ok = q["pregunta"].lower(), q["opciones"][q["correcta"]].replace(" ", "").lower()
    if "límite máximo" not in t: return
    for via, viejo, hoy in (("calles y jirones", "40km/h", 30), ("avenidas", "60km/h", 50)):
        if via in t and ok.startswith(viejo):
            q.update(fuera=True, aviso=f"Pregunta desactualizada. El balotario marca {viejo[:2]} km/h, pero desde julio de 2022 el límite en {via} es {hoy} km/h (D.S. 025-2021-MTC).")

pal = lambda x: re.sub(r"[^a-z0-9]", "", plano(x))

def misma(p, q):
    """Si dos preguntas dicen lo mismo, sin contar guiones, tildes ni signos."""
    return p["correcta"] == q["correcta"] and pal(p["pregunta"]) == pal(q["pregunta"]) and [pal(o) for o in p["opciones"]] == [pal(o) for o in q["opciones"]]

def comparar(previas, nuevas):
    """Diferencias entre las preguntas ya revisadas y lo que dice el PDF."""
    nuevas, out = {q["id"]: q for q in nuevas}, []
    for q in previas:
        o = nuevas.pop(q["id"], None)
        if not o: out.append((q["id"], "No se pudo leer en el PDF")); continue
        if q["correcta"] != o["correcta"]: out.append((q["id"], f"**RESPUESTA DISTINTA**: app {'abcde'[q['correcta']]}, PDF {'abcde'[o['correcta']]}"))
        if pal(q["pregunta"]) != pal(o["pregunta"]): out.append((q["id"], f"Pregunta distinta en el PDF: {o['pregunta']}"))
        for n, (x, y) in enumerate(zip(q["opciones"], o["opciones"])):
            if pal(x) != pal(y): out.append((q["id"], f"Opción {'abcde'[n]} distinta en el PDF: {y}"))
    return out + [(n, "Está en el PDF y no en la app") for n in nuevas]

def procesar(ruta, cat, corr, carpeta=None, parte=0):
    pendientes.clear()
    with pdfplumber.open(ruta) as pdf:
        destino = carpeta or DATOS / "img" / cat
        crudas = leer_tabla(pdf, destino) or leer_texto(pdf, destino, parte)
        buenas, avisos = elegir(crudas, cat, corr)
        if not carpeta:  # con carpeta solo se compara el texto
            shutil.rmtree(destino, ignore_errors=True)
            for img in {i for q in buenas for i in [q.get("imagen"), *q.get("opciones_img", [])]} & set(pendientes): guardar_imagen(*pendientes[img])
    return buenas, avisos

def elegir(crudas, cat, corr):
    buenas, avisos, vistos, iguales = [], [], set(), 0
    ai = DATOS / "A-I.json"  # las generales de la clase A son las mismas de A-I, ya revisadas
    revisadas = {p["id"]: p for p in json.loads(ai.read_text(encoding="utf-8"))["preguntas"]} if cat.startswith("A-") and cat != "A-I" and ai.exists() else {}
    for q in crudas:
        cambio = corr.get(str(q["id"]))
        if cambio:
            if cambio.get("omitir"): avisos.append((q["id"], "Omitida en correcciones.json")); continue
            q.update(cambio)
        resp = q.pop("resp", ""); n = len(q["opciones"])
        if "correcta" not in q: q["correcta"] = "abcde".index(resp) if resp and resp in "abcde" else -1
        fallo = ("número repetido" if q["id"] in vistos else "sin texto" if not q["pregunta"] else
                 "menos de 2 opciones" if n < 2 else "opción vacía" if any(not o and not (q.get("opciones_img") or [None] * n)[i] for i, o in enumerate(q["opciones"])) else "sin respuesta válida" if not 0 <= q["correcta"] < n else None)
        if fallo: avisos.append((q["id"], f"**EXCLUIDA**: {fallo}")); continue
        vistos.add(q["id"])
        r = revisadas.get(q["id"])
        if r and not cambio and misma(r, q):
            buenas.append(dict(r)); iguales += 1; continue
        todo = q["pregunta"] + " " + " ".join(q["opciones"])
        if not cambio: desactualizada(q)
        q.setdefault("tema", tema(q["pregunta"], q["opciones"]))
        if not q.get("imagen"): q.pop("imagen", None)
        if not cambio:
            if re.search(r"\bfigura\b|gr[aá]fico|imagen|siguiente señal", q["pregunta"], re.I) and "imagen" not in q and "opciones_img" not in q:
                avisos.append((q["id"], "Menciona una imagen y no se encontró"))
            if any(re.search(r"\b(a|de|que|el|la|los|en|y|con|por)$", o) for o in q["opciones"]):
                avisos.append((q["id"], "Una opción parece cortada"))
            if re.search(r"\d+\s*(km/h|kil[oó]metros)", todo, re.I):
                avisos.append((q["id"], "Menciona velocidades: comprobar que siga vigente"))
        buenas.append(q)
    if iguales: avisos.append(("1-200", f"{iguales} iguales a las de A-I: se usa la versión ya revisada"))
    if crudas:
        falta = sorted(set(range(1, max(q["id"] for q in crudas) + 1)) - {q["id"] for q in crudas})
        if falta: avisos.append(("-", f"Números no encontrados: {falta}"))
    return buenas, avisos

def main():
    f = DATOS / "correcciones.json"
    corr = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    indice, informe, error = [], ["# Revisión de los balotarios", ""], False
    pdfs, propios = {}, set()
    for ruta in sorted((R / "balotarios").iterdir()):
        if ruta.suffix.lower() != ".pdf": continue
        if re.fullmatch(r"claseb", clave(ruta.stem)):  # separata de El Peruano: anexo I y anexo II
            for c, n in (("B-IIa", 0), ("B-IIb", 0), ("B-IIc", 1)): pdfs.setdefault(c, (ruta, n))
            continue
        cat = categoria(ruta.stem)
        if not cat or cat in propios:
            informe += [f"- `{ruta.name}`: " + ("categoría repetida." if cat else "no reconozco la categoría. Renómbralo, por ejemplo `A-I.pdf`."), ""]; error = True
        else: pdfs[cat] = (ruta, 0); propios.add(cat)
    for cat in CATS:
        previo, c = DATOS / f"{cat}.json", corr.get(cat, {})
        d = json.loads(previo.read_text(encoding="utf-8")) if previo.exists() else None
        ficha = dict(id=cat, nombre=cat, detalle=DESC[cat], archivo=f"datos/{cat}.json", oficial=True)
        if cat in pdfs: ficha["pdf"] = f"balotarios/{pdfs[cat][0].name}"
        if d and (cat not in pdfs or d.get("revisado")):
            informe += [f"## {cat}", "", f"{len(d['preguntas'])} preguntas del repositorio.", ""]
            if cat in pdfs:
                with tempfile.TemporaryDirectory(dir=R) as tmp: leidas, av = procesar(pdfs[cat][0], cat, {}, Path(tmp) / "img", pdfs[cat][1])
                dif = comparar(d["preguntas"], leidas)
                informe += [f"Comparadas con `{pdfs[cat][0].name}`: " + (f"{len(dif)} diferencias." if dif else "todo coincide."), ""] + [f"- Pregunta {n}: {t}" for n, t in dif] + [""]
            d["preguntas"] = [{**q, **c.get(str(q["id"]), {})} for q in d["preguntas"] if not c.get(str(q["id"]), {}).get("omitir")]
            previo.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            indice.append({**ficha, "total": len(d["preguntas"])})
            continue
        if cat not in pdfs: continue
        qs, av = procesar(pdfs[cat][0], cat, c, None, pdfs[cat][1])
        informe += [f"## {cat}", "", f"{len(qs)} preguntas listas, {sum('imagen' in q or 'opciones_img' in q for q in qs)} con imagen.", ""]
        informe += [f"- Pregunta {n}: {t}" for n, t in av] + [""]
        if len(qs) < 40:
            informe += [f"**No se publica {cat}: se leyeron menos de 40 preguntas.**", ""]; error = True; continue
        (DATOS / f"{cat}.json").write_text(json.dumps(dict(categoria=cat, oficial=True, preguntas=qs), ensure_ascii=False, indent=1), encoding="utf-8")
        indice.append({**ficha, "total": len(qs)})
    if not indice:
        n = len(json.loads((DATOS / "muestra.json").read_text(encoding="utf-8"))["preguntas"])
        indice.append(dict(id="muestra", nombre="Muestra", detalle="ejemplos no oficiales", archivo="datos/muestra.json", total=n, oficial=False))
        informe += ["No hay balotarios publicados: la app usa las preguntas de muestra.", ""]
    (DATOS / "indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
    (R / "revision.md").write_text("\n".join(informe), encoding="utf-8")
    print("\n".join(informe))
    return 1 if error else 0

if __name__ == "__main__": sys.exit(main())
