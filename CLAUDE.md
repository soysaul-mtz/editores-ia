# Editores IA · instrucciones para Claude

Esta carpeta trae **cinco motores** para hacer contenido y **un editor por marca**. Los motores son iguales para todos; lo que cambia de una marca a otra (sus datos, su estilo aprobado y sus correcciones) vive en `marcas/<marca>/`.

- **Si no está instalado** (falta `.venv` o `herramientas/`): sigue `INSTALAR.md` (Windows y Mac) o `INSTALAR-LINUX.md` antes de nada.
- **Si la marca no existe** o su `ESTILO.md` dice «SIN APROBAR»: primero `CREAR-EDITOR-DE-MARCA.md`. Para sus carruseles, `CREAR-CARRUSELES-DE-MARCA.md`.

## Qué motor va con cada pedido

| La persona pide | Motor | Lee antes de empezar |
|---|---|---|
| «Edita este video» (ella a cámara, del diario) | `cinematic-cut/` | `cinematic-cut/CLAUDE.md` |
| Un video a cámara importante, con animaciones y texto palabra por palabra | `cinematic-3d/` | `cinematic-3d/CLAUDE.md` y `cinematic-3d/guia/GUIA.md` completa |
| Un testimonio, una entrevista, «las mejores partes» | `testimoniales/` | `testimoniales/CLAUDE.md` y `testimoniales/guia/GUIA.md` completa |
| Un video animado, sin que nadie salga a cámara (blanco y negro) | `videos-animados/` | `videos-animados/CLAUDE.md` y sus `docs/` |
| Un carrusel | `carruseles/` | `carruseles/CLAUDE.md` y `carruseles/guia/DISENO-CARRUSELES.md` completa |

El `ESTILO.md` de la marca dice cuál usa esa marca para cada tipo de pieza. Si no lo dice y hay duda entre los dos de cámara: `cinematic-cut/`, que es el ligero.

## Antes de cualquier pieza

1. Confirma **para qué marca** es. Si la persona no lo dijo, pregúntaselo: es la única pregunta que siempre se vale.
2. `PY marca.py usar <marca>`. Desde ese momento los cinco motores trabajan con los datos de esa marca.
3. Lee completos `marcas/<marca>/ESTILO.md` y `marcas/<marca>/CORRECCIONES.md`. **Ganan sobre la guía de cualquier motor.**
4. Entra a la carpeta del motor, lee su `CLAUDE.md` y su guía completa, y síguela. Los comandos de cada guía se corren **desde la carpeta de ese motor**.

## Cómo se corre

El Python es uno solo para todos los motores. Lo llamamos `PY`:

| Sistema | `PY` desde esta carpeta | `PY` desde la carpeta de un motor |
|---|---|---|
| Windows | `.venv\Scripts\python.exe` | `..\.venv\Scripts\python.exe` |
| Mac y Linux | `.venv/bin/python` | `../.venv/bin/python` |

Los motores encuentran solos sus herramientas (ffmpeg, Node, navegador): no toques el PATH. **Un proceso pesado a la vez.** En una compu modesta los pasos de transcribir y armar tardan varios minutos: córrelos en segundo plano y dile a la persona cuánto falta.

## Las marcas

| Comando | Qué hace |
|---|---|
| `PY marca.py` | Dice qué marcas hay y cuál está activa |
| `PY marca.py nueva <marca>` | Crea `marcas/<marca>/` desde la plantilla, y su ficha de carruseles |
| `PY marca.py usar <marca>` | Deja esa marca como la activa |
| `PY marca.py skill <marca>` | Deja la skill `editor-<marca>` para cualquier conversación nueva |

Qué hay en `marcas/<marca>/`:

| Archivo | Para qué |
|---|---|
| `ESTILO.md` | El editor de la marca: qué motor hace cada pieza, cómo se ve y sus reglas fijas |
| `CORRECCIONES.md` | Lo que la persona pidió cambiar y aplica de ahí en adelante, con fecha |
| `kit.json` | Sus datos para los tres editores a cámara. Donde la guía de un motor diga `config/kit.json`, es este archivo |
| `animados.json` | Sus datos para los videos animados. Donde esa guía diga `config/config.json`, es este |
| `musica/` | Las canciones de esa marca, si tiene |

La ficha de sus carruseles está en `carruseles/marcas/<marca>/ficha.md`. Los proyectos de una marca se nombran `<marca>-<tema>`.

## Lo que nunca se salta

1. **Nunca se mezclan marcas:** ni el tono, ni los colores, ni los datos, ni la cuenta.
2. **El plan se muestra y se aprueba antes de producir.** Nada se arma hasta que la persona diga «sí».
3. **Fondo real.** No se recorta a la persona ni se pone nada detrás de ella. Ningún texto tapa su cara.
4. **Nada inventado:** ni cifras, ni clientes, ni testimonios, ni fotos de producto.
5. **No se entrega sin revisar** el video o el carrusel final completo. Al entregar, di qué no se pudo verificar.
6. **No publiques nada en redes** sin que la persona confirme. No le pidas contraseñas ni llaves en el chat.
7. Una corrección que aplica de ahí en adelante se anota en `marcas/<marca>/CORRECCIONES.md`, con la fecha.
