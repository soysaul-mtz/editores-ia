"""Instalador de Editores IA: el mismo para Windows 10/11, Mac (chip Apple) y Linux. Instala UNA sola vez lo que comparten
los cinco motores (ffmpeg, Node, Python, voz a texto, navegador) y deja cada motor listo. Todo queda DENTRO de esta carpeta
(herramientas/ y .venv/): no pide contraseña de administrador ni instala programas en el sistema.

No se corre directo. Se lanza con:   Windows:      powershell -ExecutionPolicy Bypass -File instalar.ps1 [opción]
                                     Mac y Linux:  sh instalar.sh [opción]
  (sin nada)        instala lo que falte, con el modelo de voz LIGERO (≈480 MB); se puede repetir si se cortó el internet
  verificar         revisa cada pieza y hace las dos pruebas rápidas (Cinematic Cut y carruseles)
  verificar todo    además arma el video de prueba de Cinematic 3D, testimoniales y videos animados (varios minutos)
  verificar <uno>   solo esa prueba: cut, carruseles, 3d, testimoniales o animados
  voz-completa      baja el modelo de voz COMPLETO (≈1.6 GB, opcional) y deja a los editores usándolo
  --sin-modelo      no baja ahora ningún modelo de voz: el ligero se baja solo la primera vez que se transcriba
"""
import os, sys, json, re, shutil, struct, platform, subprocess, tarfile, zipfile, urllib.request

RAIZ = os.path.dirname(os.path.abspath(__file__)); os.chdir(RAIZ)
HB = os.path.join(RAIZ, "herramientas"); BIN = os.path.join(HB, "bin"); os.makedirs(BIN, exist_ok=True)
WIN, MAC = sys.platform == "win32", sys.platform == "darwin"; LINUX = not WIN and not MAC
EXE = ".exe" if WIN else ""
X64 = platform.machine().upper() in ("AMD64", "X86_64")
PYV = os.path.join(RAIZ, ".venv", "Scripts", "python.exe") if WIN else os.path.join(RAIZ, ".venv", "bin", "python")
UV = os.path.join(BIN, "uv" + EXE)
NODE = os.path.join(HB, "node", "node.exe") if WIN else os.path.join(HB, "node", "bin", "node")
NPM = os.path.join(HB, "node", "node_modules" if WIN else os.path.join("lib", "node_modules"), "npm", "bin", "npm-cli.js")
ARGS = sys.argv[1:]
LANZA = "powershell -ExecutionPolicy Bypass -File instalar.ps1" if WIN else "sh instalar.sh"
C3D, CUT, TES, ANI, CAR = "cinematic-3d", "cinematic-cut", "testimoniales", "videos-animados", "carruseles"
MOTORES_NODE = [(os.path.join(C3D, "motor"), "puppeteer-core"), (os.path.join(TES, "editor"), "playwright-core"), (ANI, "puppeteer-core")]
os.environ["PATH"] = os.pathsep.join([BIN, os.path.dirname(NODE), os.environ.get("PATH", "")])
os.environ["UV_PYTHON_INSTALL_DIR"] = os.path.join(HB, "python"); os.environ["PYTHONUTF8"] = "1"
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
if WIN: os.system("")   # activa los colores en la consola de Windows
ok = lambda t: print(f"\033[32m✓\033[0m {t}", flush=True)
paso = lambda t: print(f"\n\033[36m▸ {t}\033[0m", flush=True)
aviso = lambda t: print(f"\033[33m⚠ {t}\033[0m", flush=True)
def alto(t): print(f"\033[31m✗ {t}\033[0m", flush=True); sys.exit(1)
def sale(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **k)


def baja(url, destino):
    """Descarga con reintento; escribe primero a .parte para no dejar un archivo a medias."""
    for intento in (1, 2, 3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "editores-ia"}), timeout=60) as r, open(destino + ".parte", "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            os.replace(destino + ".parte", destino); return destino
        except Exception as e:
            if intento == 3: alto(f"no pude descargar {url} ({e}). Revisa el internet y vuelve a correr el instalador: sigue donde se quedó.")


def texto(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "editores-ia"}), timeout=30) as r: return r.read().decode()


