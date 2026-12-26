# Practica Brevete

Simulacro del examen de reglas de tránsito del Perú, hecho para el celular. Gratis, sin registro, sin publicidad y sin API. Se instala como app y funciona sin conexión.

**Proyecto independiente, sin relación con el MTC.** No reemplaza el examen ni el simulacro oficial.

## Qué hace

- Simulacro con las reglas del examen real: 40 preguntas en 40 minutos; se aprueba con 35.
- Práctica por tema con la respuesta al instante.
- Repaso de las preguntas falladas.
- El avance queda solo en el dispositivo de cada persona.

## Cómo imita el examen real

Sigue la [Directiva 004-2016-MTC/15, aprobada por la R.D. 3748-2016-MTC/15](https://www.gob.pe/institucion/mtc/informes-publicaciones/1928110-examen-de-conocimientos-para-postulantes-a-licencias-de-conducir):

- 20 preguntas de materias generales y 20 específicas de la categoría. En A-I, B-IIa y B-IIb, las 40 son generales.
- Muestra la hora de inicio y de término, y avisa cuando faltan 5 minutos.
- Termina cuando se acaba el tiempo o cuando la persona finaliza.
- El resultado separa correctas, incorrectas y sin contestar, y los aciertos por materia.
- No se puede retroceder: al pasar a la siguiente, la respuesta queda fija.
- En computadora se responde con el teclado: A, B, C o D para marcar y Enter para avanzar. También funciona en la práctica por tema.

La directiva no dice en qué orden salen las preguntas. La app muestra primero las generales y luego las específicas, como el balotario.

Para compartir una categoría directamente, agrega `?categoria=A-IIb` a la dirección.

## Publicarlo en GitHub Pages

1. Crea un repositorio público y sube todo el contenido de esta carpeta a la rama `main`, incluida `.github`.
2. En **Settings > Pages > Source**, elige **GitHub Actions**.
3. En **Actions**, abre "Publicar en GitHub Pages" y pulsa **Run workflow**.

La dirección será `https://TU-USUARIO.github.io/NOMBRE-DEL-REPO/`.

## Las preguntas

Están las nueve categorías, leídas de los [PDF oficiales del MTC en gob.pe](https://www.gob.pe/institucion/mtc/informes-publicaciones/1928110-examen-de-conocimientos-para-postulantes-a-licencias-de-conducir) en diciembre de 2026:

| Categoría | Preguntas |
|---|---|
| A-I | 200 |
| A-IIa | 224 |
| A-IIb | 270 |
| A-IIIa | 271 |
| A-IIIb | 270 |
| A-IIIc | 338 |
| B-IIa y B-IIb | 204 cada una |
| B-IIc | 243 |

Las 200 de A-I coinciden con el PDF oficial, y las categorías profesionales usan esas mismas 200 como materias generales.

- No están la 247 de A-IIIa, la 246 de A-IIIb, la 307 de A-IIIc y la 232 de B-IIc: el PDF oficial no trae su respuesta. El de A-IIb salta de la 266 a la 268.
- En la clase B, las preguntas 106 y 107 tienen límites de velocidad antiguos. Se practican con un aviso y no entran al simulacro.

En A-I y en las generales de la clase A:

- Las preguntas 54 y 55 tienen límites de velocidad antiguos. Se practican con un aviso y no entran al simulacro.
- Las preguntas 47 y 160 llevan un aviso porque la norma cambió.
- En la 87 (opción c) y la 153 (opción b) el PDF tiene el texto cortado. Se marca con […] y no son las respuestas correctas.

### Agregar o actualizar una categoría

1. Descarga el PDF oficial. Los enlaces están en la app, en "Referencias y descargas".
2. En GitHub, entra a `balotarios/`, pulsa **Add file > Upload files** y súbelo con el nombre de su categoría, por ejemplo `A-IIb.pdf`. También sirve la separata de El Peruano: va como `clase-B.pdf` y crea B-IIa, B-IIb y B-IIc.
3. GitHub lo convierte, publica la categoría y deja el PDF para descargar en la app.
4. En **Actions**, abre la ejecución y lee la revisión: indica preguntas excluidas, imágenes faltantes y textos cortados. Compara con el PDF antes de compartir.

En las categorías profesionales la numeración se reinicia en las materias específicas. Aquí sigue corrida: si hay 200 generales, la específica 1 es la 201.

Una categoría con menos de 40 preguntas leídas no se publica.

### Comprobar A-I contra el PDF oficial

A-I está marcada como `"revisado": true`. Por eso `A-I.pdf` no la reemplaza: compara las 200 preguntas y respuestas, muestra las diferencias en la revisión y activa la descarga del PDF. Marca igual cualquier categoría que ya hayas revisado a mano.

### Corregir una pregunta

Edita `datos/correcciones.json`. `correcta` empieza en 0 (a = 0, b = 1, c = 2, d = 3):

```json
{
  "A-I": {
    "88": { "opciones": ["...", "...", "...", "..."], "correcta": 2 },
    "120": { "omitir": true },
    "15": { "explicacion": "Texto que se muestra al responder." },
    "54": { "fuera": true, "aviso": "Se practica con este aviso, pero no entra al simulacro." }
  }
}
```

## Probarlo en tu computadora

Con [Node.js](https://nodejs.org/), desde la carpeta del proyecto:

```
npx --yes http-server . -p 8000 -c-1
```

Abre `http://localhost:8000` en una ventana de incógnito: la app guarda una copia para funcionar sin conexión y, en una ventana normal, podrías ver una versión anterior.

Si prefieres Python, usa `python -m http.server 8000`.

### Convertir los PDF antes de subirlos

GitHub los convierte solo, pero puedes revisar el resultado antes en tu computadora. Necesitas Python 3.12:

```
python -m pip install -r scripts/requirements.txt
python scripts/extraer.py
```

Actualiza `datos/` y escribe `revision.md` con lo que conviene mirar a mano.

## Licencia

Código y preguntas de muestra: MIT. Tipografía Overpass: SIL Open Font License (`fuentes/LICENSE-OFL.txt`). Los balotarios son publicaciones del MTC y no están cubiertos por la licencia de este proyecto.
