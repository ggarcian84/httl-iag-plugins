"""Primitivas gráficas sobre python-pptx: degradados, glows, tarjetas, chips de icono, ventanas de navegador…
Todo es nativo de PowerPoint (formas, texto e imágenes editables); funciona igual en Windows y macOS."""
from __future__ import annotations

import copy
import uuid
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

from iag_theme import (EMU, FONT, G_BADGE, G_CHIP, G_LIGHT_BG, NAVY, ORANGE, ORANGE_LIGHT, PEACH, SH, SLATE, SW, WHITE, icon_path,
                       text_width)

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NSMAP = {"a": A}


def E(v: float) -> int:
    return int(round(v * EMU))


def _sub(parent, tag, **attrs):
    el = etree.SubElement(parent, qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


# ---------------------------------------------------------------- rellenos
def _color_el(parent, hexv: str, alpha: float | None = None):
    c = _sub(parent, "a:srgbClr", val=hexv.upper().lstrip("#"))
    if alpha is not None and alpha < 100:
        _sub(c, "a:alpha", val=int(alpha * 1000))
    return c


def _flat(fill, radial=False):
    """House rule: theme colours are never graded. A brand gradient becomes ONE solid colour and a coloured glow disappears;
    only white overlays and fades made with transparency over images stay."""
    if not isinstance(fill, list):
        return fill
    hexes = [st[1].upper().lstrip("#") for st in fill]
    if any(len(st) > 2 and st[2] < 100 for st in fill):
        if not radial and all(h == WHITE for h in hexes):       # white "glass": one even tint
            return (WHITE, sum(st[2] if len(st) > 2 else 100 for st in fill) / len(fill))
        return None if radial and hexes[0] != WHITE else fill
    if hexes[0] in (NAVY, WHITE):
        return hexes[0]
    if ORANGE in hexes or hexes[0] == ORANGE_LIGHT:     # ORANGE* already carry the tool's accent (studio.py)
        return ORANGE
    return hexes[0]


def make_fill(fill, angle: float = 90, radial: bool = False):
    """fill: None | '#hex'/'hex' | [(pos, hex[, alpha]), ...] (degradado). angle en grados (0=→, 90=↓)."""
    holder = etree.Element(qn("a:holder"))
    fill = _flat(fill, radial)
    if fill is None:
        _sub(holder, "a:noFill")
    elif isinstance(fill, str):
        sf = _sub(holder, "a:solidFill"); _color_el(sf, fill)
    elif isinstance(fill, tuple) and len(fill) == 2 and isinstance(fill[0], str):  # (hex, alpha)
        sf = _sub(holder, "a:solidFill"); _color_el(sf, fill[0], fill[1])
    else:
        gf = _sub(holder, "a:gradFill", rotWithShape="1")
        gl = _sub(gf, "a:gsLst")
        for st in fill:
            pos, hx = st[0], st[1]
            al = st[2] if len(st) > 2 else None
            gs = _sub(gl, "a:gs", pos=int(pos * 1000)); _color_el(gs, hx, al)
        if radial:
            p = _sub(gf, "a:path", path="circle")
            _sub(p, "a:fillToRect", l=50000, t=50000, r=50000, b=50000)
        else:
            _sub(gf, "a:lin", ang=int(angle * 60000), scaled=0)
    return list(holder)


def _finish_sppr(shape, fill, line=None, line_w=1.0, angle=90, radial=False, adj=None, shadow=False):
    sp = shape._element
    st = sp.find(qn("p:style"))
    if st is not None:
        sp.remove(st)
    spPr = sp.find(qn("p:spPr"))
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:ln", "a:effectLst"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    if adj is not None:
        av = spPr.find(qn("a:prstGeom")).find(qn("a:avLst"))
        for g in list(av):
            av.remove(g)
        _sub(av, "a:gd", name="adj", fmla=f"val {int(adj)}")
    for el in make_fill(fill, angle, radial):
        spPr.append(el)
    ln = _sub(spPr, "a:ln")
    if line:
        ln.set("w", str(int(line_w * EMU)))
        sf = _sub(ln, "a:solidFill"); _color_el(sf, line if isinstance(line, str) else line[0], None if isinstance(line, str) else line[1])
    else:
        _sub(ln, "a:noFill")
    eff = _sub(spPr, "a:effectLst")
    if shadow:
        sh = _sub(eff, "a:outerShdw", blurRad=E(10), dist=E(2.5), dir=5400000, algn="t", rotWithShape=0)
        _color_el(sh, "233038", 14)


def _name(shape, name):
    if name:
        shape.name = name


# ---------------------------------------------------------------- formas
_SHAPES = {"rect": MSO_SHAPE.RECTANGLE, "round": MSO_SHAPE.ROUNDED_RECTANGLE, "ellipse": MSO_SHAPE.OVAL,
           "chevron": MSO_SHAPE.CHEVRON, "pentagon": MSO_SHAPE.PENTAGON, "triangle": MSO_SHAPE.ISOSCELES_TRIANGLE}


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0, angle=90, radial=False, radius=None,
          name=None, shadow=False, text=None, **tx):
    """radius: en % del lado corto (0-50) para kind='round'. Devuelve la forma."""
    shp = slide.shapes.add_shape(_SHAPES[kind], E(x), E(y), E(w), E(h))
    adj = None
    if kind == "round":
        adj = (radius if radius is not None else 8) * 1000
    elif kind == "chevron":
        adj = 30000 if radius is None else radius * 1000
    _finish_sppr(shp, fill, line, line_w, angle, radial, adj, shadow)
    _name(shp, name)
    if text is not None:
        fill_text(shp.text_frame, text, **{"anchor": "m", "align": "c", **tx})
    else:
        shp.text_frame.text = ""
    return shp


