"""Crea las carpetas de una marca nueva o de un carrusel nuevo, con sus archivos base ya en su lugar.

  PY nuevo.py marca <marca>                 crea marcas/<marca>/ (ficha SIN LLENAR, letras de arranque, referencias/)
  PY nuevo.py carrusel <marca> <palabra>    crea carruseles/<marca>/AAAA-MM-DD-<palabra>/ con pedido.md y preview.html

<marca> y <palabra> van en minúsculas, sin espacios, acentos ni «ñ» (ejemplo: mi-marca, ahorro). Nunca pisa lo que ya existe.
"""
import re, sys, shutil, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass


def nombre(t):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", t):
        sys.exit(f"✗ «{t}» no sirve como nombre de carpeta: usa minúsculas, números y guiones (sin espacios, acentos ni «ñ»).")
    return t


def marca(m):
    d = RAIZ / "marcas" / nombre(m)
    if d.exists(): sys.exit(f"✗ ya existe {d}")
    (d / "referencias").mkdir(parents=True)
    shutil.copytree(RAIZ / "marcas" / "_ejemplo" / "fuentes", d / "fuentes")
    (d / "ficha.md").write_text((RAIZ / "plantilla" / "ficha.md").read_text(encoding="utf-8").replace("{{MARCA}}", m), encoding="utf-8")
    (d / "correcciones.md").write_text("# Correcciones que se quedan\n\nCambios que la persona pidió y que aplican de aquí en adelante a todos los carruseles de esta marca. Uno por línea, con fecha.\n\n", encoding="utf-8")
    print(f"✓ {d}\n  Falta: llenar ficha.md con la persona y guardar ahí avatar.png (y logo.png si tiene). Sigue guia/DISENO-CARRUSELES.md, Parte 2.")


def carrusel(m, palabra):
    if not (RAIZ / "marcas" / nombre(m) / "ficha.md").exists(): sys.exit(f"✗ no existe la marca «{m}»: créala primero con  nuevo.py marca {m}")
    d = RAIZ / "carruseles" / m / f"{datetime.date.today().isoformat()}-{nombre(palabra)}"
    if d.exists(): sys.exit(f"✗ ya existe {d}")
    d.mkdir(parents=True)
    for f in ("pedido.md", "preview.html"):
        (d / f).write_text((RAIZ / "plantilla" / f).read_text(encoding="utf-8").replace("{{MARCA}}", m), encoding="utf-8")
    (d / "notas.md").write_text("# Notas\n\nCifras por verificar, imágenes con derechos y cualquier duda de este carrusel.\n\n", encoding="utf-8")
    print(f"✓ {d}\n  Llena pedido.md con la persona y, cuando lo apruebe, arma preview.html.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "marca": marca(a[1])
    elif len(a) == 3 and a[0] == "carrusel": carrusel(a[1], a[2])
    else: print(__doc__)
