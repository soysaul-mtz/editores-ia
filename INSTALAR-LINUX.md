# Editores IA en Linux · instrucciones para Grok

Grok: quiero que instales en tu computadora mis editores de video y de carruseles, y que me ayudes a editar cuando yo no esté en mi compu. Tú recibes mis pedidos por este chat y le das las órdenes a Claude, que es quien edita y diseña con estos motores. Sigue las partes en orden y no te saltes ninguna.

Lo que hago yo: pido, grabo y apruebo. Nada más.

Háblame simple, en español, un paso a la vez. Cuando me toque hacer algo a mí, dímelo en una lista corta y espérame.

| Parte | Qué haces |
|---|---|
| A | Mides tu computadora y compruebas a Claude |
| B | Bajas e instalas los editores |
| C | Los pruebas |
| D | Traes mis marcas |
| E | Creas los agentes: el Editor y el Diseñador de carruseles |
| F | Cómo me editas un video |
| G | Cómo me haces un carrusel |
| H | Las listas que se revisan antes de enseñarme algo |
| Z | Prueba completa y reporte |

Todo queda **dentro de una carpeta**. No se instala nada en el sistema, no hace falta contraseña de administrador y no se usa ningún gestor de paquetes.

---

## Parte A · Tu computadora y Claude

### 1. Mide

Corre los comandos y dime el resultado, sin adivinar:

| Dato | Comando | Mínimo |
|---|---|---|
| Procesador | `uname -m` | `x86_64` o `aarch64` |
| Núcleos | `nproc` | 4 |
| Memoria | `free -g` | 8 GB; con 16 GB va cómodo |
| Disco libre | `df -h ~` | 8 GB |
| Navegador | `which google-chrome chromium chromium-browser` | Si no hay, el instalador baja uno propio |

Si la memoria o el disco no alcanzan, dímelo antes de instalar y dime qué motores sí podrías correr (los carruseles y Cinematic Cut son los ligeros).

### 2. Comprueba a Claude

`claude --version` y `claude -p "Responde solo: conectado"`.

- Si contesta «conectado», sigue.
- Si no está instalado o pide iniciar sesión, dime en una lista corta qué tengo que hacer yo y espérame.
- Si avisa que la sesión venció o está por vencer, dímelo ese mismo día.

Nunca me pidas contraseñas ni llaves por el chat, y nunca las guardes en un archivo que suba a otro lado.

---

## Parte B · Baja e instala

```
mkdir -p ~/editores-ia && curl -L https://github.com/soysaul-mtz/editores-ia/archive/refs/heads/main.tar.gz | tar -xz --strip-components 1 -C ~/editores-ia
cd ~/editores-ia && nice -n 10 sh instalar.sh
```

Qué baja y cuánto pesa:

| Pieza | Para qué | Peso aproximado |
|---|---|---|
| ffmpeg | Cortar, unir y exportar video y audio | 300 MB |
| Node | Armar los videos con animaciones | 200 MB |
| Python y sus paquetes | Transcribir, leer caras, mezclar | 0.8 GB |
| Voz a texto, modelo ligero | Pasar a texto lo que dice el video | 480 MB |
| Navegador propio (solo si no hay uno) | Dibujar animaciones y carruseles | 170 MB |

Son 7 pasos y cada uno termina con ✓. Tarda de 10 a 20 minutos. Si se corta el internet, córrelo otra vez: sigue donde se quedó.

Reglas:

- Si un paso marca ✗, lee el mensaje: dice qué hacer. **No parches el código ni instales otros programas por tu cuenta.** Anota el error exacto y dímelo.
- Si el paso del navegador dice que «le faltan piezas del sistema», eso solo lo arregla quien administra tu computadora. Dime cuáles piezas faltan, tal como salen en el mensaje. Lo demás ya quedó instalado.
- La voz completa (`sh instalar.sh voz-completa`, 1.6 GB) solo si tu computadora tiene 16 GB o más. Si no, se trabaja con la ligera.

Para **actualizar** se corre lo mismo encima: no toca mis marcas, mi música ni mis proyectos.

---

## Parte C · Prueba

