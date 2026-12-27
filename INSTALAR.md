# Instalar Editores IA en Windows o Mac · instrucciones para Claude

Vas a instalar cinco motores de contenido en la compu de una persona que **no es técnica**. Háblale simple («estoy bajando las herramientas, son unos minutos»), avísale antes de cada ventana de permiso («te va a salir una ventana, elige Permitir») y no le pidas que abra la Terminal ni que edite archivos.

Todo se instala **dentro de una sola carpeta**, una sola vez para los cinco motores. No hace falta contraseña de administrador, ni Ubuntu, ni WSL, ni ningún otro programa.

Si la compu es Linux, este no es el archivo: usa `INSTALAR-LINUX.md`.

## 1. Revisa la compu

| | Windows | Mac |
|---|---|---|
| Equipo | 64 bits (Intel o AMD) | Chip Apple: `uname -m` da `arm64` |
| Sistema | Windows 10 u 11 | macOS 13 o más nuevo: `sw_vers -productVersion` |
| Disco | 6 GB libres | 6 GB libres |
| Navegador | Edge (ya viene) o Chrome | Chrome; si falta, el instalador baja uno propio |

Si no cumple (Windows de 32 bits, Mac con Intel), dilo claro y detente.

## 2. Baja la carpeta

Si la persona ya tiene la carpeta (adentro está `instalar.py`), usa esa y salta al paso 3.

**Windows** (PowerShell). Va en `C:\editores-ia`: una ruta sin acentos, «ñ» ni espacios.
```
$d = "C:\editores-ia"; New-Item -ItemType Directory -Force $d | Out-Null
curl.exe -L https://github.com/soysaul-mtz/editores-ia/archive/refs/heads/main.tar.gz -o "$env:TEMP\editores-ia.tar.gz"
tar -xzf "$env:TEMP\editores-ia.tar.gz" --strip-components 1 -C $d
```

**Mac**
```
mkdir -p ~/editores-ia && curl -L https://github.com/soysaul-mtz/editores-ia/archive/refs/heads/main.tar.gz | tar -xz --strip-components 1 -C ~/editores-ia
```

Para **actualizar** se corre lo mismo encima: no toca `marcas/`, la música ni los proyectos. Después repite el paso 3.

## 3. Instala

Desde la carpeta:

- **Windows:** `powershell -ExecutionPolicy Bypass -File instalar.ps1`
- **Mac:** `sh instalar.sh`

Qué baja y cuánto pesa:

| Pieza | Para qué | Peso aproximado |
|---|---|---|
| ffmpeg | Cortar, unir y exportar video y audio | 300 MB en Windows · 160 MB en Mac |
| Node | Armar los videos con animaciones | 190 MB |
| Python y sus paquetes | Transcribir, leer caras, mezclar | 0.9 GB |
| Voz a texto, modelo ligero | Pasar a texto lo que dice el video | 480 MB |

Cerca de 2 GB en total y de 10 a 20 minutos, según el internet. Córrelo **en segundo plano** y avísale a la persona que puede seguir usando su compu, pero que cierre el navegador y los programas pesados. Son 7 pasos y cada uno termina con ✓. Si se corta el internet, córrelo otra vez: sigue donde se quedó. Si un paso marca ✗, lee el mensaje: dice qué hacer.

Si el instalador avisa que hay **skills de instalaciones anteriores** (`cinematic-cut`, `editor-sinergeticos`, `editor-testimoniales`, `motor-videos-animados`, `carruseles-ia`), dile a la persona que esta carpeta las reemplaza y pregúntale si las borras. No borres las carpetas viejas de esos editores sin preguntarle: pueden tener proyectos suyos.

## 4. Prueba

- **Windows:** `powershell -ExecutionPolicy Bypass -File instalar.ps1 verificar`
- **Mac:** `sh instalar.sh verificar`

Revisa cada pieza y hace las dos pruebas rápidas: un video de 2 segundos con subtítulos y un carrusel de 3 imágenes. Cuando diga «Todo funciona», enséñale las dos cosas.

Los otros tres motores se prueban la primera vez que se vayan a usar, uno a la vez, porque cada prueba tarda varios minutos:

| Prueba | Comando al final de `verificar` |
|---|---|
| Cinematic 3D | `3d` |
| Testimoniales | `testimoniales` |
| Videos animados | `animados` |
| Las tres seguidas | `todo` |

## 5. La voz completa (se ofrece, no se impone)

Los editores ya quedaron listos: traen un modelo ligero que pasa la voz a texto. Existe uno más completo que pesa **1.6 GB** y escribe mejor los nombres propios y a quien habla rápido.

- **No la bajes ahora** si la compu tiene 8 GB de memoria o menos: con el ligero se trabaja.
- Ofrécela solo si el texto de sus videos sale con errores repetidos, diciéndole cuánto pesa.
- Si dice que sí: el mismo comando del paso 3 con `voz-completa` al final, en segundo plano.

## 6. Crea el editor de su marca

La instalación no pregunta datos: los motores trabajan con **marcas**. Sigue `CREAR-EDITOR-DE-MARCA.md` con la primera marca de la persona. Si tiene varias, una por conversación.

## 7. Cierra

Dile a la persona, en pocas líneas:

- que ya quedó instalado y dónde está la carpeta;
- cómo se usa: «Edita este video para [su marca]» y la ruta del video, o arrastrarlo al chat;
- que si quiere música, ponga sus canciones en la carpeta `musica` de su marca;
- qué pruebas quedaron sin correr y que se hacen la primera vez que use ese motor.

Para trabajar, lee `CLAUDE.md`.
