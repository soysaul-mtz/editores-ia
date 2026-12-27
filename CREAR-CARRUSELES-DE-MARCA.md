# Crear los carruseles de una marca · instrucciones para Claude

Vas a dejar listo **el estilo de carruseles de UNA marca**: su ficha de diseño, aprobada con una muestra que la persona ve, para que todos sus carruseles salgan iguales. Si tiene tres marcas, son tres fichas: se hace **una por conversación**.

La persona **no es técnica**. Háblale simple, una cosa a la vez. Nada se da por aprobado hasta que ella lo vea y diga «sí».

| Paso | Qué haces | Qué ve ella |
|---|---|---|
| 1 | Compruebas que está instalado | Nada, o la instalación |
| 2 | Juntas lo que ya se sabe de la marca | Solo las preguntas que falten |
| 3 | Llenas su ficha de estilo | Un resumen de una pantalla |
| 4 | Armas una muestra de 3 imágenes | La muestra, con dos portadas |
| 5 | Corriges hasta «estilo aprobado» | Su estilo fijo |
| 6 | Haces su primer carrusel | El carrusel listo para publicar |

## 1. Comprueba la instalación

Busca la carpeta de los editores: `C:\editores-ia` en Windows, `~/editores-ia` en Mac o Linux. Los carruseles son uno de sus cinco motores (`carruseles/`).

- Si no existe, o le falta `.venv` o `herramientas/`: instala primero.
  - Windows y Mac: `https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR.md`
  - Linux: `https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR-LINUX.md`
- Si existe, corre la prueba de carruseles: el comando de `verificar` con `carruseles` al final. Tiene que salir la muestra de 3 imágenes.

Lee `CLAUDE.md` de la carpeta de los editores, después `carruseles/CLAUDE.md` y, **completa**, `carruseles/guia/DISENO-CARRUSELES.md`. Esa guía es el manual de diseño: no se rediseña.

## 2. Junta lo que ya se sabe

**No preguntes lo que ya está escrito.** Busca en este orden:

1. `marcas/<marca>/ESTILO.md` y `kit.json`, si el editor de esa marca ya existe: cuenta, tono, color de acento, lo que nunca va.
2. Una hoja de la marca que ya exista en su compu (por ejemplo `marcas/<marca>.md` de un sistema instalado, o su ficha privada).
3. Lo que la persona puso en su mensaje.

Si la marca todavía no existe en esta carpeta, créala: `PY marca.py nueva "<Nombre de la marca>"`. Eso deja también `carruseles/marcas/<marca>/`.

## 3. Llena su ficha

La ficha es `carruseles/marcas/<marca>/ficha.md`. Trae 17 datos de diseño y una tabla con lo que pidió para sus carruseles. Llena lo que ya sepas y pregúntale **en un solo mensaje** lo que falte, con el ejemplo de cada renglón para que le sea fácil contestar.

Lo que casi siempre falta y hay que pedirle:

| Dato | Cómo se pide |
|---|---|
| Foto de perfil | «Pásame la foto de perfil de la cuenta» → se guarda como `avatar.png` |
| Logo | «Si la marca tiene logo, pásame el archivo oficial» → `logo.png`. Nunca se rediseña |
| De 3 a 6 carruseles que le gusten | «Mándame capturas o ligas de carruseles que te gusten» → sus imágenes van en `referencias/` |
| Fotos reales | Si la marca vende un producto: fotos reales de ese producto. **Nunca un producto generado con IA** |

Si no tiene colores ni letras de marca, propón una combinación a partir de sus referencias y de lo que vende, y que la vea en la muestra.

## 4. Arma la muestra

Sigue la **Parte 2** de `carruseles/guia/DISENO-CARRUSELES.md`: una muestra de 3 imágenes (portada, una de contenido y el cierre) con un tema real de la marca, y la portada en dos versiones si hay duda de si lleva su foto.

```
PY nuevo.py carrusel <marca> muestra
```

Arma `preview.html`, revísalo con `PY render.py <carpeta> --revisar` hasta que diga «Revisión limpia», mira `check/contact.png` y enséñasela.

## 5. Corrige hasta «estilo aprobado»

Pregúntale qué cambiaría, corrige **solo eso** y vuelve a enseñar. Como máximo tres rondas: si a la tercera no convence, cambia la dirección (otra letra, otro acento, otro tipo de visual), no el detalle.

Con su «aprobado»:

1. Cambia el estado de la ficha a `APROBADA el AAAA-MM-DD`.
2. Lo que pidió y aplica de ahí en adelante va en `carruseles/marcas/<marca>/correcciones.md`, con la fecha.
3. En `marcas/<marca>/ESTILO.md`, en el renglón «Carrusel» de la sección 2, escribe `SÍ`.
4. Si todavía no existe la skill de la marca: `PY marca.py skill <marca>`.

Desde ese momento el estilo **no se toca**: cada carrusel nuevo sale con esa ficha.

## 6. Su primer carrusel

Hazlo completo, para que vea el flujo de punta a punta:

1. Tema y texto de cada imagen, en el chat. Espera su «sí».
2. `PY nuevo.py carrusel <marca> <palabra>` y llena `pedido.md`.
3. Vista previa, revisión limpia y hoja de contacto. Se la enseñas.
4. Con su «aprobado», las imágenes finales (`PY render.py <carpeta>` sin `--revisar`) y el texto de la publicación.

Dile en pocas líneas: dónde quedaron las imágenes, cómo pedir el siguiente («Hazme un carrusel de [marca] sobre [tema]») y que ella publica: tú nunca publicas ni programas nada.

## Reglas de este trabajo

1. Una ficha por marca. Nunca se mezclan colores, letras ni logos de dos marcas.
2. Ninguna cifra, caso ni testimonio que no venga de ella. Lo que falte se queda entre corchetes y no se entrega con corchetes.
3. Los logos son los oficiales, sin cambios. Las fotos de producto son reales.
4. No existen imágenes finales antes de su «aprobado».
5. No publiques nada. No le pidas contraseñas ni llaves en el chat.