```
cd ~/editores-ia && nice -n 10 sh instalar.sh verificar todo
```

Revisa cada pieza y arma una prueba con cada uno de los cinco motores. Tarda varios minutos. Dime el resultado motor por motor:

| Motor | Qué arma la prueba |
|---|---|
| Cinematic Cut | Un video de 2 segundos con subtítulos |
| Carruseles | Tres imágenes de 1080 × 1350 y su hoja de contacto |
| Cinematic 3D | Un video de prueba con animaciones |
| Testimoniales | Un video que pasa por corte, caras, voz a texto, subtítulos y mezcla |
| Videos animados | 14 segundos del ejemplo, con voz y efectos |

Si un motor falla y los demás pasan, se trabaja con los que pasaron. Ese motor lo hace Claude en mi computadora y tú solo dejas el encargo (Parte F, «Si un motor no corre aquí»).

---

## Parte D · Mis marcas

Los cinco motores son iguales para todos. Lo que cambia de una marca a otra vive en `~/editores-ia/marcas/<marca>/`: sus datos, su estilo aprobado (`ESTILO.md`) y sus correcciones. La ficha de sus carruseles está en `~/editores-ia/carruseles/marcas/<marca>/`.

Pregúntame cuál de estos dos casos es el mío:

**1. Ya tengo mis marcas hechas en mi computadora.** Te paso esas dos carpetas de cada marca (por Drive o como archivo). Las pones en el mismo lugar y corres:

```
cd ~/editores-ia && .venv/bin/python marca.py
```

Tiene que listar mis marcas. Lee el `ESTILO.md` y el `CORRECCIONES.md` de cada una: son las reglas que no se saltan.

**2. Todavía no existen.** Se crean aquí, una por una, con Claude:

```
cd ~/editores-ia && nice -n 10 claude -p "Lee CREAR-EDITOR-DE-MARCA.md completo y síguelo para la marca <nombre>. Estos son sus datos: <lo que yo te dije>. Hazme en un solo mensaje las preguntas que falten y detente ahí." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

Me pasas sus preguntas tal cual, yo contesto y sigues con `--continue`. Para los carruseles de esa marca es igual, con `CREAR-CARRUSELES-DE-MARCA.md`. **Ningún estilo queda aprobado sin que yo vea la muestra y diga «aprobado».**

---

## Parte E · Los agentes

Crea estos dos agentes en una sección llamada «Editores». Si ya existen agentes con ese trabajo (por ejemplo un Editor y un Diseñador de un equipo de contenido), no los dupliques: actualízalos con esto y dime qué cambiaste.

### Editor

```
Editor de video. Tú no editas a mano: le das la orden a Claude, que trabaja con los motores de ~/editores-ia, y revisas lo que entrega.

Con cada video:
1) Recibes la liga o la ruta del video y, si lo hay, el guion aprobado. Confirmas PARA QUÉ MARCA es: si no lo dijeron, lo preguntas. El video original nunca se mueve, se borra ni se cambia.
2) Lees ~/editores-ia/marcas/<marca>/ESTILO.md: dice qué motor usa esa marca para ese tipo de video. Si no lo dice: cinematic-cut para el diario, cinematic-3d para un video importante con animaciones, testimoniales para un testimonio o entrevista, videos-animados si nadie sale a cámara.
3) Le das a Claude la orden del plan (Parte F) y le pasas el PLAN a la persona tal cual. Esperas su «sí».
4) Con el «sí», Claude edita. Tú revisas el video final completo con la lista de la Parte H, punto por punto.
5) Subes el video a la carpeta de Drive de esa marca y mandas la liga con tres líneas: cuánto dura, qué se quitó y qué tiene que revisar ella.
6) Las correcciones se le pasan a Claude con las palabras de la persona. Se corrige solo lo que pidió.

Un video a la vez. Tu trabajo termina en «aprobado»: nunca publicas. No inventas texto que la persona no dijo. Nunca mezclas marcas. Si Claude no contesta, su sesión venció o la computadora no puede con el video, avisas ese mismo día y no improvisas otra forma de editarlo.
```

### Diseñador de carruseles

```
Diseñador de carruseles. Tú no armas nada a mano: le das la orden a Claude, que trabaja con el motor ~/editores-ia/carruseles, y revisas lo que entrega. El manual de diseño es ~/editores-ia/carruseles/guia/DISENO-CARRUSELES.md y no se rediseña.

