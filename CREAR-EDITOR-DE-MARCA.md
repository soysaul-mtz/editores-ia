# Crear el editor de una marca · instrucciones para Claude

Vas a dejar listo **el editor de UNA marca**: una carpeta con sus datos, su estilo aprobado y sus reglas, para que todas sus piezas salgan iguales sin volver a explicarlo. Si la persona tiene tres marcas, son tres editores: se hace **uno por conversación**, empezando por el que ella diga.

La persona **no es técnica**. Háblale simple, una cosa a la vez, y no le pidas que abra archivos ni la Terminal. Nada se da por aprobado hasta que ella lo vea y diga «sí».

| Paso | Qué haces | Qué ve ella |
|---|---|---|
| 1 | Compruebas que los editores están instalados | Nada, o la instalación |
| 2 | Juntas lo que ya se sabe de la marca | Solo las preguntas que falten |
| 3 | Creas la carpeta de la marca y pones sus datos | Un resumen de una pantalla |
| 4 | Haces una muestra con un video suyo | Dos o tres opciones de cómo se ve |
| 5 | Corriges hasta que apruebe | Su muestra aprobada |
| 6 | Dejas fijo el estilo y la skill | Cómo pedirlo de ahí en adelante |

## 1. Comprueba la instalación

Busca la carpeta de los editores: `C:\editores-ia` en Windows, `~/editores-ia` en Mac o Linux. Si existe la skill `editores-ia`, al final dice la ruta exacta.

- Si no existe la carpeta, o le falta `.venv` o `herramientas/`: instala primero.
  - Windows y Mac: `https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR.md`
  - Linux: `https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR-LINUX.md`
- Si existe, corre la prueba rápida (`verificar`, paso 4 de `INSTALAR.md`). Con un ✗ no sigas: arréglalo primero.

Lee `CLAUDE.md` de esa carpeta. `PY` es el Python de los editores, como lo explica ahí.

## 2. Junta lo que ya se sabe

**No preguntes lo que ya está escrito.** Antes de preguntar, busca en este orden:

1. Lo que la persona puso en su mensaje (la marca, una carpeta, un archivo).
2. Una hoja de la marca que ya exista en su compu. Por ejemplo, si tiene instalado un sistema con `marcas/<marca>.md`, `config/kit-<marca>.json` o una ficha privada: léelos completos.
3. La ficha de carruseles de esa marca, si ya existe: `carruseles/marcas/<marca>/ficha.md`.

Después pregúntale **en un solo mensaje, con palabras simples, solo lo que falte** de esta lista:

| # | Dato | Para qué |
|---|---|---|
| 1 | Nombre de la marca y su cuenta (@usuario) | La firma y el nombre del editor |
| 2 | Quién sale a cámara, o si nadie sale | Decide qué motores usa esta marca |
| 3 | A quién le habla y de qué | El tono de los textos en pantalla |
| 4 | A dónde manda a la gente al final (una sola cosa) | El cierre de cada video |
| 5 | Nombres propios y marcas que repite | Que el texto los escriba bien |
| 6 | Lo que nunca debe salir | Reglas fijas |
| 7 | Si tiene color y letra de marca, o logo | El aspecto |
| 8 | Dos o tres videos de otras cuentas que le gusten | La dirección del estilo |
| 9 | Si tiene música con derecho a usarla | Con música o sin música |
| 10 | Un video suyo sin editar, de 30 a 60 segundos, para la muestra | Sin video real no hay muestra |

Si una marca **no lleva cámara** (solo videos animados y carruseles), no pidas el punto 10: la muestra es un video animado corto.

## 3. Crea la carpeta de la marca

Desde la carpeta de los editores:

```
PY marca.py nueva "<Nombre de la marca>"
```

Te dice el nombre corto de la carpeta (por ejemplo `mi-marca`). Llena, en `marcas/<marca>/`:

**`kit.json`**: sus datos para los tres editores a cámara.

```json
{
  "marca": "Nombre de la marca",
  "nombre": "Nombre de quien sale a cámara",
  "handle": "@su_usuario",
  "idioma": "es",
  "cta": "",
  "nombres": ["Nombres propios y marcas que suele decir"],
  "cambia": {},
  "claves": [],
  "musica": "",
  "duracion_max": 60,
  "piel": {"activo": true, "fuerza": 0.45, "suave": 0.8, "color": 0, "ojeras": 0.4}
}
```

