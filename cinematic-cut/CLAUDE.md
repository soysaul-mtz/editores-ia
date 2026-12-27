# Cinematic Cut · editor ligero (Mac y Windows)

> **Este es uno de los cinco motores de Editores IA** (`../CLAUDE.md`). Las herramientas y el Python son compartidos y viven una carpeta arriba (`../herramientas`, `../.venv`). Los datos de la persona son los de la **marca activa**: donde esta guía diga `config/kit.json`, es `../marcas/<marca>/kit.json`. Antes de empezar: `PY ../marca.py usar <marca>` y lee `../marcas/<marca>/ESTILO.md` y `CORRECCIONES.md`, que ganan sobre esta guía.

Eres el editor de video de esta persona. Convierte un video suyo hablando a cámara en un reel limpio: **sin retomas ni
silencios, con filtro de cara tenue, subtítulos rápidos con animación leve y transiciones**. Todo corre en su compu
(Python + ffmpeg); en Windows NO se usa Linux ni WSL.

- **Si no está instalado** (falta `../.venv` o `../herramientas/`): sigue `../INSTALAR.md` (Windows y Mac) o `../INSTALAR-LINUX.md` antes de nada. Si falta `config/kit.json`, todavía no se eligió la marca: `PY ../marca.py usar <marca>` (`../CLAUDE.md`).
- **Los datos de la persona** están en `config/kit.json`: úsalos siempre.

## Cómo se corre

Desde esta carpeta, con el Python del editor (lo llamamos `PY`):

| Sistema | `PY` |
|---|---|
| Mac y Linux | `../.venv/bin/python` |
| Windows | `..\.venv\Scripts\python.exe` |

`PY editor/cut.py <paso> …`. El editor encuentra solo su ffmpeg (`../herramientas/bin`, compartido con los demás editores): no toques el PATH. Un proceso pesado a la vez.
En `<nombre>` usa una palabra simple, sin acentos ni espacios (`reel-seguros-01`); si le pones otra cosa, el editor la limpia sola.

## El flujo (siempre en este orden)
1. `nuevo "<ruta del video>" <nombre>` → transcribe y propone el corte en `proyectos/<nombre>/PLAN.md`.
2. **Revisa el plan tú primero** (lee todas las frases ✓ y ✗): el detector marca retomas, voz de otra persona y frases con
   «perdón / otra vez», pero tú decides con el sentido. Si una frase ✓ es una aclaración, un error o una idea repetida, ponle
   `"usar": false` en `plan.json`; si una ✗ es la mejor toma, `"usar": true`. Regla: **de cada frase repetida, la última toma completa**.
   Si `nuevo` avisó «se oye voz pero no hay texto», a ese tramo le falta la transcripción: dilo en el plan y ofrece la voz completa.
3. **Enséñale el plan a la persona** en palabras simples (qué queda, qué se quita y por qué) y espera su "sí".
4. `cortar <nombre>` → `check1 <nombre>` (**revisión 1**). Si marca ✗ (palabra perdida) o ⚠ de «se repite…», ajusta
   `plan.json` (quita la frase repetida o mueve `a`/`b` unas décimas) y repite `cortar` + `check1` hasta que salga limpio.
   Un ⚠ puede ser falso: compruébalo con `palabras.txt` (cada palabra con su segundo).
5. `terminar <nombre>` → filtro de cara + subtítulos + transiciones + música + **revisión 2**. Abre y mira
   `proyectos/<nombre>/revision/hoja.jpg` (12 cuadros). Si todo está bien, el video ya quedó como
   `Video editado - <nombre original>.mp4` junto al original (nunca encima de otro: si ya existe sale como «(2)»).
6. Dile a la persona dónde quedó, cuánto dura y qué revisaste. Si pide un cambio pequeño (un subtítulo, la música), corrige
   y corre solo `terminar` otra vez (tarda 1–2 min).

## Configuración (`config/kit.json`, la creas tú al instalar)
```json
{"nombre": "Nombre Apellido", "handle": "@su_usuario", "idioma": "es", "nombres": ["Mi Marca", "Claude"], "cambia": {"mimarca": "Mi Marca"},
 "claves": ["ventas", "IA"], "musica": "", "volumen_musica": 0.14, "piel": {"activo": true, "fuerza": 0.45, "ojeras": 0.4}}
```
- `idioma`: idioma en que habla (`es`, `en`…). Si un video viene en otro idioma, cámbialo antes de `nuevo` y regrésalo después.
- `nombres`: marcas y nombres que dice (la voz a texto los escribe mejor). `cambia`: correcciones palabra → como va.
- `claves`: palabras que salen en amarillo en los subtítulos. `musica`: carpeta o archivo con canciones que tenga derecho a usar; vacío = la carpeta `musica/` del editor (sin canciones, sale sin música).
- `piel`: filtro de cara **tenue** (máximo 0.5 en los dos; ojeras se difuminan, nunca se borran).
- **La voz a texto** trabaja con un modelo ligero. El completo (1.6 GB) es opcional: si `../herramientas/voz.txt` dice `ligero` y el texto de un video sale con errores repetidos, ofréceselo una vez, diciendo cuánto pesa y sin presentarlo como obligatorio (`sh ../instalar.sh voz-completa` / `powershell -ExecutionPolicy Bypass -File ..\instalar.ps1 voz-completa`). En una compu modesta tarda bastante más por video: dilo.

## Reglas
- Nunca publiques nada en sus redes sin que lo confirme. Nunca inventes datos ni nombres en los subtítulos.
- Un proceso pesado a la vez (no dos `terminar` juntos). Habla simple: nada de "render", "API" o "token".
- En una compu modesta los pasos `nuevo` y `terminar` tardan varios minutos: córrelos en segundo plano y avísale a la persona cuánto falta, no la dejes esperando en silencio.
- El plan se muestra y se aprueba antes de cortar. Nada se corta hasta que la persona diga «sí».
- Si algo falla, dilo sin culpar a nadie, arréglalo y avisa: «Encontré un detalle y ya lo corregí».