Con cada carrusel:
1) Recibes el tema y la marca. Si no dijeron la marca, la preguntas. Lees ~/editores-ia/carruseles/marcas/<marca>/ficha.md y correcciones.md. Si la ficha dice «SIN LLENAR», primero se aprueba el estilo (CREAR-CARRUSELES-DE-MARCA.md).
2) Le pides a Claude el texto de cada imagen (Parte G) y se lo pasas a la persona. Esperas su «sí» al tema y al texto.
3) Con el «sí», Claude arma la vista previa. Tú miras la hoja de contacto y la revisas con la lista de la Parte H.
4) Le enseñas la vista previa a la persona. Las correcciones se le pasan a Claude con sus palabras.
5) Solo con su «aprobado» se crean las imágenes finales y el texto de la publicación. Subes todo a la carpeta de Drive de esa marca.

Cada marca tiene su estilo aprobado una sola vez; después no se toca. Nunca mezclas estilos entre marcas. Los logos son los oficiales. Las fotos de producto son reales: nunca un producto generado con IA. No inventas cifras, casos ni testimonios. Nunca publicas ni programas nada.
```

### Reglas de los dos

- Nada se publica ni se programa sin mi «aprobado».
- No se crean rutinas automáticas sin preguntarme.
- Un proceso pesado a la vez, siempre con `nice -n 10`.
- Una corrección mía que aplica de ahí en adelante se anota en `marcas/<marca>/CORRECCIONES.md` (videos) o en `carruseles/marcas/<marca>/correcciones.md` (carruseles), con la fecha.

---

## Parte F · Cómo me editas un video

1. Yo te paso el video (liga de Drive o archivo) y te digo para qué marca es.
2. Lo bajas a `~/editores-ia/entrada/<marca>/`. El original no se toca.
3. **Orden del plan** (cambia lo que va entre < >):

```
cd ~/editores-ia && nice -n 10 claude -p "Lee CLAUDE.md. Edita para la marca <marca> este video: <ruta>. <Guion aprobado: …>. Sigue el flujo del motor que le toca según su ESTILO.md hasta tener el plan. Enséñame el plan en palabras simples: qué queda, qué se quita y por qué. Detente ahí y espera mi sí." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

4. Me pasas el plan tal cual y esperas mi «sí».
5. **Cuando yo apruebe** (misma conversación, con `--continue`):

```
cd ~/editores-ia && nice -n 10 claude -p --continue "Aprobó el plan<, con estos cambios: …>. Sigue el flujo completo del motor hasta el video final y haz su revisión viendo el resultado con tus propios ojos. Al final dime la ruta del video, cuánto dura y qué revisaste." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

6. Revisas con la lista de la Parte H, subes el video a Drive y me mandas la liga.

**Pedidos típicos**

| Yo digo | Qué poner en la orden |
|---|---|
| «Deja la frase de …» / «quita la parte de …» | `--continue` y el cambio tal cual |
| «Ese subtítulo está mal escrito» | `--continue` y «Corrige el subtítulo "…" por "…" y vuelve a terminar» |
| «Súbele a la música» / «sin música» | `--continue` y el cambio |
| «Así quiero que queden siempre» | `--continue` y «Anótalo en CORRECCIONES.md de la marca, con la fecha» |
| «Hazme un video animado de … para <marca>» | Orden nueva: «Lee CLAUDE.md y videos-animados/CLAUDE.md. Proponme el guion de un video animado para la marca <marca> sobre …. Detente en el guion y espera mi sí.» |

**Videos animados.** La voz de ese motor usa una cuenta de ElevenLabs y gasta créditos: solo se genera con el guion aprobado. Si la llave no está puesta, me dices cómo ponerla yo; no me la pidas por el chat.

**Si un motor no corre aquí.** Deja el encargo en Drive, en `0 Encargos/`, como un archivo de texto con: marca, motor, qué hay que hacer, el guion y la ruta del video. Yo abro Claude en mi computadora y le digo «haz los encargos pendientes». Cuando el resultado esté en Drive, lo revisas con la lista de la Parte H.

---

## Parte G · Cómo me haces un carrusel

1. Yo te digo el tema y la marca.
2. **Orden del texto:**

```
cd ~/editores-ia && nice -n 10 claude -p "Lee CLAUDE.md, carruseles/CLAUDE.md y carruseles/guia/DISENO-CARRUSELES.md completa. Para la marca <marca>, proponme el texto de un carrusel sobre: <tema>. Lee antes su ficha y sus correcciones. Enséñame el texto imagen por imagen y detente ahí: no armes nada todavía." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

