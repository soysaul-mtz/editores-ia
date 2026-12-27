# Editores IA

Cinco motores para hacer contenido con Claude, en una sola carpeta y con una sola instalación. Tú le pasas un video o le pides una pieza; Claude la hace con el estilo de tu marca y te la enseña antes de entregarla.

Funciona en **Windows 10/11**, **Mac** (chip Apple) y **Linux**. Todo se instala dentro de la carpeta: no pide contraseña de administrador y no necesita Ubuntu, WSL ni ningún otro programa.

## Empieza aquí

**En Windows o Mac**, abre Claude (la app de escritorio, pestaña Code) y pega esto:

```
Lee https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR.md
y sigue sus instrucciones al pie de la letra.
```

**En Grok** (su computadora es Linux), pega esto:

```
Lee https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/INSTALAR-LINUX.md
y sigue sus instrucciones al pie de la letra.
```

Si Grok no puede abrir la liga, abre ese archivo, copia todo y pégaselo.

## Qué trae

| Motor | Qué hace | Cuándo se usa |
|---|---|---|
| **Cinematic Cut** | Quita retomas y silencios, pone subtítulos animados y un retoque de cara muy sutil | Tus videos a cámara de todos los días. Es el ligero: corre en compus modestas |
| **Cinematic 3D** | Texto palabra por palabra, animaciones hechas con código, música bajo la voz y revisión cuadro por cuadro | Un video a cámara importante |
| **Testimoniales** | Elige las mejores partes de una entrevista, corta sin comerse palabras y subtitula sin tapar la cara | Testimonios, entrevistas y anuncios a cámara |
| **Videos animados** | Videos verticales en blanco y negro, dibujados con código, con voz y efectos. Nadie sale a cámara | Cuentas o temas donde no quieres grabarte |
| **Carruseles** | Carruseles de Instagram de 1080 × 1350 con el estilo de tu marca | Convertir una idea o un video en carrusel |

Cinematic 3D es el Editor Sinergéticos de David Iriza.

## Un editor por marca

Los motores son iguales para todos. Lo que hace que tus videos se vean como tuyos es **el editor de tu marca**: una carpeta con tus datos, tu estilo aprobado y tus reglas. Se crea una sola vez, con una muestra que tú ves y apruebas. Si tienes tres marcas, son tres editores.

Para crear el editor de una marca, pega esto en Claude (cambia el nombre):

```
Lee https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/CREAR-EDITOR-DE-MARCA.md
y síguelo al pie de la letra para mi marca: NOMBRE DE LA MARCA.
```

Para dejar listos los carruseles de una marca:

```
Lee https://raw.githubusercontent.com/soysaul-mtz/editores-ia/main/CREAR-CARRUSELES-DE-MARCA.md
y síguelo al pie de la letra para mi marca: NOMBRE DE LA MARCA.
```

Una marca por conversación.

## Cómo se usa ya instalado

Le hablas a Claude normal:

```
Edita este video para [mi marca]: C:\ruta\al\video.mov
Saca las mejores partes de este testimonio para [mi marca]
Hazme un video animado de [mi marca] sobre [tema]
Hazme un carrusel de [mi marca] sobre [tema]
```

Siempre te enseña el plan antes de editar y el resultado antes de entregarlo. Nunca publica nada: tú publicas.

## Qué necesita tu compu

| | Windows | Mac | Linux |
|---|---|---|---|
| Equipo | 64 bits (Intel o AMD) | Chip Apple (M1 o más nuevo) | x86_64 o ARM de 64 bits |
| Sistema | Windows 10 u 11 | macOS 13 o más nuevo | Reciente, con `curl` y `tar` |
| Memoria | 8 GB; mejor 16 GB | 8 GB | 8 GB; mejor 16 GB |
| Disco | 6 GB libres | 6 GB libres | 8 GB libres |
| Navegador | Edge (ya viene) o Chrome | Chrome | Chrome o Chromium; si falta, se baja uno propio |

Con 8 GB de memoria todo funciona, pero los motores con animaciones tardan varias veces más. Un video a la vez y con el navegador cerrado.

## Qué instala

Una sola copia de cada cosa para los cinco motores, todo dentro de la carpeta:

| Pieza | Para qué |
|---|---|
| ffmpeg | Cortar, unir y exportar video y audio |
| Node | Armar los videos con animaciones |
| Python y sus paquetes | Transcribir, leer caras y mezclar el sonido |
| Voz a texto (Whisper), modelo ligero | Pasar a texto lo que dices, en tu compu y sin internet |

Cerca de 2 GB en total. Para quitarlo todo se borra la carpeta: no deja nada en el sistema.

## Lo que no trae

- **Música.** Usa solo canciones que tengas derecho a usar. Sin canciones, el video sale sin música.
- **La voz de los videos animados.** Se hace con una cuenta de ElevenLabs, que es aparte y de paga.
- **Publicación.** Entrega archivos listos; no publica ni programa nada.

## Si algo falla

- **Un paso de la instalación marca ✗:** el mensaje dice qué hacer. Casi siempre es el internet: repite el instalador, sigue donde se quedó.
- **Windows dice que la carpeta tiene acentos o «ñ»:** usa `C:\editores-ia`.
- **El antivirus bloquea `ffmpeg.exe` o `node.exe`:** permite la carpeta de los editores y repite.
- **Va muy lento:** cierra el navegador y edita un video a la vez.
- **El texto sale con errores:** pídele a Claude «baja la voz completa» (1.6 GB).

## Licencia

MIT. Ver `LICENCIA.md`.