def rect(slide, x, y, w, h, fill=None, **kw):
    return shape(slide, "rect", x, y, w, h, fill, **kw)


def card(slide, x, y, w, h, fill=WHITE, line=PEACH, radius=6, **kw):
    return shape(slide, "round", x, y, w, h, fill, line=line, radius=radius, **kw)


def glow(slide, cx, cy, d, color, alpha=40, name="Glow"):
    """Resplandor radial (elipse con degradado circular transparente)."""
    return shape(slide, "ellipse", cx - d / 2, cy - d / 2, d, d, [(0, color, alpha), (100, color, 0)], radial=True, name=name)


def line(slide, x1, y1, x2, y2, color=PEACH, w=1.0, name="Línea"):
    ln = slide.shapes.add_connector(1, E(x1), E(y1), E(x2), E(y2))
    st = ln._element.find(qn("p:style"))
    if st is not None:
        ln._element.remove(st)
    ln.line.color.rgb = __import__("pptx").dml.color.RGBColor.from_string(color)
    ln.line.width = Pt(w)
    ln.name = name
    return ln


def background(slide, kind="light"):
    """Fondo a sangre como en la presentación de referencia (rectángulo 'Fondo')."""
    from iag_theme import G_DARK_HERO, G_DARK_SECTION
    if kind == "light":
        return rect(slide, 0, 0, SW, SH, G_LIGHT_BG, angle=90, name="Fondo")
    if kind == "hero":
        return rect(slide, 0, 0, SW, SH, G_DARK_HERO, angle=35, name="Fondo")
    if kind == "section":
        return rect(slide, 0, 0, SW, SH, G_DARK_SECTION, angle=60, name="Fondo")
    if kind == "dark":
        return rect(slide, 0, 0, SW, SH, [(0, NAVY), (100, "334652")], angle=60, name="Fondo")
    raise ValueError(kind)


# ---------------------------------------------------------------- texto
def _run(p, text, size, color, bold=False, italic=False, font=FONT):
    r = p.add_run() if hasattr(p, "add_run") else None
    r.text = text
    f = r.font
    f.size = Pt(size); f.bold = bool(bold); f.italic = bool(italic); f.name = font
    f.color.rgb = __import__("pptx").dml.color.RGBColor.from_string(color)
    return r


def fill_text(tf, paras, size=12, color=NAVY, bold=False, align="l", anchor="t", line_spacing=None,
              space_after=0, insets=(0, 0, 0, 0), wrap=True, bullet_color=ORANGE):
    """paras: str | [para,…]; para: str | [run,…] | {runs|text, bullet, size, bold, color, space_after, align}
    run: str | {text, b, i, color, size}"""
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    if isinstance(paras, str):
        paras = [paras]
    body = tf._txBody.find(qn("a:bodyPr"))
    for k, v in zip(("lIns", "tIns", "rIns", "bIns"), insets):
        body.set(k, str(E(v)))
    body.set("wrap", "square" if wrap else "none")
    body.set("anchor", {"t": "t", "m": "ctr", "b": "b"}[anchor])
    for ch in list(body):
        body.remove(ch)
    tf.word_wrap = wrap
    al = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        spec = para if isinstance(para, dict) else {"runs": para}
        runs = spec.get("runs", spec.get("text", ""))
        if isinstance(runs, str):
            runs = [runs]
        psize = spec.get("size", size)
        p.alignment = al[spec.get("align", align)]
        if line_spacing:
            p.line_spacing = line_spacing
        p.space_after = Pt(spec.get("space_after", space_after))
        if spec.get("bullet"):
            pPr = p._p.get_or_add_pPr()
            ind = psize * 1.0
            pPr.set("marL", str(E(ind))); pPr.set("indent", str(-E(ind)))
            bc = _sub(pPr, "a:buClr"); _color_el(bc, bullet_color)
            _sub(pPr, "a:buFont", typeface="Arial")
            _sub(pPr, "a:buChar", char="•")
        for r in runs:
            rs = r if isinstance(r, dict) else {"text": r}
            _run(p, rs["text"], rs.get("size", psize), rs.get("color", spec.get("color", color)),
                 rs.get("b", spec.get("bold", bold)), rs.get("i", False))
    return tf


def text(slide, x, y, w, h, paras, size=12, color=NAVY, bold=False, align="l", anchor="t", name=None, **kw):
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    fill_text(tb.text_frame, paras, size=size, color=color, bold=bold, align=align, anchor=anchor, **kw)
    _name(tb, name)
    return tb


