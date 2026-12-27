# Diseño de carruseles

Manual de los carruseles de Instagram. Claude lo lee **completo** cada vez que se le pide un carrusel. Sirve para una marca o para varias: cada marca tiene su propia ficha y nunca se mezclan.

| Quién | Qué hace |
|---|---|
| **La persona** | Aprueba el estilo de cada marca una sola vez. Después aprueba tres cosas de cada carrusel: el tema con su texto, la vista previa y el texto de la publicación. |
| **Claude** | Arma el pedido con la persona, arma el carrusel siguiendo este manual, lo revisa y lo convierte a imágenes. No cambia el estilo aprobado y no publica. |

## Las carpetas

```
carruseles-ia/
  guia/DISENO-CARRUSELES.md      este manual
  plantilla/                     preview.html, pedido.md y ficha.md de base
  render.py                      revisa y convierte a imágenes
  nuevo.py                       crea la carpeta de una marca o de un carrusel
  marcas/
    _ejemplo/                    marca inventada de muestra (no se usa para publicar)
    <marca>/
      ficha.md                   su estilo (Parte 1) y su estado: SIN LLENAR o ESTILO APROBADO
      avatar.png                 foto de perfil
      logo.png                   su logo oficial, si lleva
      fuentes/                   sus letras (fuentes.css + archivos)
      referencias/               carruseles que le gustan
      correcciones.md            cambios que pidió y aplican de ahí en adelante
  carruseles/
    <marca>/
      AAAA-MM-DD-palabra/        una carpeta por carrusel: pedido.md, preview.html, notas.md, check/, slide-01.png…
```

`<marca>` y `palabra` van en minúsculas, sin espacios, acentos ni «ñ» (ejemplo: `mi-marca`, `ahorro`).

## Cómo se corre

Desde la carpeta de carruseles, con el Python de la carpeta (lo llamamos `PY`):

| Sistema | `PY` |
|---|---|
| Mac y Linux | `../.venv/bin/python` |
| Windows | `..\.venv\Scripts\python.exe` |

| Para | Comando |
|---|---|
| Crear una marca | `PY nuevo.py marca <marca>` |
| Crear un carrusel | `PY nuevo.py carrusel <marca> <palabra>` |
| Revisar (no crea las imágenes finales) | `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra --revisar` |
| Imágenes finales, tras el «aprobado» | `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra` |

---

## Parte 1 · La ficha de cada marca

Vive en `marcas/<marca>/ficha.md`. Se define una vez y queda fija para todos los carruseles de esa marca. Trae: cuenta, foto de perfil, palomita, logo, color de fondo, color del texto, un solo color de acento, las tres letras (titulares, texto, etiquetas), cómo se destaca la frase clave, el tipo de visuales, cuántas slides, cómo cierra, lo que nunca va, sus referencias y si llevan su foto. Abajo trae lo que pidió para sus carruseles (temas, cuántos, tono, datos reales que sí se pueden decir, nombres que deben ir bien escritos) y los valores exactos para la plantilla.

Claude calcula solo lo que falta a partir de esas respuestas: el gris del texto secundario, el color de las líneas y el tono claro del acento para rellenos.

**Con varias marcas:** cada una tiene su ficha, sus letras, sus colores y su cierre. Antes de armar, Claude confirma de qué marca es el carrusel. Nunca usa el color, la letra, el logo, la foto ni el contacto de una marca en el carrusel de otra.

---

## Parte 2 · La primera vez con una marca

Si la ficha dice «SIN LLENAR», Claude no arma ningún carrusel de esa marca todavía. Hace esto, en orden:

