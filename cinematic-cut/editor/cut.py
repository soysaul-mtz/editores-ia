"""Cinematic Cut · editor ligero: video de una persona hablando a cámara → corte limpio + filtro de cara tenue + subtítulos
animados + transiciones + doble revisión rápida. Funciona igual en Mac y en Windows (solo Python + ffmpeg, sin Linux).

Uso (desde la carpeta del editor):  Mac: PY editor/cut.py <paso> …   Windows: PY editor\\cut.py <paso> …
  nuevo <video> <nombre>   transcribe el crudo, separa frases, marca retomas / voz de otra persona / errores → proyectos/<nombre>/PLAN.md
                           (la persona lo aprueba; para cambiar algo, en plan.json pon "usar": true/false en la frase)
  cortar <nombre>          corta lo aprobado (bordes ajustados a la voz real, sin silencios largos) y transcribe el corte
  check1 <nombre>          REVISIÓN 1 del corte: palabras perdidas o cortadas, retomas que se colaron, silencios, arranque
  terminar <nombre>        filtro de cara → subtítulos → render (transiciones + música) → REVISIÓN 2 → "Video editado - …mp4"
  check2 <nombre>          REVISIÓN 2 del video final: subtítulos vs lo que se oye, texto sobre la cara, cuadros negros, volumen
  (también sueltos: filtro, subtitulos, render)
"""
import sys, os, json, re, glob, shutil, subprocess, tempfile, difflib, unicodedata, hashlib, wave
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN, MAC = os.name == "nt", sys.platform == "darwin"
HB = os.path.join(os.path.dirname(RAIZ), "herramientas")   # las herramientas son de toda la carpeta de editores (un solo ffmpeg para todos)
os.environ["PATH"] = os.pathsep.join([os.path.join(HB, "bin"), os.path.join(HB, "ffmpeg", "bin"), os.environ.get("PATH", "")])
os.environ.setdefault("PYTHONUTF8", "1")
for _s in (sys.stdout, sys.stderr):   # en Windows la consola no es UTF-8: sin esto, un «✓» o un acento tumba el programa
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
# datos de la persona: los de la marca activa (../marcas/<marca>/kit.json, la elige `marca.py usar`); si no hay marca, config/kit.json
_M = os.path.join(os.path.dirname(RAIZ), "herramientas", "marca.txt")
_K = [os.path.join(os.path.dirname(RAIZ), "marcas", open(_M, encoding="utf-8").read().strip(), "kit.json")] if os.path.exists(_M) else []
_K = next((f for f in _K + [os.path.join(RAIZ, "config", "kit.json")] if os.path.exists(f)), None)
KIT = json.load(open(_K, encoding="utf-8-sig")) if _K else {}
if not WIN:
    try: os.nice(8)   # prioridad baja: la persona sigue usando su compu
    except OSError: pass
BAJA = {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS} if WIN else {}


def sh(cmd, **k): return subprocess.run(cmd, check=True, **BAJA, **k)
def corre(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **BAJA, **k)   # lee la salida siempre como UTF-8
def limpio(n):
    """Nombre de proyecto sin acentos, «ñ» ni espacios: en Windows la lectura de imágenes falla con esas rutas."""
    x = "".join(c for c in unicodedata.normalize("NFD", str(n)) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Za-z0-9_-]+", "-", x).strip("-") or "video"