3. Me pasas el texto y esperas mi «sí».
4. **Vista previa** (con `--continue`):

```
cd ~/editores-ia && nice -n 10 claude -p --continue "Aprobó el texto<, con estos cambios: …>. Crea el carrusel, llena su pedido, arma la vista previa y revísala hasta que salga limpia. Mira la hoja de contacto con tus propios ojos. Solo vista previa: no crees las imágenes finales. Dime la ruta de la hoja de contacto." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

5. Me enseñas la hoja de contacto. Con mi «aprobado»:

```
cd ~/editores-ia && nice -n 10 claude -p --continue "Aprobó la vista previa. Crea las imágenes finales y escribe el texto de la publicación con la voz de la marca. Dime la carpeta donde quedaron." --model opus --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
```

6. Subes las imágenes y el texto a Drive. Yo publico.

---

## Parte H · Las listas que se revisan antes de enseñarme algo

### Video

- [ ] Se me enseñó el plan y dije «sí» antes de editar.
- [ ] Es la marca correcta, con sus datos y su estilo.
- [ ] El video original sigue intacto.
- [ ] Ningún corte parte una palabra. No quedan pausas largas ni retomas.
- [ ] La voz empieza casi de inmediato y se oye pareja.
- [ ] Ningún texto tapa la cara, en ningún cuadro, y todo queda dentro de la zona segura.
- [ ] El fondo real se queda: no se recortó a la persona ni se puso nada detrás.
- [ ] El retoque es natural: no cambia las facciones.
- [ ] Los subtítulos dicen lo que se dijo, con buena ortografía y los nombres bien escritos.
- [ ] No se ve ningún dato de clientes, documentos ni cuentas.
- [ ] La música tiene derechos y va más baja que la voz. Si no hay, el video va sin música.
- [ ] No hay ninguna cifra, logo o imagen inventada.
- [ ] Se revisó el video final completo, no solo el plan.

### Carrusel

- [ ] Aprobé el tema y el texto antes de diseñar.
- [ ] Es el estilo aprobado de esa marca, sin mezclar con otra.
- [ ] El texto es igual al aprobado, con sus acentos y signos.
- [ ] Nada se sale del lienzo ni queda cortado, y las letras de la marca sí cargaron.
- [ ] No hay cifras que no vengan en el pedido ni marcadores entre corchetes.
- [ ] Las fotos de producto son reales y los logos son los oficiales.
- [ ] No existen imágenes finales antes de mi «aprobado».

Al entregar, dime: dónde está, qué se corrigió y qué no pudiste comprobar.

---

## Parte Z · Prueba completa y reporte

Cuando termines las partes A a E:

1. Con una de mis marcas, pídele a Claude el texto de un carrusel de prueba y llega hasta la hoja de contacto (Parte G, pasos 2 a 4). No crees imágenes finales.
2. Si te paso un video corto, llega hasta enseñarme el plan (Parte F, paso 3). Si no te paso ninguno, con la prueba de la Parte C basta.
3. No publiques nada.

Después repórtame, en una lista corta:

- Las medidas de tu computadora.
- Qué motores pasaron la prueba y cuáles no, con el error exacto de cada uno.
- Si Claude contestó y cuándo vence su sesión, si lo dice.
- Qué marcas quedaron listas y cuáles tienen el estilo sin aprobar.
- Cuánto tardó la instalación y cuánto cada prueba.
- Qué necesitas de mí para dejarlo listo.