1. Crea la carpeta: `PY nuevo.py marca <marca>`.
2. Le pide a la persona lo que tenga: su cuenta, su foto de perfil, su logo en PNG, su manual de marca y de 3 a 6 links de carruseles cuyo diseño le guste. No tiene que saber de colores ni de letras. Guarda la foto como `avatar.png` y el logo como `logo.png`. El logo es el archivo oficial: no se rediseña, no se deforma y no se genera.
3. Saca los colores y las letras. Si hay manual de marca, salen de ahí, exactos. Si no lo hay, salen de sus referencias: los colores reales y la letra de uso libre más parecida.
4. De las referencias toma solo el acomodo: cuánto texto por slide, dónde va el titular, si llevan foto. Las guarda en `referencias/`. No se copian la marca, las frases ni las cifras de otros.
5. Llena `ficha.md`. Si el manual y las referencias no combinan, le pregunta a la persona qué prefiere, una pregunta a la vez.
6. Deja las letras en `marcas/<marca>/fuentes/` con su `@font-face` en `fuentes.css`, para que el carrusel no dependa de internet. Solo letras de uso libre. La carpeta ya trae dos de arranque.
7. Arma una muestra de 3 slides (portada, un paso y el cierre): `PY nuevo.py carrusel <marca> muestra`. Si no se sabe si llevan su foto, hace dos versiones de la portada, una con su foto y una sin ella.
8. Se la enseña a la persona. Aplica cambios hasta que diga **«estilo aprobado»**.
9. Anota en la ficha «ESTILO APROBADO el AAAA-MM-DD». Desde ahí el estilo no se vuelve a tocar, salvo que la persona lo pida con esas palabras.

---

## Parte 3 · Reglas fijas

No dependen de la marca. Aplican a todos los carruseles.

### Lienzo

- Cada slide mide **1080 × 1350 px**.
- Márgenes laterales de 90 px. Ese margen también protege el recorte que hace la cuadrícula del perfil.
- El contenido vive entre los 150 px y los 1200 px de alto. Arriba y abajo de eso solo van las piezas fijas.

### Piezas fijas de cada slide

| Pieza | Dónde | Tamaño |
|---|---|---|
| Encabezado: foto + cuenta | Arriba al centro, a 58 px del borde | Foto 40 px, texto 21 px |
| Numerador «01 / 09» | Arriba a la izquierda, a 117 px del borde | Letra de etiquetas, 20 px |
| Etiqueta («PASO 1 DE 7») | Empieza a 200 px del borde | 22 px, mayúsculas, dentro de una píldora con borde de acento |
| Paginador | Abajo al centro, a 58 px del borde | Puntos de 10 px; el activo mide 28 px y va en acento |

Las cuatro van en todas las slides, en el mismo lugar. El número de puntos del paginador es igual al número de slides.

### Tamaños de letra

| Texto | Tamaño | Límite |
|---|---|---|
| Titular de portada | 112 a 136 px | 3 líneas |
| Titular interior | 96 a 105 px | 2 líneas |
| Número de paso | 200 a 220 px, cursiva en acento | Un dígito o dos |
| Bajada | 36 a 40 px, en gris | 3 líneas, con lo importante en negritas |
| Texto dentro de tarjetas | 28 a 32 px | — |
| Pies de foto | 24 px | Es el mínimo para cualquier texto que se deba leer |
| «EJEMPLO ILUSTRATIVO» | 20 px, letra de etiquetas | Solo esta leyenda puede ir tan chica |

- Una sola frase destacada por titular.
- Una idea por slide. Si no se entiende en 3 segundos en el celular, sobra texto.
- Ninguna línea termina con una palabra sola. Se arregla uniendo las dos últimas palabras con `&nbsp;` o partiendo la línea con `<br>`.

### Color

- Entre 85 y 90 % fondo, 8 a 10 % texto, 2 a 5 % acento.
- Un solo color de acento en todo el carrusel.
- El texto debe leerse sin esfuerzo sobre el fondo. Si el acento es muy claro para texto, se usa solo en rellenos y líneas.

### Tipos de slide

