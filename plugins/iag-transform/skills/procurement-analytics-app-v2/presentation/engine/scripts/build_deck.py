#!/usr/bin/env python3
"""Genera el .pptx a partir de un *deck spec* JSON (ver references/spec_schema.md).

Uso:  python build_deck.py deck.json salida.pptx [--screens work/screens]
Solo requiere Python + python-pptx + Pillow + lxml (Windows, macOS, Linux). No necesita PowerPoint instalado.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from iag_slides import BUILDERS, Deck  # noqa: E402


def _auto_items(slides):
    """Separadores con "items":"auto": lista los títulos de las diapositivas de su sección (con el icono de `icon` si existe)."""
    for i, sl in enumerate(slides):
        if sl.get("kind") == "section" and sl.get("items") == "auto":
            items = []
            for nxt in slides[i + 1:]:
                if nxt.get("kind") == "section" or nxt.get("kind") == "closing":
                    break
                t = nxt.get("nav_title") or nxt.get("title")
                if t:
                    items.append({"icon": nxt.get("icon", "check"), "title": t})
            sl["items"] = items[:5]


def _auto_pitch(spec):
    """Borrador del «one slide» a partir del propio deck (before_after + cover + primera captura). Solo si el spec no trae `pitch`."""
    sl = spec["slides"]
    ba = next((x for x in sl if x.get("kind") == "before_after"), None)
    if not ba:
        return None
    cover = next((x for x in sl if x.get("kind") == "cover"), {})
    shot = next((x for x in sl if x.get("kind") in ("feature", "fullshot") and x.get("image")), None)
    icons = ["layers", "file-x", "scale", "trending-up"]
    sol = ba["after"]
    p = {"kind": "pitch", "eyebrow": cover.get("eyebrow") or spec.get("tool", ""), "title": ba["title"], "subtitle": cover.get("subtitle") or ba.get("lead", ""),
         "problems": [{"icon": icons[i % 4], "title": t} for i, t in enumerate(ba["before"]["points"][:4])],
         "problems_label": ba["before"].get("label", "THE CHALLENGE"),
         "solution": {"label": sol.get("label", "WITH THE TOOL"), "headline": sol["headline"],
                      "points": [{"icon": "check", "title": t} for t in sol["points"][:4]]},
         "punch": [{"icon": "check", "label": t} for t in cover.get("pills", [])[:3]],
         "evidence": "Borrador automático: before_after + cover. Reescribe el titular como gancho de venta (campo `pitch` del spec).",
         "auto": True}
    if shot:
        p["image"], p["focus"] = shot["image"], shot.get("focus", [0, 0, 100])
    return p


def _prepare_pitch(spec):
    """El «one slide» de venta es SIEMPRE la primera diapositiva (antes de la portada). Viene en `spec["pitch"]` o como primera
    diapositiva `kind:"pitch"`; si falta, se genera un borrador. Hereda la sección de la portada (no abre sección propia)."""
    sl = spec["slides"]
    warn = []
    if sl and sl[0].get("kind") == "pitch":
        return warn
    p = spec.pop("pitch", None)
    if p:
        p = {"kind": "pitch", **p}
    else:
        p = _auto_pitch(spec)
        if p:
            warn.append("one slide generado automáticamente a partir del before_after: revisa el titular y los textos (pon `pitch` en el spec)")
    if not p:
        warn.append("sin one slide de venta: añade `pitch` al spec (o un before_after del que derivarlo)")
        return warn
    if sl and sl[0].get("section"):
        p["section"] = sl[0]["section"]
        sl[0] = {k: v for k, v in sl[0].items() if k != "section"}
    sl.insert(0, p)
    return warn


def _write_sections(prs, spans):
    """Secciones nativas de PowerPoint (panel lateral). spans: [(nombre, [índices de diapositiva 0-based])]."""
    import uuid
    from lxml import etree
    P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
    pres = prs.part._element
    ids = [e.get("id") for e in pres.find("{http://schemas.openxmlformats.org/presentationml/2006/main}sldIdLst")]
    ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    ext_lst = pres.find(ns + "extLst")
    if ext_lst is None:
        ext_lst = etree.SubElement(pres, ns + "extLst")
    for e in list(ext_lst):
        if e.get("uri") == "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}":
            ext_lst.remove(e)
    ext = etree.SubElement(ext_lst, ns + "ext", uri="{521415D9-36F7-43E2-AB2F-B90AF26B5E84}")
    sl = etree.SubElement(ext, "{%s}sectionLst" % P14, nsmap={"p14": P14})
    for name, idx in spans:
        sec = etree.SubElement(sl, "{%s}section" % P14, name=name, id="{" + str(uuid.uuid4()).upper() + "}")
        lst = etree.SubElement(sec, "{%s}sldIdLst" % P14)
        for i in idx:
            etree.SubElement(lst, "{%s}sldId" % P14, id=ids[i])


def build(spec: dict, out: Path, screens: Path | None = None) -> list[str]:
    d = Deck(screens_dir=screens, tool_name=spec.get("tool", ""))
    pitch_warn = _prepare_pitch(spec)
    _auto_items(spec["slides"])
    spans = []
    for i, sl in enumerate(spec["slides"]):
        if sl.get("section") or not spans:
            spans.append([sl.get("section") or "Introducción", []])
        spans[-1][1].append(i)
    import re
    cur = ""
    names = []
    for sl in spec["slides"]:
        if sl.get("section") and sl.get("kind") not in ("cover", "closing", "pitch"):
            names.append(re.sub(r"^\s*\d+\s*[·.\-:]\s*", "", sl["section"]))
    d.sections = names
    for i, sl in enumerate(spec["slides"], 1):
        kind = sl.get("kind")
        if sl.get("section"):
            cur = re.sub(r"^\s*\d+\s*[·.\-:]\s*", "", sl["section"])
        d.section_label = "" if kind in ("cover", "closing", "section", "pitch") else cur
        d.section_idx = names.index(cur) if cur in names else -1
        if kind not in BUILDERS:
            sys.exit(f"diapositiva {i}: kind '{kind}' desconocido. Disponibles: {', '.join(BUILDERS)}")
        BUILDERS[kind](d, sl)
    meta = spec.get("meta", {})
    cp = d.prs.core_properties
    cp.title = meta.get("title") or spec.get("tool", "")
    cp.author = meta.get("author", "IAG Transform")
    cp.subject = meta.get("subject", "Presentación comercial")
    _write_sections(d.prs, [(n, ix) for n, ix in spans])
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(out)
    return pitch_warn + d.warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("out"); ap.add_argument("--screens")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    warns = build(spec, Path(a.out), Path(a.screens) if a.screens else None)
    print(f"OK → {a.out}  ({len(spec['slides'])} diapositivas)")
    for w in warns:
        print("  ⚠", w)


if __name__ == "__main__":
    main()