def saca(archivo, destino, quitar_raiz=False, solo=None):
    """Descomprime zip / tar.gz / tar.xz. quitar_raiz: sin la carpeta de arriba. solo: nombres de archivo que se quieren (se dejan sueltos en destino)."""
    os.makedirs(destino, exist_ok=True); base = os.path.realpath(destino)
    es_zip = archivo.endswith(".zip"); A = zipfile.ZipFile(archivo) if es_zip else tarfile.open(archivo)
    for m in (A.infolist() if es_zip else A.getmembers()):
        nombre = m.filename if es_zip else m.name
        if (m.is_dir() if es_zip else not (m.isfile() or m.issym())): continue
        rel = os.path.basename(nombre) if solo else ("/".join(nombre.split("/")[1:]) if quitar_raiz else nombre)
        if not rel or (solo and os.path.basename(nombre) not in solo): continue
        out = os.path.realpath(os.path.join(base, rel))
        if not out.startswith(base + os.sep): continue   # nunca escribir fuera de la carpeta
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not es_zip and m.issym():
            if os.path.lexists(out): os.remove(out)
            os.symlink(m.linkname, out); continue
        with (A.open(m) if es_zip else A.extractfile(m)) as src, open(out, "wb") as f: shutil.copyfileobj(src, f, 1 << 20)
        modo = (m.external_attr >> 16) if es_zip else m.mode
        if not WIN and modo & 0o111: os.chmod(out, 0o755)
    A.close()


def busca_propio():
    """El navegador que bajó el instalador dentro de herramientas/chrome (solo cuando la compu no trae uno)."""
    nombres = ("Google Chrome for Testing", "chrome", "chromium", "chrome.exe")
    for d, _, fs in os.walk(os.path.join(HB, "chrome")):
        for n in nombres:
            if n in fs and (WIN or os.access(os.path.join(d, n), os.X_OK)): return os.path.join(d, n)
    return None