| Tipo | Lleva |
|---|---|
| **Portada** | Etiqueta, titular grande con un resultado o una promesa real, frase clave destacada, un dibujo o una foto abajo a la derecha. Si es una lista, «7 pasos →» abajo a la izquierda. |
| **Paso** | Etiqueta «PASO N DE N», número grande junto al titular, bajada, y un visual anclado abajo. |
| **Dato** | La cifra en grande y en acento, qué significa y de dónde sale. Solo cifras confirmadas. |
| **Gráfica** | Una sola gráfica de barras con su leyenda. Barras en color de texto y en acento. |
| **Caso propio** | Tarjeta con la foto de perfil y una frase en primera persona. |
| **Comparación** | Dos columnas: antes y después. |
| **Producto** | La foto real del producto, limpia, con su nombre bien escrito. Sin cambiarle la forma, el tamaño ni el empaque. |
| **Cierre** | Etiqueta, titular centrado, raya de acento, píldora con la invitación de la ficha y «Sígueme: @cuenta». |

El carrusel alterna tipos. No lleva tres slides seguidas con el mismo acomodo, salvo los pasos de una lista.

### Visuales

- Un solo visual por slide. Sin collages.
- El visual va anclado abajo, a 150 px del borde. Si la slide no lleva visual, el texto se agranda o se centra: no se deja vacía la mitad de abajo.
- **Dibujos:** de línea, hechos por Claude en SVG, con el grosor de línea igual en todo el carrusel.
- **Logos de herramientas y marcas:** el archivo oficial, bajado del sitio de la marca o de Wikimedia. Nunca dibujados ni generados.
- **Pantallas de apps:** se recrean como tarjetas simples y llevan debajo la leyenda «EJEMPLO ILUSTRATIVO».
- **Capturas reales:** antes de usarlas se difuminan los nombres, las fotos y los datos de otras personas.
- **Tarjetas:** fondo blanco, esquinas de 24 px, borde fino y sombra suave.
- **Fotos:** las de la persona o las de sus productos, las reales. Nunca de fondo completo detrás del texto. No se generan fotos de la persona ni de un producto que no existe.

### Honestidad

- No se inventan cifras, casos, clientes ni resultados. Solo se usan los datos que vienen en el pedido o en la ficha.
- No se afirma que algo es automático o que ya funciona si la persona no lo confirmó.
- No se prometen precios, ahorros, aprobaciones ni resultados garantizados.
- Si falta un dato, se deja un marcador visible: `[CIFRA REAL]`, `[CAPTURA REAL]`, `[EJEMPLO MÍO]`. Un carrusel con marcadores no se convierte a imágenes.
- Una cifra tomada de otro autor o de un estudio se anota en `notas.md` como «por verificar», con su fuente y su fecha.
- Lo que la ficha dice que nunca va, nunca va.

### Cuando se parte del carrusel de otra persona

- Se quita todo lo del autor: su cuenta, su cara, su logo, sus métricas, sus resultados y sus clientes.
- Sus ilustraciones se cambian por dibujos de línea propios. Sus capturas, por tarjetas con «EJEMPLO ILUSTRATIVO».
- Se toma la estructura, no las frases ni las cifras. El texto se copia literal solo si la persona lo pide así.
- Si el original no pedía comentar una palabra, no se inventa ni la palabra ni el recurso.
- Las imágenes con derechos de autor (películas, marcas) se avisan en `notas.md` antes de usarlas.

---

## Parte 4 · El flujo de cada carrusel

### 1. El pedido

1. Claude confirma de qué marca es y revisa que su ficha diga «ESTILO APROBADO». Si no, sigue la Parte 2 y se detiene ahí.
2. Crea la carpeta: `PY nuevo.py carrusel <marca> <palabra>`.
3. Arma `pedido.md` con la persona, en el chat: el modo (de un video suyo, con la estructura de uno que le gustó, o tema nuevo), el cierre, los datos que sí se pueden usar, el material y el texto de cada slide. Si la persona solo da el tema, Claude propone el texto slide por slide.
4. Le enseña el pedido completo y espera su **«sí»** al tema y al texto. Sin ese «sí» no se arma nada. Anota la fecha en el pedido.