def pill(slide, x, y, w, h, label, fill=G_BADGE, color=WHITE, size=10, bold=True, line=None, angle=45, name=None):
    return shape(slide, "round", x, y, w, h, fill, line=line, radius=50, angle=angle, name=name or "Píldora",
                 text=label, size=size, bold=bold, color=color)


def pill_auto(slide, x, y, label, h=26, size=10, pad=14, **kw):
    w = text_width(label, size, True) + pad * 2
    return pill(slide, x, y, w, h, label, size=size, **kw), w


def number_dot(slide, x, y, d, n, size=11, fill=None, line=WHITE):
    from iag_theme import G_CHIP
    return shape(slide, "ellipse", x, y, d, d, fill or G_CHIP, line=line, line_w=1.25, angle=45, name=f"Nº {n}",
                 text=str(n), size=size, bold=True, color=WHITE)


# ---------------------------------------------------------------- imágenes
def picture(slide, path, x, y, w, h, mode="cover", anchor="top", radius=None, name=None):
    """mode: cover (recorta para llenar) | contain (encaja sin recortar). anchor del recorte: top|center."""
    im = Image.open(path)
    iw, ih = im.size
    if mode == "contain":
        s = min(w / iw, h / ih)
        pw, ph = iw * s, ih * s
        pic = slide.shapes.add_picture(str(path), E(x + (w - pw) / 2), E(y + (h - ph) / 2), E(pw), E(ph))
    else:
        pic = slide.shapes.add_picture(str(path), E(x), E(y), E(w), E(h))
        tr, ir = w / h, iw / ih
        if ir > tr:   # imagen más ancha: recorta lados
            c = (1 - tr / ir) / 2
            pic.crop_left = c; pic.crop_right = c
        else:         # más alta: recorta abajo (o centrado)
            c = 1 - ir / tr
            if anchor == "top":
                pic.crop_bottom = c
            else:
                pic.crop_top = c / 2; pic.crop_bottom = c / 2
    if radius:
        g = pic._element.spPr.find(qn("a:prstGeom"))
        g.set("prst", "roundRect")
        av = g.find(qn("a:avLst"))
        if av is None:
            av = _sub(g, "a:avLst")
        _sub(av, "a:gd", name="adj", fmla=f"val {int(radius * 1000)}")
    _name(pic, name)
    return pic


def icon(slide, name_, x, y, s, tone="w"):
    p = icon_path(name_, tone) or icon_path("circle-help", tone)
    if p is None:
        return None
    return picture(slide, p, x, y, s, s, mode="contain", name=f"Icono {name_}")


def icon_chip(slide, name_, x, y, s=40, fill=None, radius=30, ratio=0.6):
    chip = shape(slide, "round", x, y, s, s, fill or G_CHIP, radius=radius, angle=45, name=f"Icono {name_}")
    icon(slide, name_, x + s * (1 - ratio) / 2, y + s * (1 - ratio) / 2, s * ratio)
    return chip


def browser_window(slide, x, y, w, h, image, bar=14, frame=NAVY, anchor="top", name="Ventana"):
    """Marco oscuro con 3 puntos (estilo de la presentación de referencia) y la captura recortada dentro.
    Devuelve (ix, iy, iw, ih) del área de captura, útil para colocar llamadas numeradas."""
    shape(slide, "round", x, y, w, h, frame, radius=3, name=name)
    for i, c in enumerate((ORANGE, "F99357", PEACH)):
        shape(slide, "ellipse", x + 7 + i * 10, y + 4, 6, 6, c, name=f"Punto {i + 1}")
    ix, iy, iw, ih = x + 4, y + bar + 1, w - 8, h - bar - 5
    if image:
        picture(slide, image, ix, iy, iw, ih, mode="cover", anchor=anchor, name=f"Captura {Path(image).stem}")
    return ix, iy, iw, ih


def add_slide_number(slide, color="819095", x=897, y=506, w=36, h=14):
    """Número de diapositiva como campo nativo (se actualiza solo en PowerPoint)."""
    tb = slide.shapes.add_textbox(E(x), E(y), E(w), E(h))
    tb.name = "Nº de diapositiva"
    tf = tb.text_frame
    body = tf._txBody.find(qn("a:bodyPr"))
    for k in ("lIns", "tIns", "rIns", "bIns"):
        body.set(k, "0")
    p = tf.paragraphs[0]
    pPr = p._p.get_or_add_pPr(); pPr.set("algn", "r")
    fld = etree.SubElement(p._p, qn("a:fld"), id="{" + str(uuid.uuid4()).upper() + "}", type="slidenum")
    rPr = etree.SubElement(fld, qn("a:rPr"), lang="es-ES", sz="900")
    sf = etree.SubElement(rPr, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr"), val=color)
    etree.SubElement(rPr, qn("a:latin"), typeface=FONT)
    t = etree.SubElement(fld, qn("a:t")); t.text = "‹#›"
    return tb
