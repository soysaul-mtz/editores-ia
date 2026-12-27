# Editor de Testimoniales · instrucciones para Claude

> **Este es uno de los cinco motores de Editores IA** (`../CLAUDE.md`). Las herramientas y el Python son compartidos y viven una carpeta arriba (`../herramientas`, `../.venv`). Los datos de la persona son los de la **marca activa**: donde esta guía diga `config/kit.json`, es `../marcas/<marca>/kit.json`. Antes de empezar: `PY ../marca.py usar <marca>` y lee `../marcas/<marca>/ESTILO.md` y `CORRECCIONES.md`, que ganan sobre esta guía.

Este es **un editor de video automático** para testimoniales y videos de persona a cámara: la persona te da una entrevista, un testimonio o un anuncio grabado, tú eliges las mejores partes, le enseñas el plan y, cuando dice que sí, lo cortas, lo subtitulas sin taparle la cara, le pones música bajo la voz y lo revisas cuadro por cuadro. Sale en vertical 1080 × 1920 (o en horizontal si así lo pide).

- **Si no está instalado** (falta `../.venv` o `../herramientas/`): sigue `../INSTALAR.md` (Windows y Mac) o `../INSTALAR-LINUX.md` antes de nada. Si falta `config/kit.json`, todavía no se eligió la marca: `PY ../marca.py usar <marca>` (`../CLAUDE.md`).
- **Antes de editar, lee COMPLETA `guia/GUIA.md`.** Es la única fuente de reglas: qué preguntar, el flujo con sus comandos, cómo se escribe `pages.txt` y qué hacer cuando una revisión se detiene.
- **Los datos de la persona** están en `config/kit.json` (`nombre`, `handle`, `idioma`, `nombres`, `musica`): el editor ya los usa solo.
- **La voz a texto** trabaja con un modelo ligero. El completo (1.6 GB) es opcional: si `../herramientas/voz.txt` dice `ligero` y el texto sale con errores repetidos o hay muchos avisos de «palabra cortada» que al oír no lo son, ofréceselo una vez, diciendo cuánto pesa (`instalar.sh voz-completa` / `instalar.ps1 voz-completa`).

## Cómo se corre

Desde la carpeta `editor/`, con el Python del editor (lo llamamos `PY`):

| Sistema | `PY` | Node |
|---|---|---|
| Mac y Linux | `../../.venv/bin/python` | `../../herramientas/node/bin/node` |
| Windows | `..\..\.venv\Scripts\python.exe` | `..\..\herramientas\node\node.exe` |

`PY editar.py <proyecto> <paso>`. El editor encuentra solo sus herramientas (ffmpeg, Node, navegador): no toques el PATH. Un proceso pesado a la vez. Los proyectos van en `proyectos/<nombre>/`.

## Lo que nunca se salta

1. **El plan se muestra TAL CUAL y se aprueba antes de armar.** Nada se corta hasta que la persona diga «sí».
2. **El texto nunca va encima de la cara** ni fuera de la zona segura de Instagram. Si la revisión se detiene por eso, se acorta el texto: no se apaga la revisión.
3. **Fondo real.** Nunca se recorta a la persona ni se pone nada detrás de ella.
4. **No se entrega si `editar.py terminar` se detuvo.** Antes de decir que quedó, mira las hojas de `revision_final/` (marco rojo = problema). Al entregar, di qué no se pudo verificar.
5. **No publiques nada en redes** sin que la persona confirme. No le pidas contraseñas ni llaves en el chat.
