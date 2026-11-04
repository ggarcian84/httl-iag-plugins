#!/usr/bin/env python3
"""Analiza el HTML de una herramienta y produce `analysis.json` + capturas reales de la interfaz.

Uso:
    python analyze_html.py herramienta.html --out work/            # estático + capturas (si hay Chrome/Edge)
    python analyze_html.py herramienta.html --out work/ --no-browser

Genérico: no asume nada de ninguna herramienta concreta. Detecta pestañas/subpestañas por heurística
(role=tab, data-tab, clases *tab*/*pill*), secciones por encabezados y ayudas (tooltips / title).
Multiplataforma (Windows/macOS/Linux): solo Python + (opcional) Playwright usando el Chrome/Edge instalado.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

# --------------------------------------------------------------------------- estático

AI_TERMS = [
    r"\bAI\b", r"\bIA\b", r"artificial intelligence", r"inteligencia artificial", r"\bLLM\b", r"\bGPT\b", r"OpenAI",
    r"Anthropic", r"\bClaude\b", r"Ollama", r"WebLLM", r"Gemini", r"Copilot", r"\bassistant\b", r"asistente",
    r"\bchatbot\b", r"\bchat\b", r"embedding", r"natural language", r"plain language", r"lenguaje natural",
    r"machine learning", r"transformers\.js", r"\bprompt\b", r"/v1/chat/completions", r"api\.openai\.com",
    r"localhost:11434",
]
AI_RE = re.compile("|".join(AI_TERMS), re.I)
NOISE_RE = re.compile(r"[A-Za-z0-9+/=]{200,}")  # blobs base64


def strip_noise(html: str) -> tuple[str, dict]:
    """Quita blobs base64 / librerías enormes sin perder el texto útil. Devuelve (html_limpio, info_blobs)."""
    blobs = []

    def drop_plain(m):
        blobs.append({"kind": "embedded-payload", "id": re.search(r'id="([^"]+)"', m.group(1) or "") and
                      re.search(r'id="([^"]+)"', m.group(1)).group(1), "bytes": len(m.group(2))})
        return m.group(1) + m.group(3)

    html = re.sub(r'(<script[^>]*type="text/plain"[^>]*>)(.*?)(</script>)', drop_plain, html, flags=re.S | re.I)
    html = re.sub(r'(data:[a-z/+\-.]+;base64,)[A-Za-z0-9+/=]{200,}', r"\1…", html)
    return html, {"embedded_payloads": blobs}


def clean_text(t: str, n: int = 400) -> str:
    return re.sub(r"\s+", " ", t or "").strip()[:n]


def own_text(el) -> str:
    """Texto del elemento sin tooltips/botones internos."""
    clone = BeautifulSoup(str(el), "lxml")
    for bad in clone.select(".tip, .tooltip, [role=tooltip], button, svg, script, style"):
        bad.decompose()
    return clean_text(clone.get_text(" ", strip=True), 160)


def help_text(el) -> str:
    tip = el.select_one(".tip, .tooltip, [role=tooltip], [data-tooltip], [data-tip]")
    if tip:
        return clean_text(tip.get("data-tooltip") or tip.get("data-tip") or tip.get_text(" ", strip=True), 500)
    return clean_text(el.get("title") or el.get("aria-description") or "", 500)


def static_pass(raw_html: str) -> dict:
    html, blobs = strip_noise(raw_html)
    soup_all = BeautifulSoup(html, "lxml")
    scripts_src = [s.get("src") for s in soup_all.select("script[src]")]
    inline_js = "\n".join(s.get_text() for s in soup_all.select("script:not([src])") if (s.get("type") or "") in ("", "text/javascript", "module"))
    json_blocks = [s.get_text()[:300] for s in soup_all.select('script[type="application/json"]')]
    for t in soup_all(["script", "style", "noscript"]):
        t.decompose()
    soup = soup_all

    head = BeautifulSoup(html, "lxml")
    meta_desc = (head.select_one('meta[name="description"]') or {}).get("content", "") if head.select_one('meta[name="description"]') else ""
    h1 = soup.select_one("h1")

    headings = []
    for h in soup.select("h1,h2,h3,h4"):
        headings.append({"level": int(h.name[1]), "text": own_text(h), "help": help_text(h), "id": h.get("id", "")})

    buttons = []
    for b in soup.select("button, [role=button], a.btn, input[type=button], input[type=submit]"):
        label = own_text(b) or clean_text(b.get("aria-label") or b.get("title") or b.get("value") or "", 80)
        if label:
            buttons.append({"text": label, "title": clean_text(b.get("title", ""), 200), "id": b.get("id", "")})

    controls = []
    for c in soup.select("input, select, textarea"):
        if c.get("type") in ("hidden", "button", "submit"):
            continue
        lab = ""
        if c.get("id"):
            l = soup.select_one(f'label[for="{c.get("id")}"]')
            lab = own_text(l) if l else ""
        if not lab and c.find_parent("label"):
            lab = own_text(c.find_parent("label"))
        lab = lab or clean_text(c.get("aria-label") or c.get("placeholder") or c.get("name") or c.get("id") or "", 80)
        item = {"tag": c.name, "type": c.get("type", ""), "label": lab, "accept": c.get("accept", "")}
        if c.name == "select":
            item["options"] = [clean_text(o.get_text(), 40) for o in c.select("option")][:12]
        controls.append(item)

    tables = []
    for t in soup.select("table"):
        hs = [clean_text(th.get_text(" ", strip=True), 40) for th in t.select("thead th, tr:first-child th")][:20]
        tables.append({"headers": hs, "rows": len(t.select("tr")), "id": t.get("id", "")})

    visible_text = clean_text(soup.get_text(" ", strip=True), 10**6)
    ai_hits = []
    for src, text in (("ui", visible_text), ("code", inline_js)):
        for m in AI_RE.finditer(text):
            s = max(0, m.start() - 90); e = min(len(text), m.end() + 110)
            ai_hits.append({"where": src, "term": m.group(0), "context": clean_text(text[s:e], 220)})
            if sum(1 for h in ai_hits if h["where"] == src) > 60:
                break
    ai_summary = Counter(h["term"].lower() for h in ai_hits)

    ext_calls = sorted(set(re.findall(r"""fetch\(\s*[`'"]((?:https?:)?//[^`'"]+)""", inline_js)))[:20]
    deps = [s for s in scripts_src if s]
    uses_storage = bool(re.search(r"localStorage|sessionStorage|indexedDB", inline_js))
    langs = sorted(set(re.findall(r"""\b(?:lang|language|locale)\s*[:=]\s*['"]([a-z]{2}(?:-[A-Z]{2})?)['"]""", inline_js)))[:6]
    downloads = [b for b in buttons if re.search(r"download|export|descargar|exportar|save|guardar|\.xlsx|\.pptx|\.pdf|\.csv", b["text"] + b["title"], re.I)]
    uploads = [c for c in controls if c["type"] == "file"]

    return {
        "meta": {
            "title": clean_text(soup.title.get_text() if soup.title else "", 120),
            "lang": (BeautifulSoup(html, "lxml").html or {}).get("lang", "") if BeautifulSoup(html, "lxml").html else "",
            "description": clean_text(meta_desc, 300),
            "h1": own_text(h1) if h1 else "",
            "eyebrow": clean_text((soup.select_one(".hdr-sub, .eyebrow, .kicker, .subtitle, header p") or soup).get_text(" ", strip=True) if soup.select_one(".hdr-sub, .eyebrow, .kicker, .subtitle, header p") else "", 120),
            "html_bytes": len(raw_html),
        },
        "headings": headings,
        "buttons": buttons[:150],
        "controls": controls[:120],
        "tables": tables[:40],
        "downloads": downloads[:20],
        "uploads": uploads[:10],
        "counts": {"svg": len(soup.select("svg")), "canvas": len(soup.select("canvas")), "tables": len(tables),
                   "buttons": len(buttons), "inputs": len(controls), "headings": len(headings)},
        "ai_signals": {"summary": dict(ai_summary), "hits": ai_hits[:40],
                       "note": "Candidatos: léelos y decide si existen capacidades de IA reales. No asumas."},
        "dependencies": {"external_scripts": deps, "external_fetch": ext_calls, "uses_browser_storage": uses_storage,
                         "json_data_blocks": json_blocks[:5], **blobs},
        "languages_hint": langs,
        "visible_text_sample": visible_text[:4000],
    }


# --------------------------------------------------------------------------- dinámico (navegador)

JS_TABS = r"""
() => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 8 && r.height > 8 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const txt = e => (e.innerText || e.textContent || '').replace(/\s+/g,' ').trim();
  const sel = '[role=tab], [data-tab], [data-target], button[class*=tab], a[class*=tab], [class*=tab-btn], [class*=nav] button, [class*=pill], [class*=segment] button, [class*=chip]';
  const groups = new Map();
  document.querySelectorAll('[data-ps-nav]').forEach(e => e.removeAttribute('data-ps-nav'));
  document.querySelectorAll(sel).forEach(e => {
    if (!vis(e)) return; const t = txt(e); if (!t || t.length > 40) return;
    const p = e.parentElement; if (!groups.has(p)) groups.set(p, []); groups.get(p).push(e);
  });
  const out = [];
  let gi = 0;
  groups.forEach((els, p) => {
    if (els.length < 2) return;
    if (els.filter(e => /^[\d$€£.,%\s\-+]+$/.test(txt(e))).length > els.length / 2) return;  // cifras, no navegación
    const g = 'g' + (gi++);
    els.forEach((e, i) => { e.setAttribute('data-ps-nav', g + ':' + i); });
    const r = p.getBoundingClientRect();
    out.push({group: g, count: els.length, top: Math.round(r.top + scrollY), labels: els.map(txt),
              inPanel: !!p.closest('[role=tabpanel],[id*=anel],[class*=panel]')});
  });
  return out.sort((a,b) => a.top - b.top);
}
"""

JS_SNAPSHOT = r"""
() => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 4 && r.height > 4 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const txt = e => (e.innerText || '').replace(/\s+/g,' ').trim();
  const own = e => { const c = e.cloneNode(true); c.querySelectorAll('.tip,.tooltip,[role=tooltip],button,svg,script,style').forEach(x => x.remove());
                     return (c.innerText || c.textContent || '').replace(/\s+/g,' ').trim(); };
  const tipOf = e => { const t = e.querySelector('.tip,.tooltip,[role=tooltip]'); return t ? (t.textContent||'').replace(/\s+/g,' ').trim() : (e.getAttribute('title')||''); };
  const heads = [...document.querySelectorAll('h1,h2,h3,h4')].filter(vis).map(h => ({level:+h.tagName[1], text: own(h).slice(0,120), help: tipOf(h).slice(0,500)}));
  const btns = [...document.querySelectorAll('button,[role=button],a.btn')].filter(vis).map(b => ({text: (txt(b)||b.getAttribute('aria-label')||b.title||'').slice(0,80), title:(b.title||'').slice(0,160)})).filter(b=>b.text);
  const labels = [...document.querySelectorAll('label')].filter(vis).map(l => own(l).slice(0,80)).filter(Boolean);
  const tables = [...document.querySelectorAll('table')].filter(vis).map(t => ({headers:[...t.querySelectorAll('th')].slice(0,14).map(x=>txt(x).slice(0,30)), rows:t.querySelectorAll('tr').length}));
  const charts = [...document.querySelectorAll('svg,canvas')].filter(s => { const r = s.getBoundingClientRect(); return vis(s) && r.width > 180 && r.height > 110; }).length;
  const notes = [...document.querySelectorAll('.note,.hint,.desc,.sub,p')].filter(vis).map(n => txt(n).slice(0,240)).filter(t => t.length > 25).slice(0,12);
  return {headings: heads.slice(0,40), buttons: btns.slice(0,50), labels: labels.slice(0,40), tables, charts, notes};
}
"""

JS_SECTIONS = r"""
() => {
  // «Tarjetas» visibles que contienen un encabezado: candidatas a captura por sección
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 250 && r.height > 90 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const res = []; let i = 0;
  document.querySelectorAll('h2,h3').forEach(h => {
    if (!vis(h) && h.getBoundingClientRect().height < 8) return;
    let card = h.closest('section, article, .card, .panel, [class*=card], [class*=sec]') || h.parentElement;
    for (let k = 0; k < 3 && card && card.getBoundingClientRect().height < 120 && card.parentElement; k++) card = card.parentElement;
    if (!card || !vis(card)) return;
    const r = card.getBoundingClientRect(); if (r.width > innerWidth + 5) return;
    card.setAttribute('data-ps-sec', 's' + i);
    res.push({id: 's' + i++, heading: (h.childNodes[0] && h.childNodes[0].textContent || h.textContent).replace(/\s+/g,' ').trim().slice(0,100),
              w: Math.round(r.width), h: Math.round(r.height)});
  });
  return res;
}
"""


JS_FIND_SECTION = r"""
(label) => {
  const norm = t => (t||'').toLowerCase().replace(/[^a-z0-9áéíóúñü ]+/g,' ').replace(/\s+/g,' ').trim();
  const L = norm(label); if (!L) return null;
  document.querySelectorAll('[data-ps-found]').forEach(e => e.removeAttribute('data-ps-found'));
  const heads = [...document.querySelectorAll('h1,h2,h3,h4,[class*=title],[class*=head] > *')];
  let best = null, bs = 0;
  for (const h of heads) {
    const r = h.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue;
    const t = norm((h.childNodes[0] && h.childNodes[0].textContent) || h.textContent); if (!t) continue;
    let sc = 0; if (t === L) sc = 3; else if (t.startsWith(L) || L.startsWith(t)) sc = 2; else if (t.includes(L) || L.includes(t)) sc = 1;
    if (sc > bs) { bs = sc; best = h; }
  }
  if (!best) return null;
  // «tarjeta» = el ancestro más grande que contiene SOLO este encabezado (de su nivel) y cabe en pantalla razonablemente
  const lvl = best.tagName.match(/^H[1-4]$/) ? best.tagName : null;
  const sel = lvl ? (lvl === 'H2' ? 'h2' : 'h2,h3') : 'h1,h2,h3,h4';
  let card = best.parentElement, cur = best.parentElement;
  while (cur && cur !== document.body) {
    const r = cur.getBoundingClientRect();
    if (cur.querySelectorAll(sel).length > 1 && cur !== best.parentElement) break;
    if (r.height > 1800 || r.width > innerWidth + 5) break;
    card = cur; cur = cur.parentElement;
  }
  const tog = card.querySelector('[aria-expanded="false"]') || best.closest('[aria-expanded="false"]');
  if (tog) { try { tog.click(); } catch(e) {} }
  card.querySelectorAll('details:not([open])').forEach(d => d.open = true);
  card.setAttribute('data-ps-found', '1');
  return norm(best.textContent).slice(0,80);
}
"""


def open_section(page, label: str, wait: int = 1400) -> bool:
    """Localiza la sección por su encabezado, la expande si está plegada y deja el elemento marcado [data-ps-found]."""
    if not page.evaluate(JS_FIND_SECTION, label):
        return False
    page.wait_for_timeout(500)
    loc = page.locator('[data-ps-found="1"]').first
    try:
        h = loc.bounding_box()["height"]
    except Exception:
        return True
    if h < 170:  # plegada: clic en la cabecera de la tarjeta
        try:
            loc.click(position={"x": 70, "y": min(30, h / 2)}, timeout=2500)
        except Exception:
            pass
        page.wait_for_timeout(400)
        page.evaluate(JS_FIND_SECTION, label)  # remarca (el DOM puede haberse re-renderizado)
    page.wait_for_timeout(wait)
    return True


def slug(s: str, n: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "x"


def find_browser_channel(pw):
    for ch in ("chrome", "msedge"):
        try:
            return pw.chromium.launch(channel=ch, headless=True)
        except Exception:
            continue
    try:
        return pw.chromium.launch(headless=True)  # Chromium descargado por playwright, si existe
    except Exception:
        return None


def dynamic_pass(html_path: Path, out: Path, viewport=(1440, 900), max_shots=60, log=print) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log("! playwright no instalado: se omiten capturas (pip install playwright)")
        return {"available": False, "reason": "playwright not installed"}
    shots_dir = out / "screens"; shots_dir.mkdir(parents=True, exist_ok=True)
    result = {"available": True, "viewport": viewport, "tabs": [], "screenshots": []}
    with sync_playwright() as pw:
        browser = find_browser_channel(pw)
        if browser is None:
            log("! No se encontró Chrome/Edge: se omiten capturas")
            return {"available": False, "reason": "no chrome/edge found"}
        ctx = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]}, device_scale_factor=1.5, accept_downloads=False)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        # La herramienta puede necesitar sus librerías declaradas (CDN); se permiten scripts/estilos/fuentes, no llamadas de datos.
        page.route("**/*", lambda route: route.continue_() if (route.request.url.startswith(("file:", "data:", "blob:")) or route.request.resource_type in ("script", "stylesheet", "font", "image")) else route.abort())
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.wait_for_timeout(2500)
        result["page_errors"] = errors[:5]

        def shot(name, caption, tab="", clip_el=None, full=False):
            if len(result["screenshots"]) >= max_shots:
                return None
            f = shots_dir / f"{len(result['screenshots']) + 1:02d}_{slug(name)}.png"
            try:
                if clip_el is not None:
                    clip_el.scroll_into_view_if_needed(timeout=2000)
                    clip_el.screenshot(path=str(f), timeout=6000)
                else:
                    page.screenshot(path=str(f), full_page=full, timeout=10000)
            except Exception as ex:  # elemento oculto/fuera de pantalla
                return None
            from PIL import Image
            w, h = Image.open(f).size
            result["screenshots"].append({"file": f.name, "caption": caption, "tab": tab, "w": w, "h": h})
            return f

        # ---- navegación de primer nivel
        navs = page.evaluate(JS_TABS)
        top_nav = next((n for n in navs if not n["inPanel"] and n["count"] >= 2), navs[0] if navs else None)
        result["nav_groups"] = [{"group": n["group"], "labels": n["labels"], "inPanel": n["inPanel"]} for n in navs]

        def snapshot():
            return page.evaluate(JS_SNAPSHOT)

        def expand_collapsed():
            try:
                page.evaluate("""() => { document.querySelectorAll('details:not([open])').forEach(d => d.open = true);
                    document.querySelectorAll('[aria-expanded="false"]').forEach(b => { try { b.click(); } catch(e){} }); }""")
                page.wait_for_timeout(300)
            except Exception:
                pass

        def capture_current(label, tab_label, sub=""):
            page.wait_for_timeout(500)
            snap = snapshot()
            fshot = shot(f"{tab_label}-{sub or 'view'}", f"{tab_label}{' › ' + sub if sub else ''}", tab_label)
            return snap, fshot

        tabs = []
        if top_nav:
            for i, label in enumerate(top_nav["labels"]):
                el = page.locator(f'[data-ps-nav="{top_nav["group"]}:{i}"]').first
                try:
                    el.click(timeout=3000)
                except Exception:
                    continue
                page.wait_for_timeout(700)
                page.evaluate("window.scrollTo(0,0)")
                tab = {"label": label, "subtabs": [], "sections": []}
                snap, f = capture_current("tab", label)
                tab["snapshot"] = snap; tab["screenshot"] = f.name if f else None
                # subnavegación dentro del panel activo
                sub_navs = [n for n in page.evaluate(JS_TABS) if n["labels"] != top_nav["labels"] and n["count"] >= 3]
                if sub_navs:
                    sn = sub_navs[0]
                    for j, sl in enumerate(sn["labels"][:14]):
                        try:
                            page.locator(f'[data-ps-nav="{sn["group"]}:{j}"]').first.click(timeout=2500)
                        except Exception:
                            continue
                        page.wait_for_timeout(600)
                        # empujar el scroll para mostrar el contenido, no la cabecera
                        found = open_section(page, sl)
                        ssnap = snapshot()
                        sf = None
                        if found:
                            loc = page.locator('[data-ps-found="1"]').first
                            sf = shot(f"{label}-{sl}", f"{label} › {sl}", label, clip_el=loc)
                        if sf is None:
                            sf = shot(f"{label}-{sl}", f"{label} › {sl}", label)
                        tab["subtabs"].append({"label": sl, "snapshot": ssnap, "screenshot": sf.name if sf else None})
                else:
                    expand_collapsed()
                tabs.append(tab)
                # capturas por sección de la pestaña (sin subpestañas) para obtener detalles
                if not sub_navs:
                    secs = page.evaluate(JS_SECTIONS)
                    for s in secs[:8]:
                        loc = page.locator(f'[data-ps-sec="{s["id"]}"]').first
                        f2 = shot(f"{label}-{s['heading']}", f"{label} › {s['heading']}", label, clip_el=loc)
                        tab["sections"].append({"heading": s["heading"], "screenshot": f2.name if f2 else None, "w": s["w"], "h": s["h"]})
        else:
            snap = snapshot()
            f = shot("home", "Vista principal", "")
            tabs.append({"label": "(única vista)", "snapshot": snap, "screenshot": f.name if f else None, "subtabs": [], "sections": []})
            for s in page.evaluate(JS_SECTIONS)[:10]:
                loc = page.locator(f'[data-ps-sec="{s["id"]}"]').first
                f2 = shot(f"sec-{s['heading']}", s["heading"], "", clip_el=loc)
                tabs[0]["sections"].append({"heading": s["heading"], "screenshot": f2.name if f2 else None})

        result["tabs"] = tabs
        ctx.close(); browser.close()
    return result


# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html"); ap.add_argument("--out", default="work")
    ap.add_argument("--no-browser", action="store_true"); ap.add_argument("--max-shots", type=int, default=60)
    a = ap.parse_args()
    html_path = Path(a.html); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    data = {"source": html_path.name, "static": static_pass(raw)}
    if a.no_browser:
        data["dynamic"] = {"available": False, "reason": "--no-browser"}
    else:
        data["dynamic"] = dynamic_pass(html_path, out, max_shots=a.max_shots)
    (out / "analysis.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    s = data["static"]; d = data["dynamic"]
    print(f"OK  → {out/'analysis.json'}")
    print(f"    {s['meta']['title']!r}: {s['counts']}")
    if d.get("available"):
        print(f"    pestañas: {[t['label'] for t in d['tabs']]}  capturas: {len(d['screenshots'])}")
    else:
        print(f"    sin capturas: {d.get('reason')}")


if __name__ == "__main__":
    sys.exit(main())