def proyecto(n): p = os.path.join(RAIZ, "proyectos", limpio(n)); os.makedirs(p, exist_ok=True); return p
def J(P, *f): return os.path.join(P, *f)
def leer(f): return json.load(open(f, encoding="utf-8"))
def guardar(f, d): json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def dur(f): return float(corre(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip() or 0)
EQUIV = {"click": "clic", "okay": "ok", "ia": "ia"}
def norm(t):
    x = re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn"))
    return EQUIV.get(x, x)


def info(f):
    o = json.loads(corre(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,avg_frame_rate,color_transfer:stream_side_data=rotation", "-of", "json", f]).stdout)["streams"][0]
    w, h = o["width"], o["height"]
    if any(abs(int(d.get("rotation", 0))) in (90, 270) for d in o.get("side_data_list", [])): w, h = h, w
    def num(t):
        a, b = (t or "0/1").split("/"); return float(a) / float(b or 1) if float(b or 1) else 0.0
    txt = o.get("r_frame_rate", "30/1"); fps = num(txt); media = num(o.get("avg_frame_rate"))
    if media > 1 and (fps <= 1 or fps > 121 or abs(fps - media) / media > .05):   # un video ya cortado puede traer una velocidad «nominal» falsa (p. ej. 311 cuadros/s): manda la real, redondeada a una estándar
        txt = min(("24000/1001", "24/1", "25/1", "30000/1001", "30/1", "50/1", "60000/1001", "60/1"), key=lambda t: abs(num(t) - media)); fps = num(txt)
    return {"w": w, "h": h, "fps": fps, "fps_txt": txt, "hdr": o.get("color_transfer") in ("arib-std-b67", "smpte2084")}


def audio(f, dst, ss=None, t=None):
    sh(["ffmpeg", "-v", "error", "-y"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", f] + (["-t", str(t)] if t else []) +
       ["-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", dst])
    x = np.frombuffer(wave.open(dst).readframes(10 ** 10), "<i2").astype(np.float32) / 32768
    return x


def energia(x):   # dB cada 10 ms
    n = len(x) // 160 * 160
    return 20 * np.log10(np.sqrt((x[:n].reshape(-1, 160) ** 2).mean(axis=1)) + 1e-9)


# ------------------------------------------------------------------ transcripción (Mac M1–M5: mlx; Windows / Mac Intel: faster-whisper)
_MODELO = None
def voz():
    """«ligero» o «completo»: lo anota el instalador en herramientas/voz.txt. El ligero basta para editar; el completo (1.6 GB) escribe mejor."""
    try: return "completo" if open(os.path.join(HB, "voz.txt"), encoding="utf-8").read().strip() == "completo" else "ligero"
    except OSError: return "ligero"
NOMBRES_BASE = ["Claude", "ChatGPT", "Instagram", "TikTok", "YouTube", "CapCut", "WhatsApp"]
CAMBIA_BASE = {"cloud": "Claude", "claud": "Claude", "clode": "Claude", "cloude": "Claude", "chatgpt": "ChatGPT", "capcat": "CapCut"}


def pista_nombres(frase):
    """Pista con los nombres propios. Probado con el modelo ligero: en Mac (mlx) una lista suelta de nombres lo descarrila y devuelve
    texto sin sentido, así que van dentro de una frase; con faster-whisper (Windows) la lista suelta es la que mejor resultado da."""
    n = list(dict.fromkeys(NOMBRES_BASE + KIT.get("nombres", [])))
    if not frase: return ", ".join(n)
    if KIT.get("idioma", "es") == "es": return "Hola, en este video hablo de " + ", ".join(n[:-1]) + " y " + n[-1] + "."
    return "Hello, in this video I talk about " + ", ".join(n[:-1]) + " and " + n[-1] + "."


def _whisper(wav, frase):
    """Devuelve (palabras, motor). frase: True = pista en forma de frase, False = lista de nombres, None = la que mejor le va al motor."""
    global _MODELO
    idioma = KIT.get("idioma", "es")
    if MAC and os.environ.get("CUT_MOTOR") != "faster":  # mlx solo existe en chips Apple; en Intel no está instalado y se usa faster-whisper
        try:
            import mlx_whisper
            r = mlx_whisper.transcribe(wav, path_or_hf_repo=KIT.get("modelo_mac") or ("mlx-community/whisper-large-v3-turbo" if voz() == "completo" else "mlx-community/whisper-small-mlx"), language=idioma,
                                       word_timestamps=True, condition_on_previous_text=False, initial_prompt=pista_nombres(True if frase is None else frase))
            return [w for w in ({"w": w["word"].strip(), "s": w["start"], "e": w["end"]} for s in r["segments"] for w in s.get("words", [])) if w["w"]]
        except ImportError: pass
    from faster_whisper import WhisperModel
    if _MODELO is None: _MODELO = WhisperModel(os.environ.get("WHISPER_MODELO", KIT.get("modelo") or ("large-v3-turbo" if voz() == "completo" else "small")), device="cpu", compute_type="int8")
    # el wav ya viene en 16 kHz mono: se pasa leído para no depender de PyAV (av 15+ rompe decode_audio de faster-whisper)
    x = np.frombuffer(wave.open(wav).readframes(10 ** 10), "<i2").astype(np.float32) / 32768
    segs, _ = _MODELO.transcribe(x, language=idioma, word_timestamps=True, condition_on_previous_text=False, initial_prompt=pista_nombres(False if frase is None else frase))
    return [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in (s.words or []) if w.word.strip()]


def sin_texto(E, ws):
    """Tramos con voz (≥ 1.5 s seguidos) donde la voz a texto no escribió nada: señal de que se saltó un pedazo."""
    if not len(E): return []
    thr = max(np.percentile(E, 90) - 24, np.percentile(E, 10) + 12); v = E > thr; out, q = [], 0
    while q < len(v):
        if v[q]:
            r, hueco = q, 0
            while r < len(v) and hueco < 50: hueco = 0 if v[r] else hueco + 1; r += 1
            a, b = q / 100, (r - hueco) / 100
            if b - a >= 1.5 and v[q:r].sum() >= 100 and not any(a - .2 <= (w["s"] + w["e"]) / 2 <= b + .2 for w in ws): out.append((round(a, 1), round(b, 1)))
            q = r
        else: q += 1
    return out


def transcribir(wav):
    ws = _whisper(wav, None)
    # red de seguridad: pocas palabras para el tiempo que hay de voz, o un tramo con voz y sin texto → el modelo se perdió: segundo intento con la otra pista
    E = energia(np.frombuffer(wave.open(wav).readframes(10 ** 10), "<i2").astype(np.float32) / 32768)
    con_voz = float((E > max(np.percentile(E, 90) - 24, np.percentile(E, 10) + 12)).sum()) / 100 if len(E) else 0
    if (con_voz > 5 and len(ws) < con_voz * 1.3) or sin_texto(E, ws):
        print("⚠ la voz a texto se saltó una parte: segundo intento…", flush=True)
        es_mlx = MAC and os.environ.get("CUT_MOTOR") != "faster" and "mlx_whisper" in sys.modules
        otro = _whisper(wav, not es_mlx)   # la pista contraria a la que usó
        if (len(sin_texto(E, otro)), -len(otro)) < (len(sin_texto(E, ws)), -len(ws)): ws = otro
        for a, b in sin_texto(E, ws): print(f"⚠ de {a} a {b} s se oye voz pero no hay texto: oye ese momento antes de aprobar el plan" + ("" if voz() == "completo" else " (con la voz completa suele salir bien)"), flush=True)
    return corregir(ws)


def corregir(ws):
    cambia = {**CAMBIA_BASE, **{k.lower(): v for k, v in KIT.get("cambia", {}).items()}}
    for k, w in enumerate(ws):
        b = norm(w["w"])
        if b in cambia and not (k and norm(ws[k - 1]["w"]) in ("google", "amazon", "aws", "microsoft")):
            w["w"] = re.sub(r"[\wáéíóúñü]+", cambia[b], w["w"], count=1)
    return ws


# ------------------------------------------------------------------ 1. nuevo: frases, retomas y plan
ERRORES = ("perdón", "perdon", "otra vez", "repito", "lo repito", "me equivoqué", "no, no", "ok ok", "déjame", "dejame")


def nuevo(video, nombre):
    video = os.path.abspath(os.path.expanduser(video.strip().strip('"')))
    if not os.path.isfile(video): sys.exit(f"✗ no encuentro el video: {video}")
    P = proyecto(nombre); I = info(video)
    print(f"▸ {os.path.basename(video)} · {I['w']}x{I['h']} · {dur(video):.0f} s{' · HDR (se pasa a color normal)' if I['hdr'] else ''}", flush=True)
    x = audio(video, J(P, "crudo.wav")); E = energia(x)
    W = transcribir(J(P, "crudo.wav")); guardar(J(P, "palabras_crudo.json"), W)
    F, cur = [], []
    for k, w in enumerate(W):   # frase = una oración: corta en punto/pregunta o en una pausa > 0.35 s
        cur.append(w)
        nxt = W[k + 1] if k + 1 < len(W) else None
        if not nxt or nxt["s"] - w["e"] > .35 or w["w"][-1:] in ".?!": F.append(cur); cur = []
    F2 = []
    for ws in F:   # si dentro de la oración vuelve a empezar igual («Ya le pagaste… Ya le pagaste…»), se parte ahí
        t = [norm(w["w"]) for w in ws]; k = 3
        while len(t) >= 6 and k <= len(t) - 3:
            if t[k:k + 3] == t[:3]: F2.append(ws[:k]); ws, t, k = ws[k:], t[k:], 3
            else: k += 1
        F2.append(ws)
    def sin_repetir(ws):
        """Retoma dentro de una oración: un pedazo de ≥ 3 palabras que vuelve a aparecer poco después y lo que sigue se parece
        («y los anuncios sirven para convertir esa audiencia en ventas. Y los anuncios sirven para convertir esa audiencia que…»,
        «cómo funciona la IA, cómo funciona la inteligencia artificial»). La 1.ª versión sale aparte como retoma. Una enumeración
        a propósito («si tú quieres emprender…, si tú quieres iniciar…») no se toca porque lo que sigue es distinto."""
        t = [norm(w["w"]) for w in ws]
        for n in range(6, 2, -1):
            for k in range(0, len(t) - 2 * n + 1):
                for m in range(k + n, min(len(t) - n, k + (30 if n >= 4 else 8)) + 1):
                    if t[k:k + n] != t[m:m + n]: continue
                    largo = m - k
                    if difflib.SequenceMatcher(None, t[k:m], t[m:m + largo]).ratio() > .6:
                        return sin_repetir(ws[:k]) + [(ws[k:m], True)] + sin_repetir(ws[m:])
        return [(ws, False)] if ws else []
    F2 = [x for ws in F2 for x in sin_repetir(ws)]
    fr = []
    for ws, rep in F2:
        a, b = ws[0]["s"], ws[-1]["e"]; seg = E[int(a * 100):max(int(a * 100) + 1, int(b * 100))]
        fr.append({"a": round(a, 2), "b": round(b, 2), "texto": " ".join(w["w"] for w in ws), "db": round(float(np.percentile(seg, 90)), 1),
                   "usar": not rep, "motivo": "retoma (lo repite enseguida)" if rep else ""})
    med = float(np.median([f["db"] for f in fr])) if fr else 0
    for i, f in enumerate(fr):
        t = [norm(x) for x in f["texto"].split()]
        if not f["usar"]: continue
        if f["db"] < med - 8: f["usar"], f["motivo"] = False, "voz baja (¿otra persona o fuera de cuadro?)"; continue
        if len(t) <= 4 and any(e in f["texto"].lower() for e in ERRORES): f["usar"], f["motivo"] = False, "pidió repetir / se equivocó"; continue
        if any(e in f["texto"].lower() for e in ERRORES): f["motivo"] = "⚠ se equivocó o pidió repetir: revisa"
        for g in fr[i + 1:i + 5]:   # la misma idea dicha otra vez después → esta es una retoma (se queda la última)
            u = [norm(x) for x in g["texto"].split()]
            if g["a"] - f["b"] > 30 or not u: break
            mismo_inicio = len(t) >= 2 and t[:min(3, len(t))] == u[:min(3, len(t))]
            parecido = difflib.SequenceMatcher(None, t, u[:len(t) + 3]).ratio() > .6
            if mismo_inicio or parecido:
                f["usar"], f["motivo"] = False, f"retoma (la repite en {g['a']:.1f} s)"; break
        if f["usar"] and len(t) <= 2 and not f["texto"].rstrip().endswith((".", "?", "!")): f["motivo"] = f["motivo"] or "⚠ frase muy corta: ¿muletilla?"
    guardar(J(P, "plan.json"), {"video": video, **I, "frases": fr})
    plan_md(P)


def plan_md(P):
    D = leer(J(P, "plan.json")); fr = D["frases"]; usa = [f for f in fr if f["usar"]]
    L = [f"# Plan de corte\n", f"Video: `{os.path.basename(D['video'])}` · quedan **{len(usa)} de {len(fr)} frases** · ≈ {sum(f['b'] - f['a'] for f in usa):.0f} s\n",
         "| # | Tiempo | Va | Lo que dice | Nota |", "|---|---|---|---|---|"]
    for i, f in enumerate(fr):
        L.append(f"| {i} | {f['a']:.1f}–{f['b']:.1f} | {'✓' if f['usar'] else '✗'} | {f['texto'][:110]} | {f['motivo']} |")
    open(J(P, "PLAN.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:2] + [l for l in L[4:] if "✗" in l or "⚠" in l][:60]))
    print(f"\n✓ PLAN.md listo. Enséñaselo a la persona; para cambiar algo edita plan.json (\"usar\": true/false) y corre: cut.py cortar {os.path.basename(P)}")


# ------------------------------------------------------------------ 2. cortar
def cortar(nombre):
    P = proyecto(nombre); D = leer(J(P, "plan.json")); src = D["video"]; usa = [f for f in D["frases"] if f["usar"]]
    if not usa: sys.exit("✗ el plan no tiene frases para usar")
    x = audio(src, J(P, "crudo.wav")) if not os.path.exists(J(P, "crudo.wav")) else np.frombuffer(wave.open(J(P, "crudo.wav")).readframes(10 ** 10), "<i2").astype(np.float32) / 32768
    E = energia(x); thr = max(np.percentile(E, 90) - 24, np.percentile(E, 10) + 12)
    i_ = lambda t: int(max(0, min(len(E) - 1, round(t * 100))))
    segs = []
    for f in usa:   # bordes al sonido real: arranca 0.08 s antes de la voz, cierra 0.12 s después
        a, b = f["a"] - .1, f["b"] + .15
        j = i_(a)
        while j < i_(f["b"]) and E[j] < thr: j += 1
        a = max(f["a"] - .25, j / 100 - .08)
        k = i_(b)
        while k < len(E) - 1 and k - i_(f["b"]) < 40 and E[k] >= thr: k += 1
        while k > j and E[k] < thr: k -= 1
        b = k / 100 + .12
        # silencios internos > 0.35 s se recortan (deja 0.15 s de aire)
        s0, q = a, i_(a)
        while q < i_(b):
            if E[q] < thr:
                r = q
                while r < i_(b) and E[r] < thr: r += 1
                if (r - q) / 100 > .35 and q / 100 - s0 > .2: segs.append([s0, q / 100 + .08]); s0 = r / 100 - .07
                q = r
            else: q += 1
        segs.append([s0, b])
    segs = [s for s in segs if s[1] - s[0] >= .35 or (E[i_(s[0]):i_(s[1]) + 1] >= thr + 2).any()]   # sin tomas fantasma
    m = []
    for s in sorted(segs):
        if m and s[0] <= m[-1][1] + .02: m[-1][1] = max(m[-1][1], s[1])
        else: m.append([round(s[0], 3), round(s[1], 3)])
    guardar(J(P, "cortes.json"), m)
    I = D; vert = I["h"] >= I["w"]; WO, HO = (1080, 1920) if vert else (1920, 1080)
    vf = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if I["hdr"] else "") + \
         f"scale={WO}:{HO}:force_original_aspect_ratio=increase:flags=lanczos,crop={WO}:{HO},setsar=1,fps={I['fps_txt']}"
    tmp = J(P, "_piezas"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    venc = ["-c:v", "h264_videotoolbox", "-b:v", "16M"] if MAC else ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast"]
    print(f"▸ cortando {len(m)} pedazos ({sum(b - a for a, b in m):.1f} s)…", flush=True)
    for k, (a, b) in enumerate(m):   # cada pedazo lee solo su parte del crudo (rápido aunque el crudo sea 4K o muy largo)
        sh(["ffmpeg", "-v", "error", "-y"] + (["-hwaccel", "videotoolbox"] if MAC else []) + ["-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}",
            "-vf", vf, *venc, "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", "-af", "afade=t=in:d=0.012,areverse,afade=t=in:d=0.012,areverse",
            J(tmp, f"{k:03d}.mov")])
    open(J(tmp, "lista.txt"), "w", encoding="utf-8").write("".join(f"file '{k:03d}.mov'\n" for k in range(len(m))))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", J(tmp, "lista.txt"), "-c", "copy", J(P, "corte.mov")])
    shutil.rmtree(tmp, ignore_errors=True)
    W = transcribir_corte(P)
    print(f"✓ corte.mov · {len(m)} pedazos · {dur(J(P, 'corte.mov')):.1f} s · {len(W)} palabras → palabras.json\n  Siguiente: cut.py check1 {nombre}")


def transcribir_corte(P):
    audio(J(P, "corte.mov"), J(P, "corte.wav")); W = transcribir(J(P, "corte.wav")); guardar(J(P, "palabras.json"), W)
    with open(J(P, "palabras.txt"), "w", encoding="utf-8") as fo: fo.write(" ".join(f"{w['w']}@{w['s']:.2f}" for w in W) + "\n")
    return W


def uniones(P):
    t, out = 0.0, []
    for a, b in leer(J(P, "cortes.json"))[:-1]: t += b - a; out.append(round(t, 3))
    return out


# ------------------------------------------------------------------ REVISIÓN 1: el corte
def check1(nombre):
    P = proyecto(nombre); D = leer(J(P, "plan.json")); W = leer(J(P, "palabras.json")); errores, avisos = [], []
    esperado = [norm(x) for f in D["frases"] if f["usar"] for x in f["texto"].split()]; oido = [norm(w["w"]) for w in W]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esperado, oido, autojunk=False).get_opcodes():
        if op in ("delete", "replace") and i2 - i1 <= 4:
            if all(x in oido[max(0, j1 - 6):j2 + 6] for x in esperado[i1:i2]): continue   # está al lado: Whisper solo la acomodó distinto
            t = W[min(j1, len(W) - 1)]["s"] if W else 0
            grave = op == "delete" and any(len(x) > 3 for x in esperado[i1:i2])   # «va», «y», «el» sueltos suelen ser Whisper, no una pérdida
            (errores if grave else avisos).append(f"{t:6.2f} s · se esperaba «{' '.join(esperado[i1:i2])}» y se oye «{' '.join(oido[j1:j2]) or '—'}»")
    vistos = {}
    for k in range(len(oido) - 3):
        g = " ".join(oido[k:k + 4])
        if g in vistos and W[k]["s"] - W[vistos[g]]["s"] < 20: avisos.append(f"{W[k]['s']:6.2f} s · se repite «{g}»: ¿retoma que se coló?")
        vistos[g] = k
    x = np.frombuffer(wave.open(J(P, "corte.wav")).readframes(10 ** 10), "<i2").astype(np.float32) / 32768; E = energia(x)
    thr = max(np.percentile(E, 90) - 26, np.percentile(E, 10) + 10); q = 0
    while q < len(E):
        if E[q] < thr:
            r = q
            while r < len(E) and E[r] < thr: r += 1
            if (r - q) / 100 > .45 and q > 30 and r < len(E) - 30: avisos.append(f"{q / 100:6.2f} s · silencio de {(r - q) / 100:.2f} s")
            q = r
        else: q += 1
    if W and W[0]["s"] > .35: avisos.append(f"  0.00 s · la primera palabra entra a los {W[0]['s']:.2f} s")
    for u in uniones(P):
        corta = [w for w in W if abs(w["e"] - u) < .12 and w["e"] - w["s"] < .07]
        if corta: avisos.append(f"{u:6.2f} s · «{corta[0]['w']}» suena muy corta junto a un corte: ¿palabra cortada?")
    rep = ["REVISIÓN 1 · el corte"] + [f"  ✗ {e}" for e in errores] + [f"  ⚠ {a}" for a in avisos]
    rep.append("  ✓ corte limpio" if not errores and not avisos else ("  → arregla en plan.json y repite cortar" if errores else "  → revisa los ⚠ (oye ese momento); si están bien, sigue"))
    print("\n".join(rep)); open(J(P, "check1.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    if errores: sys.exit(1)


# ------------------------------------------------------------------ filtro de cara (tenue: suaviza piel y difumina ojeras, nunca las borra)
def filtro(nombre):
    import cv2
    P = proyecto(nombre); src = J(P, "corte.mov"); I = info(src); w, h = I["w"], I["h"]
    piel = {"fuerza": .45, "ojeras": .4, **KIT.get("piel", {})}
    F, O = min(float(piel["fuerza"]), .5), min(float(piel["ojeras"]), .5)
    esc = 480 / max(w, h); det = cv2.FaceDetectorYN.create(J(RAIZ, "modelos", "yunet.onnx"), "", (int(w * esc), int(h * esc)), .7, .3, 5)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, **BAJA)
    venc = ["-c:v", "h264_videotoolbox", "-b:v", "16M"] if MAC else ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast"]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", I["fps_txt"], "-i", "-",
                            "-i", src, "-map", "0:v", "-map", "1:a", *venc, "-pix_fmt", "yuv420p", "-c:a", "copy", J(P, "corte_piel.mov")], stdin=subprocess.PIPE, **BAJA)
    n, cara, caras = 0, None, []
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3: break
        im = np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
        if n % 3 == 0:
            _, r = det.detect(cv2.resize(im, (int(w * esc), int(h * esc))))
            if r is not None and len(r): cara = max(r, key=lambda f: f[2] * f[3])[:14] / esc
            else: cara = None
        if n % max(1, round(I["fps"] / 2)) == 0: caras.append([round(n / I["fps"], 2)] + ([int(v) for v in cara[:4]] if cara is not None else []))
        if cara is not None and F > 0: suavizar(im, cara, F, O)
        enc.stdin.write(im.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    guardar(J(P, "caras.json"), caras)
    print(f"✓ filtro de cara tenue (suavizado {F}, ojeras {O}) en {n} cuadros → corte_piel.mov")


def suavizar(im, c, F, O):
    import cv2
    x, y, fw, fh = c[:4]; H, W = im.shape[:2]
    x0, y0, x1, y1 = int(max(0, x - .25 * fw)), int(max(0, y - .3 * fh)), int(min(W, x + 1.25 * fw)), int(min(H, y + 1.15 * fh))
    if x1 - x0 < 40 or y1 - y0 < 40: return
    roi = im[y0:y1, x0:x1]; k = min(1.0, 360 / max(roi.shape[:2]))
    peq = cv2.resize(roi, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    suave = cv2.resize(cv2.bilateralFilter(peq, 0, 28, 5), (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_LINEAR)
    ycc = cv2.cvtColor(roi, cv2.COLOR_BGR2YCrCb)
    m = ((ycc[..., 1] > 133) & (ycc[..., 1] < 178) & (ycc[..., 2] > 77) & (ycc[..., 2] < 135)).astype(np.float32)
    el = np.zeros(m.shape, np.float32)
    cv2.ellipse(el, (int(x + fw / 2 - x0), int(y + fh * .52 - y0)), (int(fw * .62), int(fh * .78)), 0, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m * el, (0, 0), max(2, fw * .04)) * F
    out = roi.astype(np.float32) + (suave.astype(np.float32) - roi.astype(np.float32)) * m[..., None]
    if O > 0 and len(c) >= 8:   # ojeras: la zona bajo cada ojo se acerca un poco al tono de la mejilla
        lab = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
        for ex, ey in ((c[4], c[5]), (c[6], c[7])):
            cx, cy = int(ex - x0), int(ey - y0); bajo = (cx, int(cy + fh * .16)); mej = (cx, int(cy + fh * .34))
            rx, ry = int(fw * .13), int(fh * .055)
            if not (0 <= mej[1] < lab.shape[0] and 0 <= bajo[0] < lab.shape[1]): continue
            mk = np.zeros(lab.shape[:2], np.float32); cv2.ellipse(mk, bajo, (rx, ry), 0, 0, 360, 1, -1); mk = cv2.GaussianBlur(mk, (0, 0), max(2, rx * .45))
            ref = lab[max(0, mej[1] - ry):mej[1] + ry, max(0, cx - rx):cx + rx, 0]; zona = lab[..., 0][mk > .5]
            if ref.size and zona.size: lab[..., 0] += (float(ref.mean()) - float(zona.mean())) * O * .8 * mk * (float(ref.mean()) > float(zona.mean()))
        out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    im[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ subtítulos animados (ASS: aparecen con un "pop" leve)
VACIAS = set("el la los las un una de del a al y o que en con por para se lo le es son su tu mi yo ya muy más pero como si no eso esto este esta todo hay".split())


def subtitulos(nombre):
    P = proyecto(nombre); W = leer(J(P, "palabras.json")); I = info(J(P, "corte.mov")); vert = I["h"] >= I["w"]
    grupos, cur = [], []
    for k, w in enumerate(W):
        cur.append(w); nxt = W[k + 1] if k + 1 < len(W) else None
        corte = not nxt or len(cur) >= 3 or len(" ".join(x["w"] for x in cur + [nxt])) > 18 or w["w"][-1:] in ".,?!" or nxt["s"] - w["e"] > .3
        if corte and nxt and len(cur) > 1 and norm(cur[-1]["w"]) in VACIAS and w["w"][-1:] not in ".,?!" and nxt["s"] - w["e"] <= .3:
            grupos.append(cur[:-1]); cur = [cur[-1]]   # nunca termina en «para», «el», «que»…: esa palabra abre el siguiente
        elif corte: grupos.append(cur); cur = []
    caras = leer(J(P, "caras.json")) if os.path.exists(J(P, "caras.json")) else []
    bajos = [c[2] + c[4] for c in caras if len(c) == 5]
    y = int(min(1440, max(1260, (np.median(bajos) + 280) if bajos else 1340))) if vert else 950
    x = I["w"] // 2; tam = 130 if vert else 92
    claves = {norm(c) for c in KIT.get("claves", [])}
    def ev(t): h_ = int(t // 3600); m_ = int(t % 3600 // 60); s_ = t % 60; return f"{h_}:{m_:02d}:{s_:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {I['w']}", f"PlayResY: {I['h']}", "WrapStyle: 2", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: S,Poppins ExtraBold,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,{7 if vert else 5},3,5,40,40,0,1", "",
         "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for i, g in enumerate(grupos):
        a = g[0]["s"]; b = grupos[i + 1][0]["s"] if i + 1 < len(grupos) else g[-1]["e"] + .4
        b = min(b, g[-1]["e"] + .6); b = max(b, a + .45)
        ws = [re.sub(r"[.,;:]+$", "", w["w"]) for w in g]
        cand = [j for j, t in enumerate(ws) if any(ch.isdigit() for ch in t) or norm(t) in claves]
        cand = cand or [j for j, t in enumerate(ws) if len(norm(t)) >= 7 and norm(t) not in VACIAS]
        txt = " ".join(("{\\c&H001AE1FF&}" + t + "{\\c&H00FFFFFF&}") if cand and j == cand[0] else t for j, t in enumerate(ws))
        L.append(f"Dialogue: 0,{ev(a)},{ev(b)},S,,0,0,0,,{{\\pos({x},{y})\\fad(60,0)\\fscx82\\fscy82\\t(0,110,\\fscx106\\fscy106)\\t(110,190,\\fscx100\\fscy100)}}{txt}")
    open(J(P, "subs.ass"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    guardar(J(P, "subs.json"), {"y": y, "tam": tam, "grupos": [[g[0]["s"], g[-1]["e"], " ".join(w["w"] for w in g)] for g in grupos]})
    print(f"✓ {len(grupos)} subtítulos animados → subs.ass (a la altura {y}, debajo de la cara)")


# ------------------------------------------------------------------ render: transiciones + subtítulos + música + volumen
def musica():
    m = os.path.expanduser(KIT.get("musica") or "musica")   # vacío = la carpeta musica/ del editor; sin canciones, el video sale sin música
    m = m if os.path.isabs(m) else os.path.join(RAIZ, m)
    if os.path.isdir(m):
        cs = sorted(f for f in os.listdir(m) if f.lower().endswith((".mp3", ".wav", ".m4a", ".aac", ".flac")))
        return os.path.join(m, cs[0]) if cs else None
    return m if os.path.exists(m) else None


def render(nombre):
    P = proyecto(nombre); src = "corte_piel.mov" if os.path.exists(J(P, "corte_piel.mov")) else "corte.mov"
    I = info(J(P, src)); D = dur(J(P, src)); U = uniones(P); W, H = I["w"], I["h"]
    cortes = leer(J(P, "cortes.json")); t, tramos = 0.0, []
    for a, b in cortes: tramos.append((t, t + b - a)); t += b - a
    zoom = "+".join(f"between(t,{a:.3f},{b:.3f})" for k, (a, b) in enumerate(tramos) if k % 2 == 1) or "0"
    blur = "+".join(f"between(t,{u - .05:.3f},{u + .07:.3f})" for u in U) or "0"
    fuentes = os.path.relpath(J(RAIZ, "fonts"), P).replace("\\", "/")
    fc = (f"[0:v]split[b][z];[z]scale={int(W * 1.07) // 2 * 2}:{int(H * 1.07) // 2 * 2},crop={W}:{H}[zz];"
          f"[b][zz]overlay=enable='{zoom}'[v1];[v1]gblur=sigma=14:steps=2:enable='{blur}'[v2];"
          f"[v2]subtitles=subs.ass:fontsdir={fuentes},fade=t=in:d=0.12,fade=t=out:st={max(0, D - .35):.3f}:d=0.35[v]")
    mus = musica(); ins = ["-i", src]
    if mus:
        vol = float(KIT.get("volumen_musica", .14))
        ins += ["-stream_loop", "-1", "-i", mus]
        A = (f"[0:a]asplit[voz][llave];[1:a]volume={vol},atrim=0:{D:.3f}[m];[m][llave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];"
             f"[voz][md]amix=inputs=2:normalize=0:duration=first[pre]")
    else:
        A = "[0:a]anull[pre]"
    # volumen en dos pasadas (mide y luego ajusta parejo) + limitador: queda a −14 LUFS sin saturar
    o = corre(["ffmpeg", "-hide_banner", "-nostats", *ins, "-filter_complex", A + ";[pre]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]",
               "-map", "[a]", "-t", f"{D:.3f}", "-f", "null", "-"], cwd=P).stderr
    mj = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
    fc += (f";{A};[pre]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:"
           f"measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true,alimiter=limit=0.84:level=false,"
           f"afade=t=out:st={max(0, D - .5):.3f}:d=0.5[a]")
    open(J(P, "_filtro.txt"), "w", encoding="utf-8").write(fc)
    venc = ["-c:v", "h264_videotoolbox", "-b:v", "14M"] if MAC else ["-c:v", "libx264", "-crf", "19", "-preset", "fast"]
    os.makedirs(J(P, "salida"), exist_ok=True)
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", "_filtro.txt", "-map", "[v]", "-map", "[a]", *venc, "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{D:.3f}", "-movflags", "+faststart", "salida/final.mp4"], cwd=P)
    print(f"✓ salida/final.mp4 · {D:.1f} s · {len(U)} transiciones{' · música: ' + os.path.basename(mus) if mus else ' · sin música'}")


def entregar(P):
    D = leer(J(P, "plan.json")); base = os.path.splitext(os.path.basename(D["video"]))[0]; carpeta = os.path.dirname(D["video"])
    if not os.access(carpeta, os.W_OK): carpeta = J(P, "salida")
    sal = os.path.join(carpeta, f"Video editado - {base}.mp4"); previo = leer(J(P, "entrega.json"))["video"] if os.path.exists(J(P, "entrega.json")) else None
    k = 2
    while os.path.exists(sal) and sal != previo: sal = os.path.join(carpeta, f"Video editado - {base} ({k}).mp4"); k += 1   # nunca encima otro video
    shutil.copyfile(J(P, "salida", "final.mp4"), sal + ".parcial"); os.replace(sal + ".parcial", sal); guardar(J(P, "entrega.json"), {"video": sal})
    return sal


# ------------------------------------------------------------------ REVISIÓN 2: el video final
def check2(nombre):
    import cv2
    P = proyecto(nombre); fin = J(P, "salida", "final.mp4"); S = leer(J(P, "subs.json")); errores, avisos = [], []
    W = transcribir_wav(fin, J(P, "final.wav"))
    sub = [norm(x) for g in S["grupos"] for x in g[2].split()]; oido = [norm(w["w"]) for w in W]
    r = difflib.SequenceMatcher(None, sub, oido, autojunk=False).ratio()
    if r < .93: (errores if r < .85 else avisos).append(f"subtítulos vs lo que se oye: {r * 100:.0f} % iguales")
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sub, oido, autojunk=False).get_opcodes():
        if op != "equal" and max(i2 - i1, j2 - j1) <= 3 and len(avisos) < 12:
            avisos.append(f"subtítulo «{' '.join(sub[i1:i2]) or '—'}» y se oye «{' '.join(oido[j1:j2]) or '—'}» (cerca de {W[min(j1, len(W) - 1)]['s']:.1f} s)")
    o = corre(["ffmpeg", "-hide_banner", "-nostats", "-i", fin, "-vf", "blackdetect=d=0.1:pix_th=0.06", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    D = dur(fin)
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", o):
        if float(a) < D - .6 and float(a) > .2: errores.append(f"cuadro negro {float(a):.2f}–{float(b):.2f} s")
    I_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)
    if I_ and abs(float(I_[-1]) + 14) > 1.5: avisos.append(f"volumen {I_[-1]} LUFS (se busca −14)")
    if TP and float(TP[-1]) > -.5: errores.append(f"el audio satura (pico {TP[-1]} dBFS)")
    caras = leer(J(P, "caras.json")) if os.path.exists(J(P, "caras.json")) else []
    y, tam = S["y"], S["tam"]; y0, y1 = y - tam * .75, y + tam * .75
    for a, b, txt in S["grupos"]:
        for c in caras:
            if len(c) == 5 and a - .1 <= c[0] <= b + .1 and c[2] < y1 and c[2] + c[4] * 1.08 > y0:
                errores.append(f"«{txt}» encima de la cara en {a:.1f} s"); break
    cap = cv2.VideoCapture(fin); ts = list(np.linspace(.3, D - .4, 12)); ims = []
    for t in ts:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
        if ok: im = cv2.resize(im, (240, int(im.shape[0] * 240 / im.shape[1]))); cv2.putText(im, f"{t:.1f}s", (6, 22), 0, .6, (0, 255, 255), 2); ims.append(im)
    if ims:
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        os.makedirs(J(P, "revision"), exist_ok=True)
        ok_, buf = cv2.imencode(".jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
        if ok_: open(J(P, "revision", "hoja.jpg"), "wb").write(buf.tobytes())
    rep = [f"REVISIÓN 2 · video final ({D:.1f} s{', ' + I_[-1] + ' LUFS' if I_ else ''})"] + [f"  ✗ {e}" for e in errores] + [f"  ⚠ {a}" for a in avisos]
    rep.append("  ✓ listo para entregar" if not errores else "  → arregla lo de ✗ y vuelve a correr terminar")
    rep.append(f"  Mira la hoja de cuadros: proyectos/{nombre}/revision/hoja.jpg")
    print("\n".join(rep)); open(J(P, "check2.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    return 1 if errores else 0


def transcribir_wav(video, wav): audio(video, wav); return transcribir(wav)


def prueba():
    """Comprueba que todo lo que usa el editor está instalado (lo corre el instalador al final)."""
    import cv2
    malos = []
    f = corre(["ffmpeg", "-hide_banner", "-filters"]).stdout
    for x in ("subtitles", "zscale", "gblur", "sidechaincompress", "loudnorm", "blackdetect"):
        if f" {x} " not in f: malos.append(f"ffmpeg sin el filtro {x}")
    try: cv2.FaceDetectorYN.create(J(RAIZ, "modelos", "yunet.onnx"), "", (320, 320))
    except Exception as e: malos.append(f"detector de caras: {e}")
    if not glob.glob(J(RAIZ, "fonts", "*.ttf")): malos.append("faltan las fuentes en fonts/")
    try: import mlx_whisper  # noqa: F401
    except ImportError:
        try: import faster_whisper  # noqa: F401
        except ImportError as e: malos.append(f"Whisper: {e}")
    if not malos and "--video" in sys.argv:   # video de 2 s con un subtítulo quemado, igual que lo hace «terminar»
        P = proyecto("_prueba"); fuentes = os.path.relpath(J(RAIZ, "fonts"), P).replace("\\", "/")
        open(J(P, "subs.ass"), "w", encoding="utf-8").write("\n".join([
            "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: S,Poppins ExtraBold,130,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,5,40,40,0,1", "", "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
            "Dialogue: 0,0:00:00.00,0:00:02.00,S,,0,0,0,,{\\pos(540,1340)}Todo {\\c&H001AE1FF&}funciona"]) + "\n")
        open(J(P, "_filtro.txt"), "w", encoding="utf-8").write(f"[0:v]gblur=sigma=2,subtitles=subs.ass:fontsdir={fuentes}[v]")
        venc = ["-c:v", "h264_videotoolbox", "-b:v", "6M"] if MAC else ["-c:v", "libx264", "-crf", "23", "-preset", "veryfast"]
        r = corre(["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-y", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=2", "-f", "lavfi", "-i", "sine=f=440:d=2",
                   "-/filter_complex", "_filtro.txt", "-map", "[v]", "-map", "1:a", *venc, "-pix_fmt", "yuv420p", "-c:a", "aac", "prueba.mp4"], cwd=P)
        if r.returncode or not os.path.exists(J(P, "prueba.mp4")): malos.append("no se pudo armar el video de prueba: " + (r.stderr or "")[-400:])
        elif not re.search(r"fontselect:.*->.*Poppins", r.stderr or ""): malos.append("ffmpeg armó el video pero no encontró la letra de los subtítulos (fonts/)")
        else: print(f"✓ video de prueba con subtítulos: {J(P, 'prueba.mp4')}")
    print("\n".join("✗ " + m for m in malos) if malos else "✓ prueba: ffmpeg, detector de caras, fuentes y voz a texto listos")
    sys.exit(1 if malos else 0)


def terminar(nombre):
    P = proyecto(nombre)
    if not os.path.exists(J(P, "corte.mov")): sys.exit(f"✗ falta el corte: corre cut.py cortar {nombre}")
    if KIT.get("piel", {}).get("activo", True): filtro(nombre)
    elif os.path.exists(J(P, "corte_piel.mov")): os.remove(J(P, "corte_piel.mov"))
    subtitulos(nombre); render(nombre); r = check2(nombre)
    if r: sys.exit(1)
    print(f"✓ entregado: {entregar(P)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("nuevo", "cortar", "check1", "filtro", "subtitulos", "render", "check2", "terminar", "plan", "prueba"): sys.exit(__doc__)
    if a[0] == "prueba": prueba()
    if len(a) < (3 if a[0] == "nuevo" else 2): sys.exit(__doc__)
    if a[0] == "nuevo": nuevo(a[1], limpio(a[2]))
    elif a[0] == "plan": plan_md(proyecto(a[1]))
    elif a[0] == "check2": sys.exit(check2(limpio(a[1])))
    else: globals()[a[0]](limpio(a[1]))
