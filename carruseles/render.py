"""Revisa un carrusel y lo convierte a imágenes. Usa el navegador que ya tiene la compu (Edge o Chrome).

  Revisión (no crea las imágenes finales):   PY render.py carruseles/<marca>/AAAA-MM-DD-palabra --revisar
  Imágenes finales, tras el «aprobado»:      PY render.py carruseles/<marca>/AAAA-MM-DD-palabra

PY es el Python de esta carpeta: PY (Mac) o PY (Windows).

La revisión avisa de cuatro cosas: letras que no cargaron, slides que no miden 1080 × 1350, elementos que se salen
del lienzo (salvo los que llevan data-sangra) y marcadores entre corchetes sin llenar. Siempre deja la hoja de
contacto en check/contact.png. Las imágenes finales slide-01.png… solo se crean si la revisión sale limpia.
Termina con 0 si está limpia, 1 si hay algo por corregir y 2 si no pudo trabajar.
"""
import os, sys, base64
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NAV = RAIZ.parent / "herramientas" / "navegador.txt"
ANCHO, ALTO = 1080, 1350

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

INFORME = r"""() => {
  const GENERICAS = ['serif','sans-serif','monospace','cursive','fantasy','system-ui','ui-serif','ui-sans-serif','ui-monospace','ui-rounded','math','emoji','inherit','initial'];
  const limpia = f => f.replace(/['"]/g, '').trim();
  const caras = [...document.fonts];
  const usadas = [...new Set([...document.querySelectorAll('.slide, .slide *')]
    .map(e => limpia(getComputedStyle(e).fontFamily.split(',')[0])))].filter(f => f && !GENERICAS.includes(f.toLowerCase()));
  const letras = usadas.map(f => ({ letra: f, cargada: caras.some(c => limpia(c.family) === f && c.status === 'loaded') }));
  const slides = [...document.querySelectorAll('.slide')].map((s, i) => {
    const b = s.getBoundingClientRect();
    const fuera = [...s.querySelectorAll('*')].filter(e => {
      if (e.closest('[data-sangra]') || e.closest('svg') && e.tagName.toLowerCase() !== 'svg') return false;
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && (r.left < b.left - 1 || r.right > b.right + 1 || r.top < b.top - 1 || r.bottom > b.bottom + 1);
    }).map(e => ((e.textContent || '').trim().replace(/\s+/g, ' ') || e.tagName).slice(0, 50));
    const marcadores = (s.textContent.match(/\[[^\]\n]+\]/g) || []);
    const rotas = [...s.querySelectorAll('img')].filter(im => !im.complete || im.naturalWidth === 0).map(im => im.getAttribute('src'));
    return { slide: i + 1, ancho: s.clientWidth, alto: s.clientHeight, fuera, marcadores, rotas };
  });
  return { letras, slides };
}"""


def canales():
    """El navegador que el instalador vio abrir va primero; después, el habitual de cada sistema y el otro de respaldo."""
    orden = ["msedge", "chrome"] if sys.platform == "win32" else ["chrome", "msedge"]
    try:
        g = NAV.read_text(encoding="utf-8").strip()
        if g: orden = [g] + [c for c in orden if c != g]
    except OSError: pass
    return orden


def abre(p):
    """Devuelve (navegador, nombre). Sin navegador instalado, lanza RuntimeError con qué hacer."""
    errores = []
    for c in canales():
        try:
            b = p.chromium.launch(executable_path=c) if os.path.sep in c else p.chromium.launch(channel=c)
            try:
                NAV.parent.mkdir(exist_ok=True); NAV.write_text(c + "\n", encoding="utf-8")
            except OSError: pass
            return b, {"msedge": "Microsoft Edge", "chrome": "Google Chrome"}.get(c, c)
        except Exception as e:
            errores.append(f"{c}: {str(e).splitlines()[0][:120]}")
    raise RuntimeError("no pude abrir Microsoft Edge ni Google Chrome. Instala Google Chrome (google.com/chrome) y repite.\n  " + "\n  ".join(errores))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    revisar = "--revisar" in sys.argv
    if not args:
        print(__doc__); return 2
    carpeta = Path(args[0]).expanduser().resolve()
    html = carpeta / "preview.html"
    if not html.exists():
        print(f"✗ no existe {html}"); return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("✗ falta instalar: corre el instalador (INSTALAR.md, paso 3)"); return 2

    with sync_playwright() as p:
        try: nav, _ = abre(p)
        except RuntimeError as e:
            print(f"✗ {e}"); return 2
        pag = nav.new_page(viewport={"width": 1200, "height": 1500}, device_scale_factor=1)
        pag.goto(html.as_uri())                      # as_uri: sirve con espacios, acentos y rutas de Windows
        pag.evaluate("() => document.fonts.ready.then(() => true)")
        pag.wait_for_load_state("networkidle")
        inf = pag.evaluate(INFORME)

        fallas = []
        if not inf["slides"]: fallas.append("No encontré ninguna slide (cada una es un <div class=\"slide\">)")
        for l in inf["letras"]:
            if not l["cargada"]: fallas.append(f"La letra «{l['letra']}» no cargó (revisa marcas/<marca>/fuentes/fuentes.css)")
        for s in inf["slides"]:
            n = s["slide"]
            if (s["ancho"], s["alto"]) != (ANCHO, ALTO): fallas.append(f"Slide {n}: mide {s['ancho']}×{s['alto']} y debe medir {ANCHO}×{ALTO}")
            fallas += [f"Slide {n}: se sale del lienzo → {t}" for t in s["fuera"]]
            fallas += [f"Slide {n}: falta llenar {t}" for t in s["marcadores"]]
            fallas += [f"Slide {n}: no cargó la imagen {t}" for t in s["rotas"]]

        tomas = [s.screenshot(type="png") for s in pag.query_selector_all(".slide")]

        # hoja de contacto: todas las slides en una sola imagen, para revisarlas de un vistazo
        (carpeta / "check").mkdir(exist_ok=True)
        if tomas:
            hoja = nav.new_page(viewport={"width": 1400, "height": 100}, device_scale_factor=1)
            hoja.set_content('<body style="margin:0;padding:24px;background:#bdbdb9;display:grid;grid-template-columns:repeat(4,1fr);gap:24px">'
                             + "".join(f'<img style="width:100%;border-radius:6px" src="data:image/png;base64,{base64.b64encode(t).decode()}">' for t in tomas) + "</body>")
            hoja.screenshot(path=str(carpeta / "check" / "contact.png"), full_page=True)

        print(f"{len(tomas)} slides · hoja de contacto en {carpeta / 'check' / 'contact.png'}")
        print("POR CORREGIR:\n- " + "\n- ".join(fallas) if fallas else "Revisión limpia.")
        if not revisar:
            if fallas: print("No se crearon las imágenes finales.")
            else:
                for viejo in carpeta.glob("slide-*.png"): viejo.unlink()
                for i, t in enumerate(tomas, 1): (carpeta / f"slide-{i:02d}.png").write_bytes(t)
                print(f"{len(tomas)} imágenes finales de {ANCHO}×{ALTO} en {carpeta}")
        nav.close()
        return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