El número de slides es el de la ficha, o el que pida el tema si la ficha lo permite. Una vez aprobado, Claude no reescribe el texto.

### 2. La vista previa

1. Lee el pedido. Si le falta algo para armar una slide, lo pregunta antes de empezar.
2. Arma las slides en `preview.html` (ya viene de la plantilla, con las rutas de la marca). Pone en `:root` los valores de la ficha.
3. Corre la revisión: `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra --revisar`
4. Corrige lo que marque y la repite hasta que diga «Revisión limpia».
5. Abre la hoja de contacto (`check/contact.png`), la mira y repasa la lista de abajo.
6. Le enseña a la persona la hoja de contacto y le da la ruta de `preview.html` y de `notas.md`.

La revisión automática avisa de: letras que no cargaron, imágenes que no cargaron, slides que no miden 1080 × 1350, elementos que se salen del lienzo y marcadores sin llenar. Lo demás se revisa mirando.

### 3. Lista de revisión antes de enseñar

- [ ] El número de slides es el del pedido.
- [ ] Los colores, las letras, la foto y el logo son los de ESTA marca.
- [ ] Nada se sale del lienzo ni queda cortado.
- [ ] Nada tapa el encabezado, el numerador ni el paginador.
- [ ] Ninguna línea termina con una palabra sola.
- [ ] Ninguna slide tiene vacía la mitad de abajo.
- [ ] El texto es igual al del pedido, con sus acentos y signos, y los nombres propios bien escritos.
- [ ] No hay ninguna cifra que no venga en el pedido.
- [ ] No queda nada del autor original.
- [ ] Las capturas reales tienen difuminados los datos de otras personas.
- [ ] No quedan marcadores entre corchetes.
- [ ] Todavía no existe ningún `slide-01.png`.

### 4. Correcciones y aprobado

- Cada cambio que pida la persona se anota en `notas.md` del carrusel, con fecha y slide. Claude lo aplica, repite la revisión y enseña otra vez.
- Solo se cambia lo que se pidió. Las demás slides quedan igual.
- Cuando la persona escribe **«aprobado»**, Claude convierte a imágenes: `PY render.py carruseles/<marca>/AAAA-MM-DD-palabra`. Salen `slide-01.png`, `slide-02.png`… de 1080 × 1350. Si la revisión no sale limpia, no se crean.
- Después propone el texto de la publicación con el tono de la marca y espera su aprobación. Lo guarda en `notas.md`.
- Una corrección que aplica a todos los carruseles futuros de la marca se agrega a `marcas/<marca>/correcciones.md`. Claude lee ese archivo antes de cada carrusel de esa marca.

### 5. Lo que Claude nunca hace

- Publicar o programar. Entrega las imágenes y el texto; subirlos es otra tarea y solo con el «aprobado» de la persona.
- Cambiar colores, letras o acomodo de una ficha aprobada.
- Mezclar dos marcas.
- Reescribir el texto que ya se aprobó en el pedido.
- Inventar cifras, casos o recursos.
- Convertir a imágenes antes del «aprobado».

---

## Parte 5 · La plantilla

`plantilla/preview.html` trae la portada, un paso y el cierre, con las piezas fijas en su lugar.

- Cada slide es un `div` con la clase `slide`. Con eso las encuentra `render.py`.
- La palomita azul se agrega al encabezado solo si la ficha dice SÍ.
- Las clases nuevas que haga falta crear usan las mismas variables de `:root`. No se escriben colores sueltos dentro de las slides.
- Un elemento que se sale del lienzo a propósito (una foto a sangrado) lleva el atributo `data-sangra`, para que la revisión no lo marque.
- Las letras se cargan de `marcas/<marca>/fuentes/fuentes.css`, nunca de internet. Si una no carga, el navegador pone otra sin avisar: por eso la revisión lo marca.
- Las imágenes del carrusel (fotos, capturas, logos) se guardan dentro de la carpeta del carrusel o de la marca y se enlazan con ruta relativa.