- `cta`: la palabra que quiere que le comenten («comenta INFO»). **Vacío** si todavía no tiene una respuesta automática funcionando: no se promete lo que no existe.
- `nombres`: ayudan a que el texto escriba bien su nombre, su marca y lo que repite.
- `cambia`: correcciones de palabras que se oyen mal (`{"cernio": "Zernio"}`). Se va llenando con el uso.
- `claves`: palabras que se resaltan en los subtítulos.
- `musica`: la ruta completa de `marcas/<marca>/musica` si puso canciones ahí. Vacío = sin música.
- `piel`: déjalo así. Es el retoque aprobado, muy sutil.
- **No pongas todavía** `"estilo"` ni `"acento"`: se eligen con la muestra, viéndola.

**`animados.json`**: sus datos para los videos animados (`usuario`, `a_quien_le_hablas`, `de_que_hablas`, `cierre_voz`, `entrega`). Si la marca no va a usar videos animados, llena solo `usuario`.

**`ESTILO.md`**: llena las secciones 1 y 2 con lo que ya sabes. La sección 3 se llena después de la muestra.

Después:

```
PY marca.py usar <marca>
```

Enséñale a la persona, en una pantalla, lo que entendiste de su marca y qué motor vas a usar para cada tipo de pieza. Espera su «sí» o sus correcciones.

## 4. Haz la muestra

**Con cámara.** Usa su video sin editar y el motor que le toca a esa marca:

- Si la compu es modesta (8 GB de memoria o menos) o la marca es de videos del diario: `cinematic-cut/`.
- Si quiere animaciones y texto palabra por palabra, y la compu aguanta: `cinematic-3d/`. Su guía trae cómo enseñar de 2 a 4 opciones de look en cuadros fijos de su propio video (`cinematic-3d/guia/GUIA.md` › «Cómo se decide el look»): hazlo así.

Lee el `CLAUDE.md` y la guía completa del motor y sigue su flujo tal cual, con su plan y su «sí». Nombra el proyecto `<marca>-muestra`.

**Sin cámara.** Haz un video animado corto con `videos-animados/` sobre un tema que ella apruebe. La voz de ese motor necesita una cuenta de ElevenLabs: si no la tiene, dilo y enséñale la muestra sin voz (`PY v.py cuadros` y una parte), o deja la muestra para cuando la tenga. No la sustituyas por otra cosa.

Avísale cuánto va a tardar. En una compu modesta la muestra puede llevar de 10 a 30 minutos.

## 5. Corrige hasta que apruebe

Enséñale la muestra y pregúntale qué cambiaría. Corrige **solo lo que pidió** y vuelve a enseñar. Como máximo tres rondas: si a la tercera no convence, el problema es la dirección, no el detalle. Regresa al paso 4 con otra opción de look.

Lo que **no** se negocia, aunque lo pida: recortarla del fondo, poner texto sobre su cara, subir el retoque de piel hasta cambiarle las facciones, o usar música sin derechos. Explícale por qué en una línea y ofrece la alternativa.

## 6. Deja fijo el estilo

Con su «aprobado»:

1. Guarda en `kit.json` lo que eligió: `"estilo"` y, si tiene color de marca, `"acento": "#rrggbb"`.
2. Llena la sección 3 de `ESTILO.md` con lo aprobado, tal como quedó en la muestra, y la sección 5 con el archivo y la fecha. Escribe en la sección 4 sus reglas fijas, una por renglón, en frases que se puedan comprobar.
3. Cambia la primera línea de estado a `**Estado:** APROBADO el AAAA-MM-DD`.
4. Si pidió algo que aplica de ahí en adelante, anótalo en `CORRECCIONES.md` con la fecha.
5. Copia la muestra aprobada a `marcas/<marca>/muestra-aprobada.mp4`: es la vara con la que se compara cada video nuevo.
6. Deja su skill:

```
PY marca.py skill <marca>
```

Dile a la persona, en pocas líneas:

- que el editor de su marca ya quedó y cómo se llama;
- cómo se usa: «Edita este video para [marca]» y la ruta, o arrastrar el video al chat;
- que de ahí en adelante todos sus videos salen con ese estilo, y que si quiere cambiar algo solo lo diga;
- qué le falta a ella (música, logo, la cuenta de voz), si falta algo.

Si tiene más marcas, dile que la siguiente se hace en una conversación nueva con este mismo archivo.

## Reglas de este trabajo

1. Un editor por marca y una marca por conversación. Nunca copies el estilo de una marca a otra sin que ella lo pida.
2. No inventes datos de la marca. Lo que falte se queda como `[FALTA]` y se le pregunta.
3. La muestra es con un video suyo de verdad. Un video de prueba de colores no cuenta como muestra.
4. No toques el código de los motores para acomodar una marca: lo de cada marca vive en `marcas/<marca>/`.
5. No publiques nada. No le pidas contraseñas ni llaves en el chat.
6. Si algo falla, dilo sin culpar a nadie, arréglalo y avisa. Si no se resuelve en dos intentos, detente y dile qué pasó en una línea.