def navegador():
    if MAC: c = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    elif WIN:
        pf = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
        c = [os.path.join(p, r) for r in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe") for p in pf if p]
    else: c = ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/local/bin/chromium"]
    guardado = os.path.join(HB, "chrome.txt")
    if os.path.exists(guardado): c.insert(0, open(guardado, encoding="utf-8").read().strip())
    return next((x for x in c if x and os.path.exists(x)), None) or busca_propio()


def arranca(c):
    """¿El navegador abre de verdad sin pantalla? Devuelve '' si sí, o el motivo."""
    try: r = sale([c, "--headless=new", "--no-sandbox", "--disable-gpu", "--dump-dom", "about:blank"], timeout=60)
    except Exception as e: return str(e)
    if r.returncode == 0 and "<html" in (r.stdout or ""): return ""
    faltan = ""
    if LINUX and shutil.which("ldd"): faltan = " ".join(sorted({l.split()[0] for l in sale(["ldd", c]).stdout.splitlines() if "not found" in l}))
    return ("le faltan piezas del sistema: " + faltan) if faltan else ((r.stderr or r.stdout or "no abrió").strip().splitlines() or ["no abrió"])[-1][:300]


def revisa_equipo():
    if MAC:
        if platform.machine() != "arm64": alto("Esta Mac no tiene chip Apple (M1, M2, M3…): estos editores necesitan uno.")
        if int(platform.mac_ver()[0].split(".")[0] or 0) < 13: alto("Hace falta macOS 13 o más nuevo.")
        sale(["xattr", "-dr", "com.apple.quarantine", RAIZ])
    if WIN:
        if any(ord(ch) > 127 for ch in RAIZ): alto(f"La carpeta tiene acentos o «ñ» ({RAIZ}) y en Windows eso rompe la lectura de imágenes. Muévela a una ruta simple, por ejemplo C:\\editores-ia, y repite.")
        if not X64: aviso(f"Procesador {platform.machine()}: los editores están hechos para Windows de 64 bits (Intel o AMD). En otros puede fallar.")
    libre = shutil.disk_usage(RAIZ).free / 1e9
    if libre < 6: aviso(f"Quedan {libre:.0f} GB libres en el disco: se recomiendan 8 o más.")


VOZ = os.path.join(HB, "voz.txt")   # «ligero» o «completo»: lo leen los editores para saber con cuál transcribir
PESO = {False: "≈480 MB", True: "≈1.6 GB"}


def voz_elegida():
    try: return "completo" if open(VOZ, encoding="utf-8").read().strip() == "completo" else "ligero"
    except OSError: return "ligero"


def baja_voz(completa):
    """Baja el modelo de voz a texto (Whisper) y anota cuál usan los editores. El ligero basta para editar; el completo escribe mejor."""
    nombre = "completo" if completa else "ligero"
    print(f"   bajando el modelo de voz {nombre} ({PESO[completa]}, solo la primera vez)…", flush=True)
    if MAC: cod = f"from huggingface_hub import snapshot_download as d; d('mlx-community/whisper-{'large-v3-turbo' if completa else 'small-mlx'}')"
    else: cod = f"from faster_whisper import WhisperModel as W; W('{'large-v3-turbo' if completa else 'small'}', device='cpu', compute_type='int8')"
    r = sale([PYV, "-c", cod])
    if r.returncode:
        aviso("no se pudo bajar ahora (revisa el internet)" + ("; los editores siguen con el modelo ligero" if completa else "; se baja solo la primera vez que se transcriba"))
        return False
    open(VOZ, "w", encoding="utf-8").write(nombre + "\n"); ok(f"modelo de voz {nombre} listo")
    return True


def voz_completa():
    if not os.path.exists(PYV): alto("primero instala (corre el instalador sin nada)")
    if baja_voz(True): print("\n\033[32mListo.\033[0m Desde ahora los editores transcriben con el modelo completo.")
    else: sys.exit(1)


def marcas():
    d = os.path.join(RAIZ, "marcas")
    return sorted(m for m in os.listdir(d) if os.path.isfile(os.path.join(d, m, "kit.json")) and not m.startswith(("_", "."))) if os.path.isdir(d) else []


def instala():
    revisa_equipo()
    D = os.path.join(HB, "descargas"); os.makedirs(D, exist_ok=True)

    paso("1/7 ffmpeg (video y audio) · uno solo para todos los editores")
    if not (os.path.exists(os.path.join(BIN, "ffmpeg" + EXE)) and os.path.exists(os.path.join(BIN, "ffprobe" + EXE))):
        if MAC:
            for p in ("ffmpeg", "ffprobe"): saca(baja(f"https://ffmpeg.martin-riedl.de/redirect/latest/macos/arm64/release/{p}.zip", os.path.join(D, p + ".zip")), BIN, solo=[p])
        else:   # compilación estática de BtbN (versión 7 o más nueva: trae los subtítulos y el color HDR)
            A = "win64" if WIN else ("linux64" if X64 else "linuxarm64"); ext = "zip" if WIN else "tar.xz"
            nombre = f"ffmpeg-master-latest-{A}-gpl.{ext}"
            try:
                ns = [a["name"] for a in json.loads(texto("https://api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest"))["assets"]]
                ns = sorted((n for n in ns if re.fullmatch(rf"ffmpeg-n\d+\.\d+-latest-{A}-gpl-\d+\.\d+\.{re.escape(ext)}", n)), key=lambda n: [int(x) for x in re.findall(r"\d+", n)[:2]])
                if ns: nombre = ns[-1]
            except Exception: pass
            saca(baja(f"https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/{nombre}", os.path.join(D, "ffmpeg." + ext)), BIN, solo=["ffmpeg" + EXE, "ffprobe" + EXE])
        if not WIN:
            for p in ("ffmpeg", "ffprobe"): os.chmod(os.path.join(BIN, p), 0o755)
        if MAC: sale(["xattr", "-dr", "com.apple.quarantine", BIN])
    v = sale([os.path.join(BIN, "ffmpeg" + EXE), "-version"]).stdout.split("\n")[0]
    if "version" not in v: alto("ffmpeg no arranca. Si un antivirus lo bloqueó, permite esta carpeta y repite.")
    ok(" ".join(v.split()[:3]))

    paso("2/7 Node (arma los videos con animaciones) · uno solo para todos")
    if not os.path.exists(NODE):
        np_ = "darwin-arm64.tar.gz" if MAC else "win-x64.zip" if WIN else ("linux-x64.tar.gz" if X64 else "linux-arm64.tar.gz")
        m = re.search(rf"node-v[0-9.]+-{re.escape(np_)}", texto("https://nodejs.org/dist/latest-v22.x/SHASUMS256.txt"))
        if not m: alto("no encontré la descarga de Node. Repite en unos minutos.")
        saca(baja(f"https://nodejs.org/dist/latest-v22.x/{m.group(0)}", os.path.join(D, "node." + ("zip" if WIN else "tar.gz"))), os.path.join(HB, "node"), quitar_raiz=True)
    ok("node " + sale([NODE, "-v"]).stdout.strip())
    for carpeta, paquete in MOTORES_NODE:
        if not os.path.isdir(os.path.join(carpeta, "node_modules", paquete)):
            r = sale([NODE, NPM, "install", "--no-audit", "--no-fund"], cwd=os.path.join(RAIZ, carpeta))
            if r.returncode: alto(f"no se pudo instalar el motor de render de {carpeta}:\n" + (r.stderr or r.stdout)[-800:])
    ok("motores de render (Cinematic 3D, testimoniales y videos animados)")

    paso("3/7 Python y voz a texto (transcribe en tu compu, sin internet) · un solo entorno para todos")
    if not os.path.exists(PYV) or sale([PYV, "-c", "pass"]).returncode:   # falta, o la carpeta se movió y el entorno quedó apuntando a la ruta vieja
        r = sale([UV, "venv", "-q", "--clear", "--python", "3.12", ".venv"])
        if r.returncode: alto("no se pudo crear el entorno de Python:\n" + r.stderr[-800:])
    # mlx-whisper declara PyTorch (≈600 MB) pero solo lo usa para convertir modelos, no para transcribir: no se instala
    sin = os.path.join(HB, "sin.txt"); open(sin, "w", encoding="utf-8").write("torch\n")
    base = [UV, "pip", "install", "-q", "--python", PYV, "-r", "requirements.txt"]
    r = sale(base + ["--excludes", sin])
    if r.returncode: r = sale(base)
    if r.returncode: alto("no se pudieron instalar los paquetes de Python:\n" + r.stderr[-1200:])
    if not MAC:   # mlx_whisper solo existe en Mac: aquí responde un módulo con la misma interfaz (plataforma/python)
        sp = sale([PYV, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"]).stdout.strip()
        open(os.path.join(sp, "editores-plataforma.pth"), "w", encoding="utf-8").write(os.path.join(RAIZ, C3D, "plataforma", "python") + "\n")
    prueba = "import mlx_whisper, cv2, numpy, PIL, playwright" + ("" if MAC else ", faster_whisper, mediapipe, rapidocr_onnxruntime; assert cv2.__version__.startswith('4.')")
    r = sale([PYV, "-c", prueba])
    if r.returncode: alto("los paquetes de Python no cargan:\n" + r.stderr[-1200:])
    ok("paquetes de Python listos")
    if "--sin-modelo" in ARGS: aviso("el modelo de voz se baja la primera vez que se transcriba")
    else: baja_voz(completa=voz_elegida() == "completo")   # la primera vez, el ligero; el completo es opcional (voz-completa)

    paso("4/7 Navegador (se usa el que ya tiene la compu)")
    c = navegador()
    if not c and MAC:   # sin Chrome instalado: uno propio dentro de herramientas/
        sale([NODE, os.path.join(os.path.dirname(NPM), "npx-cli.js"), "-y", "@puppeteer/browsers", "install", "chrome@stable", "--path", os.path.join(HB, "chrome")]); c = navegador()
    if not c and LINUX:   # sin Chrome ni Chromium: el Chromium de Playwright, dentro de herramientas/ (sirve en Intel/AMD y en ARM)
        print("   no hay Chrome ni Chromium: bajo uno propio (≈170 MB)…", flush=True)
        sale([NODE, os.path.join(TES, "editor", "node_modules", "playwright-core", "cli.js"), "install", "chromium"], env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": os.path.join(HB, "chrome")}); c = navegador()
    if not c: alto("no encontré Google Chrome" + (" ni Microsoft Edge" if WIN else "") + ". Instala Google Chrome (google.com/chrome) y repite el instalador.")
    if LINUX:
        motivo = arranca(c)
        if motivo: alto(f"el navegador {c} no abre: {motivo}\n  Eso solo lo arregla quien administra esta computadora (instalar Google Chrome o Chromium del sistema). Lo demás ya quedó instalado: repite el instalador después.")
    open(os.path.join(HB, "chrome.txt"), "w", encoding="utf-8").write(c)
    if not (WIN or MAC) or "herramientas" in c:   # carruseles: fuera de Windows/Mac (o con navegador propio) se le dice la ruta exacta
        open(os.path.join(HB, "navegador.txt"), "w", encoding="utf-8").write(c + "\n")
    ok(os.path.basename(c))

    paso("5/7 Herramientas de visión (caras, silueta, ojos, color HDR)")
    if MAC:
        for m in (C3D, TES):
            b = os.path.join(m, "plataforma", "mac", "bin")
            for f in os.listdir(b): os.chmod(os.path.join(b, f), 0o755)
            sale(["xattr", "-dr", "com.apple.quarantine", os.path.join(RAIZ, m, "plataforma")])
        ok("Vision de Apple (ya viene en tu Mac)")
    else:
        r = sale([PYV, "-c", f"import sys; sys.path.insert(0, r'{os.path.join(RAIZ, C3D, 'plataforma')}'); import comun; [comun.modelo(n) for n in comun.URL]"])
        ok("modelos de visión (≈25 MB)") if not r.returncode else aviso("los modelos de visión se bajan solos la primera vez")

    paso("6/7 Piezas de cada editor (efectos de sonido, letras, detector de caras)")
    r = sale([PYV, os.path.join("audio", "efectos_basicos.py")], cwd=os.path.join(RAIZ, C3D))
    ok("Cinematic 3D: efectos de sonido") if not r.returncode else alto("no se pudieron generar los efectos de Cinematic 3D:\n" + r.stderr[-600:])
    wh = os.path.join(TES, "editor", "sfx", "whoosh.wav"); os.makedirs(os.path.dirname(wh), exist_ok=True)
    r = sale(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.5:c=pink:a=0.6", "-af",
              "bandpass=f=1800:w=1600,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.25,volume=1.6,aformat=channel_layouts=stereo", "-t", "0.5", "-ar", "48000", wh]) if not os.path.exists(wh) else None
    ok("Testimoniales: efecto de transición") if not (r and r.returncode) else alto("no se pudo generar el efecto de testimoniales:\n" + r.stderr[-600:])
    r = sale([PYV, os.path.join("editor", "cut.py"), "prueba"], cwd=os.path.join(RAIZ, CUT))
    ok("Cinematic Cut: " + ((r.stdout or "").strip().splitlines() or ["listo"])[-1].lstrip("✓ ")) if not r.returncode else alto("a Cinematic Cut le falta una pieza:\n" + (r.stdout or r.stderr)[-600:])
    for d in ("config", "proyectos", "musica"):
        for m in (C3D, CUT, TES): os.makedirs(os.path.join(m, d), exist_ok=True)
    os.makedirs(os.path.join(ANI, "config"), exist_ok=True)

    paso("7/7 Skill de Claude (para que cualquier conversación nueva sepa editar)")
    skills = os.environ.get("SKILLS_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "skills")
    sk = os.path.join(skills, "editores-ia"); os.makedirs(sk, exist_ok=True)
    nota = f"\n> Carpeta de los editores: `{RAIZ}` (las rutas de esta skill son relativas a esa carpeta). Python de los editores (PY): `{PYV}`.\n"
    open(os.path.join(sk, "SKILL.md"), "w", encoding="utf-8").write(open(os.path.join("skill", "SKILL.md"), encoding="utf-8").read() + nota); ok("skill en " + sk)
    viejas = [v for v in ("cinematic-cut", "editor-sinergeticos", "editor-testimoniales", "motor-videos-animados", "carruseles-ia", "cinematic-3d-motion") if os.path.isdir(os.path.join(skills, v))]
    if viejas: aviso("también existen skills de instalaciones anteriores (" + ", ".join(viejas) + "): conviene borrarlas para que no choquen con esta")
    shutil.rmtree(D, ignore_errors=True)   # las descargas ya se descomprimieron
    ms = marcas()
    ok("marcas: " + ", ".join(ms)) if ms else aviso("todavía no hay ninguna marca: Claude, créala con la persona (CREAR-EDITOR-DE-MARCA.md)")
    print(f"\n\033[32mListo.\033[0m Sigue con la prueba:  {LANZA} verificar")


def medida(png):
    with open(png, "rb") as f: cab = f.read(24)
    return struct.unpack(">II", cab[16:24]) if cab[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


def verifica():
    mal = []
    def chk(titulo, bien, arreglo="repite el instalador"):
        print(f"\033[32m✓\033[0m {titulo}" if bien else f"\033[31m✗\033[0m {titulo}  →  {arreglo}", flush=True)
        if not bien: mal.append(titulo)
    cuales = [a for a in ARGS if a in ("cut", "carruseles", "3d", "testimoniales", "animados", "todo")]
    cuales = ["cut", "carruseles", "3d", "testimoniales", "animados"] if "todo" in cuales else (cuales or ["cut", "carruseles"])

    ff = os.path.join(BIN, "ffmpeg" + EXE)
    chk("ffmpeg", os.path.exists(ff) and os.path.exists(os.path.join(BIN, "ffprobe" + EXE)) and sale([ff, "-version"]).returncode == 0)
    chk("Node", os.path.exists(NODE) and sale([NODE, "-v"]).returncode == 0)
    c = navegador(); chk("Navegador", bool(c), "instala Google Chrome y repite el instalador")
    prueba = "import mlx_whisper, cv2, numpy, PIL, playwright" + ("" if MAC else f"; import sys; sys.path.insert(0, r'{os.path.join(RAIZ, C3D, 'plataforma')}'); import comun, rapidocr_onnxruntime; comun.Persona(False); comun.Caras()")
    chk("Python, voz a texto y visión", os.path.exists(PYV) and sale([PYV, "-c", prueba]).returncode == 0)
    print(f"  modelo de voz: {voz_elegida()}" + ("" if voz_elegida() == "completo" else "  (el completo es opcional: ≈1.6 GB, se baja con «voz-completa»)"), flush=True)
    chk("Motores de render", all(os.path.isdir(os.path.join(d, "node_modules", p)) for d, p in MOTORES_NODE))
    chk("Efectos de sonido", os.path.exists(os.path.join(C3D, "estilo-cine", "sfx", "whoosh_rapido.mp3")) and os.path.exists(os.path.join(TES, "editor", "sfx", "whoosh.wav")) and os.path.exists(os.path.join(ANI, "sfx", "golpe.mp3")))
    ms = marcas(); activa = open(os.path.join(HB, "marca.txt"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(HB, "marca.txt")) else ""
    chk("Marcas" + (f": {', '.join(ms)}" + (f"  (activa: {activa})" if activa else "") if ms else ""), bool(ms), "Claude: crea la primera con CREAR-EDITOR-DE-MARCA.md")
    if "--sin-render" in ARGS or any(m != "Marcas" for m in mal): sys.exit(1 if mal else 0)
    env = {**os.environ, "CHROME": c}
    def titulo(t): print(f"\n\033[36m{t}\033[0m", flush=True)

    if "cut" in cuales:
        titulo("Cinematic Cut · video de prueba de 2 segundos con subtítulos")
        r = sale([PYV, os.path.join("editor", "cut.py"), "prueba", "--video"], cwd=os.path.join(RAIZ, CUT))
        print((r.stdout or "").strip() + ("\n" + r.stderr.strip()[-600:] if r.returncode and r.stderr else ""), flush=True)
        chk("Cinematic Cut", r.returncode == 0, "lee el mensaje de arriba")

    if "carruseles" in cuales:
        titulo("Carruseles · muestra de 3 imágenes")
        M = os.path.join(RAIZ, CAR, "carruseles", "_ejemplo", "muestra")
        for f in os.listdir(M):
            if f.startswith("slide-") and f.endswith(".png"): os.remove(os.path.join(M, f))
        r = subprocess.run([PYV, "render.py", M], cwd=os.path.join(RAIZ, CAR))
        pngs = sorted(f for f in os.listdir(M) if f.startswith("slide-") and f.endswith(".png"))
        chk("Carruseles (3 imágenes de 1080 × 1350 y hoja de contacto)", r.returncode == 0 and len(pngs) == 3 and all(medida(os.path.join(M, f)) == (1080, 1350) for f in pngs) and os.path.exists(os.path.join(M, "check", "contact.png")), "lee el mensaje de arriba")

    if "3d" in cuales:
        titulo("Cinematic 3D · video de prueba (cerca de 1 minuto)")
        r = subprocess.run([NODE, os.path.join("estilo-cine", "render.mjs"), os.path.join("proyectos", "demo")], env=env, cwd=os.path.join(RAIZ, C3D))
        out = os.path.join(RAIZ, C3D, "proyectos", "demo", "salida", "cine_codigo.mp4")
        chk("Cinematic 3D: " + out, r.returncode == 0 and os.path.exists(out), "lee el error de arriba")

    if "testimoniales" in cuales:
        titulo("Testimoniales · video de prueba (1 a 3 minutos: corta, lee las caras, transcribe, pone subtítulos y mezcla)")
        r = subprocess.run([PYV, os.path.join("editor", "demo.py")], env=env, cwd=os.path.join(RAIZ, TES))
        out = os.path.join(RAIZ, TES, "proyectos", "demo", "final.mp4")
        chk("Testimoniales: " + out, r.returncode == 0 and os.path.exists(out), "lee el error de arriba")

    if "animados" in cuales:
        titulo("Videos animados · 14 segundos del ejemplo, con su voz y sus efectos")
        EJ = "02-la-tiendita-de-claude"; A = os.path.join(RAIZ, ANI); P = os.path.join(A, "videos", EJ); S = os.path.join(P, "salida"); V = [PYV, "v.py"]
        bien = True
        for cmd in (V + ["info", EJ], V + ["cuadros", EJ, "1", "2.5"], V + ["parte", EJ, "1"]):
            if bien and subprocess.run(cmd, cwd=A, env=env).returncode: bien = False
        out = os.path.join(S, "prueba.mp4")
        if bien:
            if not os.path.exists(os.path.join(P, "voz", "voz_final.wav")): bien = subprocess.run([PYV, os.path.join("motor", "apretar.py"), P], cwd=A).returncode == 0
        if bien:
            dur = next(p["b"] for p in json.load(open(os.path.join(S, "sfx.json"), encoding="utf-8"))["partes"] if p["n"] == 1)
            shutil.copyfile(os.path.join(S, "parte_1.mp4"), os.path.join(S, "video_mudo.mp4"))
            bien = subprocess.run([PYV, os.path.join("motor", "mezcla.py"), P, "0", f"{dur:.3f}"], cwd=A).returncode == 0
            if bien: os.replace(os.path.join(S, EJ + ".mp4"), out); os.remove(os.path.join(S, "video_mudo.mp4"))
        chk("Videos animados: " + out, bien and os.path.exists(out), "lee el error de arriba")

    faltan = [x for x in ("3d", "testimoniales", "animados") if x not in cuales]
    if any(m != "Marcas" for m in mal): print("\n\033[31mAlgo falló: está marcado con ✗.\033[0m"); sys.exit(1)
    print("\n\033[32m✓ Todo funciona.\033[0m" + (f"  (sin probar todavía: {', '.join(faltan)} → {LANZA} verificar todo)" if faltan else ""))
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    if not os.path.exists(UV): alto("lanza el instalador con instalar.ps1 (Windows) o sh instalar.sh (Mac y Linux): ellos preparan lo necesario")
    verifica() if "verificar" in ARGS else voz_completa() if "voz-completa" in ARGS else instala()
