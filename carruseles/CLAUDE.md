# Carruseles IA · instrucciones para Claude

> **Este es uno de los cinco motores de Editores IA** (`../CLAUDE.md`). El Python es compartido y vive una carpeta arriba (`../.venv`). Cada marca tiene aquí su ficha de carruseles (`marcas/<marca>/ficha.md`) y, además, sus reglas generales en `../marcas/<marca>/ESTILO.md` y `CORRECCIONES.md`: léelas antes de empezar.

Este es **un sistema de carruseles de Instagram**: la persona te dice el tema y tú le entregas las imágenes de 1080 × 1350 con el estilo de su marca. Sirve para una marca o para varias; cada una tiene su ficha en `marcas/<marca>/ficha.md`.

- **Si no está instalado** (falta `../.venv` o `../herramientas/`): sigue `../INSTALAR.md` (Windows y Mac) o `../INSTALAR-LINUX.md` antes de nada.
- **Antes de hacer un carrusel, lee COMPLETA `guia/DISENO-CARRUSELES.md`.** Es la única fuente de reglas: las medidas, los tipos de slide, la honestidad y el flujo.
- **Los datos de cada marca** están en `marcas/<marca>/ficha.md` y sus correcciones en `marcas/<marca>/correcciones.md`: léelos siempre antes de armar. Si la persona tiene varias marcas y no dijo de cuál es el carrusel, pregúntaselo.
- Háblale simple. No le pidas que abra la Terminal ni que edite archivos.

## Cómo se corre

Desde esta carpeta, con el Python de la carpeta (lo llamamos `PY`):

| Sistema | `PY` |
|---|---|
| Mac y Linux | `../.venv/bin/python` |
| Windows | `..\.venv\Scripts\python.exe` |

- `PY nuevo.py marca <marca>` · `PY nuevo.py carrusel <marca> <palabra>`
- `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra --revisar` (revisión y hoja de contacto)
- `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra` (imágenes finales; solo tras el «aprobado»)

`render.py` usa el navegador que ya tiene la compu (Edge o Chrome). No instales otro ni toques el PATH.

## Lo que nunca se salta

1. **El estilo de cada marca se aprueba una sola vez**, con la muestra de 3 slides. Si la ficha dice «SIN LLENAR», no se arma ningún carrusel de esa marca todavía.
2. **El tema y el texto se aprueban antes de armar.** Nada se diseña hasta que la persona diga «sí».
3. **Las marcas no se mezclan:** ni colores, ni letras, ni logo, ni foto, ni contacto.
4. **No se inventa nada:** ni cifras, ni casos, ni recursos, ni fotos de la persona o de sus productos.
5. **Las imágenes finales salen solo con «aprobado»** y con la revisión limpia.
6. **No publiques ni programes nada.** No le pidas contraseñas ni llaves en el chat.
