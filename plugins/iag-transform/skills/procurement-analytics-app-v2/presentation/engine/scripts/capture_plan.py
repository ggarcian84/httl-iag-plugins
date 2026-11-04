#!/usr/bin/env python3
"""Ejecuta un *plan de capturas* declarativo sobre el HTML de la herramienta (Chrome/Edge + Playwright).

Sirve para llevar la herramienta a un estado demostrativo (elegir opciones, abrir secciones, cargar datos de
ejemplo propios de la herramienta) y fotografiar elementos concretos. Lo escribe Claude tras ver las capturas
automáticas de `analyze_html.py`.

Uso:  python capture_plan.py herramienta.html plan.json --out work/

plan.json = {"viewport":[1440,900], "wait_ms":2500, "hide":["#chatFab"], "steps":[ ... ]}
Pasos (todos opcionales salvo `do`):
  {"do":"click",  "text":"Cost Model"}                 # texto visible de botón/enlace/pestaña (primer visible)
  {"do":"click",  "selector":"#btn"}                   # o selector CSS
  {"do":"select", "selector":"select.x", "value":"LHT"}
  {"do":"fill",   "selector":"input#q", "value":"..."}
  {"do":"open",   "text":"Total Cost"}                  # localiza la sección por su encabezado y la expande
  {"do":"scroll", "text":"Total Cost"}                  # lleva un encabezado/elemento a la vista
  {"do":"wait",   "ms":800}
  {"do":"eval",   "js":"document.title"}                # JS libre (preparar estado)
  {"do":"shot",   "name":"total-cost", "caption":"Coste total por escenario",
                  "section":"Total Cost" | "selector":".card.x" | (nada = viewport) , "full":false,
                  "pad":0, "hide":[".sticky"]}
Cada `shot` genera screens/NN_name.png y se añade a screens_manifest.json.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze_html import JS_FIND_SECTION, find_browser_channel, open_section, slug  # noqa: E402


def run_plan(html: Path, plan: dict, out: Path, log=print) -> list[dict]:
    from playwright.sync_api import sync_playwright
    from PIL import Image

    shots_dir = out / "screens"; shots_dir.mkdir(parents=True, exist_ok=True)
    vw, vh = plan.get("viewport", [1440, 900])
    manifest_path = out / "screens_manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    with sync_playwright() as pw:
        browser = find_browser_channel(pw)
        if browser is None:
            sys.exit("No hay Chrome/Edge disponible para capturar.")
        ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=plan.get("scale", 1.5))
        page = ctx.new_page()
        page.route("**/*", lambda r: r.continue_() if (r.request.url.startswith(("file:", "data:", "blob:")) or r.request.resource_type in ("script", "stylesheet", "font", "image")) else r.abort())
        page.goto(html.resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(plan.get("wait_ms", 2500))
        global_hide = plan.get("hide", [])

        def locate(step):
            if step.get("selector"):
                return page.locator(step["selector"]).first
            t = step.get("text")
            if t:
                # primer elemento visible cuyo texto contiene t (botones/enlaces/pestañas/encabezados)
                cand = page.locator("button, a, [role=tab], [role=button], summary, h1, h2, h3, h4, label, span, div").filter(has_text=re.compile(re.escape(t), re.I))
                for i in range(min(cand.count(), 40)):
                    el = cand.nth(i)
                    try:
                        if el.is_visible():
                            return el
                    except Exception:
                        continue
                return cand.first
            return None

        for n, st in enumerate(plan["steps"], 1):
            do = st["do"]
            try:
                if do == "click":
                    locate(st).click(timeout=5000); page.wait_for_timeout(st.get("wait_ms", 600))
                elif do == "select":
                    locate(st).select_option(st["value"]); page.wait_for_timeout(500)
                elif do == "fill":
                    locate(st).fill(st["value"]); page.wait_for_timeout(300)
                elif do == "open":
                    label = st.get("text", "")
                    r = open_section(page, label, st.get("wait_ms", 1200))
                    if not r:
                        log(f"  ! paso {n}: sección '{label}' no encontrada")
                elif do == "scroll":
                    locate(st).scroll_into_view_if_needed(timeout=4000); page.wait_for_timeout(400)
                elif do == "wait":
                    page.wait_for_timeout(st.get("ms", 500))
                elif do == "eval":
                    page.evaluate(st["js"]); page.wait_for_timeout(st.get("wait_ms", 400))
                elif do == "shot":
                    hides = global_hide + st.get("hide", [])
                    if hides:
                        page.add_style_tag(content=",".join(hides) + "{visibility:hidden !important}")
                    f = shots_dir / f"{len(manifest) + 1:02d}_{slug(st.get('name', 'shot'))}.png"
                    if st.get("section"):
                        if open_section(page, st["section"], st.get("wait_ms", 1200)):
                            el = page.locator('[data-ps-found="1"]').first
                            el.scroll_into_view_if_needed(timeout=4000); el.screenshot(path=str(f))
                        else:
                            log(f"  ! paso {n}: sección '{st['section']}' no encontrada; se hace captura de pantalla")
                            page.screenshot(path=str(f))
                    elif st.get("selector"):
                        el = page.locator(st["selector"]).first
                        el.scroll_into_view_if_needed(timeout=4000); el.screenshot(path=str(f))
                    else:
                        page.screenshot(path=str(f), full_page=st.get("full", False))
                    w, h = Image.open(f).size
                    manifest.append({"file": f.name, "caption": st.get("caption", st.get("name", "")), "tab": st.get("tab", ""), "w": w, "h": h})
                    log(f"  ✓ {f.name} ({w}x{h})")
                else:
                    log(f"  ! paso {n}: acción desconocida {do}")
            except Exception as ex:
                log(f"  ! paso {n} ({do}) falló: {str(ex).splitlines()[0][:140]}")
        ctx.close(); browser.close()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html"); ap.add_argument("plan"); ap.add_argument("--out", default="work")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    m = run_plan(Path(a.html), json.loads(Path(a.plan).read_text(encoding="utf-8")), out)
    print(f"{len(m)} capturas en {out/'screens'}")


if __name__ == "__main__":
    main()
