"""Las marcas de la persona. Cada marca es un editor propio: sus datos, su estilo aprobado y sus correcciones viven en
marcas/<marca>/ y los cinco motores trabajan con la marca que esté ACTIVA.

Se corre con el Python de los editores (PY), desde esta carpeta:
  PY marca.py                  dice qué marcas hay y cuál está activa
  PY marca.py nueva <marca>    crea marcas/<marca>/ a partir de la plantilla (y su carpeta de carruseles)
  PY marca.py usar <marca>     deja esa marca como la activa: SIEMPRE antes de editar o de hacer un video o un carrusel
  PY marca.py skill <marca>    deja la skill «editor-<marca>» para que cualquier conversación nueva sepa editar esa marca
"""
import os, re, sys, json, shutil, subprocess, unicodedata

RAIZ = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(RAIZ, "marcas"); ACTIVA = os.path.join(RAIZ, "herramientas", "marca.txt")
WIN = sys.platform == "win32"
PY = os.path.join(RAIZ, ".venv", "Scripts", "python.exe") if WIN else os.path.join(RAIZ, ".venv", "bin", "python")
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass


def lee(f): return open(f, encoding="utf-8-sig").read()
def alto(t): print("✗ " + t); sys.exit(1)


def clave(nombre):
    """«Mi Marca Nueva» → «mi-marca-nueva»: sin acentos ni espacios, para que sirva de nombre de carpeta en cualquier sistema."""
    t = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if not t: alto("escribe el nombre de la marca")
    return t


def lista():
    return sorted(d for d in os.listdir(M) if os.path.isfile(os.path.join(M, d, "kit.json")) and not d.startswith(("_", "."))) if os.path.isdir(M) else []


def activa():
    try: return lee(ACTIVA).strip()
    except OSError: return ""


def existe(m):
    if m not in lista(): alto(f"no existe la marca «{m}». Las que hay: {', '.join(lista()) or 'ninguna'}. Se crea con:  PY marca.py nueva {m}")


def datos(d):
    """Lee kit.json y animados.json de la marca; si alguno está mal escrito, lo dice y se detiene."""
    for f in ("animados.json", "kit.json"):
        try: k = json.loads(lee(os.path.join(d, f)))
        except Exception as e: alto(f"{os.path.join(d, f)} no se puede leer ({e}): corrígelo y repite")
    return k


def nueva(nombre):
    m = clave(nombre); d = os.path.join(M, m)
    if os.path.exists(d): alto(f"la marca «{m}» ya existe en {d}")
    shutil.copytree(os.path.join(M, "_plantilla"), d)
    for f in ("ESTILO.md", "CORRECCIONES.md", "kit.json", "animados.json"):
        p = os.path.join(d, f); t = lee(p).replace("{{MARCA}}", nombre).replace("{{CLAVE}}", m)
        open(p, "w", encoding="utf-8").write(t)
    if not os.path.exists(os.path.join(RAIZ, "carruseles", "marcas", m)):   # su ficha de carruseles (se llena con CREAR-CARRUSELES-DE-MARCA.md)
        subprocess.run([sys.executable, os.path.join(RAIZ, "carruseles", "nuevo.py"), "marca", m], capture_output=True)
    print(f"✓ marca creada: {d}\n  llena kit.json, animados.json y ESTILO.md (CREAR-EDITOR-DE-MARCA.md) y después:  PY marca.py usar {m}")


def usar(nombre):
    m = clave(nombre); existe(m); d = os.path.join(M, m)
    k = datos(d)
    os.makedirs(os.path.dirname(ACTIVA), exist_ok=True); open(ACTIVA, "w", encoding="utf-8").write(m + "\n")
    falta = "SIN APROBAR" in lee(os.path.join(d, "ESTILO.md"))
    print(f"✓ marca activa: {m}  ({k.get('nombre', '')} · {k.get('handle', '')})")
    print(f"  datos: {os.path.join(d, 'kit.json')}\n  estilo: {os.path.join(d, 'ESTILO.md')}" + ("   ⚠ el estilo todavía no está aprobado: CREAR-EDITOR-DE-MARCA.md" if falta else ""))


def skill(nombre):
    m = clave(nombre); existe(m); d = os.path.join(M, m)
    k = datos(d); visible = k.get("marca") or k.get("nombre") or m
    skills = os.environ.get("SKILLS_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "skills")
    sk = os.path.join(skills, "editor-" + m); os.makedirs(sk, exist_ok=True)
    t = f"""---
name: editor-{m}
description: Editor de la marca {visible} ({k.get('handle', '')}). Edita sus videos, hace sus videos animados y sus carruseles SIEMPRE con el estilo aprobado de esa marca. Úsala cuando la persona pase un video o pida un video, un video animado o un carrusel de o para {visible}, o mencione «el editor de {visible}».
---
# Editor de {visible}

1. Ve a la carpeta de los editores: `{RAIZ}`. Python de los editores (PY): `{PY}`.
2. Deja esta marca como la activa, SIEMPRE antes de cualquier otra cosa:  `PY marca.py usar {m}`
3. Lee COMPLETOS `marcas/{m}/ESTILO.md` y `marcas/{m}/CORRECCIONES.md`: son las reglas fijas de esta marca y ganan sobre la guía de cualquier motor.
4. `ESTILO.md` dice qué motor va con cada tipo de pieza. Entra a la carpeta de ese motor, lee su `CLAUDE.md` y su guía completa, y síguela.
5. Los proyectos de esta marca se nombran `{m}-<tema>`.
6. Una corrección que aplique de ahí en adelante se anota en `marcas/{m}/CORRECCIONES.md`, con la fecha.
7. No publiques nada en redes sin confirmación. No mezcles el estilo ni los datos de esta marca con otra.
"""
    open(os.path.join(sk, "SKILL.md"), "w", encoding="utf-8").write(t)
    print(f"✓ skill «editor-{m}» en {sk}")


def estado():
    ms, a = lista(), activa()
    if not ms: print("Todavía no hay ninguna marca. Se crea con:  PY marca.py nueva <marca>   (CREAR-EDITOR-DE-MARCA.md)"); return
    for m in ms: print(("→ " if m == a else "  ") + m + ("   (activa)" if m == a else ""))
    if a not in ms: print("Ninguna está activa. Antes de editar:  PY marca.py usar <marca>")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: estado()
    elif len(a) == 2 and a[0] in ("nueva", "usar", "skill"): {"nueva": nueva, "usar": usar, "skill": skill}[a[0]](a[1])
    else: print(__doc__); sys.exit(2)
