"""Tipos de diapositiva comerciales IAG Transform. Cada `build_<kind>(deck, spec)` crea una diapositiva a partir
de un diccionario JSON (ver references/spec_schema.md). Todos los textos vienen del spec; aquí solo hay diseño."""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.oxml.ns import qn

import iag_prims as P
from iag_theme import (AQUA, CREAM, G_BADGE, G_CARD_A, G_CARD_B, G_CARD_C, G_CARD_D, G_CHIP, G_CTA, G_PANEL, GREEN,
                       GREEN_DARK, NAVY, ORANGE, ORANGE_AMBER, ORANGE_DARK, ORANGE_LIGHT, PEACH, SH, SLATE, SW, WHITE,
                       fit_size, skill_root, template_path, text_height, text_width, wrap_lines)

SEC_COLORS = [[(0, ORANGE_LIGHT), (100, ORANGE)], [(0, ORANGE), (100, ORANGE_DARK)], [(0, "4B6778"), (100, NAVY)],
              [(0, ORANGE_AMBER), (100, ORANGE)], [(0, "334652"), (100, ORANGE)]]
STEEL_ = "4B6778"
GREY_ = "819095"
TONES = [G_CARD_A, G_CARD_B, G_CARD_C, G_CARD_D]
GLASS = [(0, WHITE, 20), (100, WHITE, 8)]
GLASS_ROW = [(0, WHITE, 16), (100, WHITE, 6)]
X0, X1 = 28.0, 932.0           # márgenes de contenido
CW = X1 - X0                   # 904


class Deck:
    def __init__(self, template: Path | None = None, screens_dir: Path | None = None, tool_name: str = ""):
        template = template or template_path()
        self.prs = Presentation(str(template))
        self.screens = Path(screens_dir) if screens_dir else None
        self.tool_name = tool_name
        self.warnings: list[str] = []
        self.section_label = ""
        self.section_idx = -1
        self.sections: list[str] = []      # secciones de contenido, en orden (para el tracker)
        self.n = 0
        self._layouts = {l.name: l for l in self.prs.slide_layouts}

    # ------------------------------------------------------------- utilidades
    def warn(self, msg: str):
        self.warnings.append(f"[diap. {self.n}] {msg}")

    def img(self, ref, crop=None):
        """Resuelve una imagen del spec (ruta absoluta o relativa a screens_dir). `crop`=[x0,y0,x1,y1] en % del original
        (zoom a la zona relevante). None si no existe."""
        if not ref:
            return None
        p = Path(ref)
        if not p.is_absolute() and self.screens:
            p = self.screens / ref
        if not p.exists():
            self.warn(f"imagen no encontrada: {ref}")
            return None
        if crop:
            from PIL import Image
            im = Image.open(p).convert("RGB")
            w, h = im.size
            x0, y0, x1, y1 = crop
            im = im.crop((int(w * x0 / 100), int(h * y0 / 100), int(w * x1 / 100), int(h * y1 / 100)))
            if im.size[0] > 1800:
                im = im.resize((1800, int(im.size[1] * 1800 / im.size[0])))
            cache = (self.screens or p.parent) / "_crops"
            cache.mkdir(exist_ok=True)
            q = cache / f"{p.stem}_{'_'.join(str(int(c)) for c in crop)}.png"
            im.save(q, optimize=True)
            return q
        return p

    def new_slide(self, layout="Título y objetos", bg="light"):
        self.n += 1
        lay = self._layouts.get(layout) or self.prs.slide_layouts[0]
        s = self.prs.slides.add_slide(lay)
        title_el = s.shapes.title._element if s.shapes.title is not None else None
        for ph in list(s.placeholders):
            if ph._element is not title_el:
                ph._element.getparent().remove(ph._element)
        # el fondo debe quedar DETRÁS del título: se inserta al principio del árbol
        bgshape = P.background(s, bg)
        tree = s.shapes._spTree
        tree.remove(bgshape._element); tree.insert(2, bgshape._element)
        if bg == "light" and self.section_label and self.section_idx >= 0:   # franja lateral con el color de la sección
            bar = P.rect(s, 0, 0, 16, SH, SEC_COLORS[self.section_idx % len(SEC_COLORS)], angle=90, name="Franja de sección")
            tree.remove(bar._element); tree.insert(3, bar._element)
        return s

    def set_title(self, s, text, size=34, color=NAVY, box=(28.25, 13.3, 868.0, 70.9), anchor="m", min_size=22):
        t = s.shapes.title
        x, y, w, h = box
        if self.section_label and color == NAVY and box[1] < 20:   # diapositivas claras: tracker de secciones sobre el título
            self.tracker(s)
            y, h = 32.0, 54.0
        t.left, t.top, t.width, t.height = P.E(x), P.E(y), P.E(w), P.E(h)
        size = fit_size(text, w, h, size, True, min_size)
        if text_height(text, w, size, True) > h + 1:
            self.warn(f"título demasiado largo ({len(text)} car.): '{text[:50]}…'")
        P.fill_text(t.text_frame, [{"runs": [{"text": text, "b": True}]}], size=size, color=color, bold=True, anchor=anchor)
        return t

    def tracker(self, s):
        """Barra de progreso por secciones (arriba): todas visibles, la actual resaltada."""
        names = self.sections or [self.section_label]
        sz, h, gap = 11, 22.0, 6.0
        labs = [f"{i + 1}  {n}" for i, n in enumerate(names)]
        widths = [text_width(l, sz, True) + 26 for l in labs]
        x = X1 - sum(widths) - gap * (len(labs) - 1)
        x = max(X0, x)
        for i, (lab, w) in enumerate(zip(labs, widths)):
            cur = names[i] == self.section_label
            P.shape(s, "round", x, 7, w, h, SEC_COLORS[i % len(SEC_COLORS)] if cur else None, line=None if cur else PEACH, radius=50, angle=45,
                    name=f"Sección {i+1}" + (" (actual)" if cur else ""), text=lab, size=sz, bold=True, color=WHITE if cur else GREY_)
            x += w + gap

    def lead(self, s, text, y=84.0, color=SLATE, size=14, w=868.0):
        if not text:
            return y
        size = fit_size(text, w, 36, size, False, 11)
        h = text_height(text, w, size)
        if h > 37:
            self.warn(f"subtítulo largo (>2 líneas): '{text[:50]}…'")
        P.text(s, 28.25, y, w, h + 2, text, size=size, color=color, name="Subtítulo")
        return y + h + 2

    def finish(self, s, spec, dark=False):
        P.add_slide_number(s, color="FDD9C4" if dark else "819095")
        notes = spec.get("notes")
        src = spec.get("evidence")
        if notes or src:
            body = (notes or "") + (f"\n\nOrigen en el HTML: {src}" if src else "")
            s.notes_slide.notes_text_frame.text = body.strip()
        return s

    def t(self, s, x, y, w, h, text, size=12, min_size=9, bold=False, color=NAVY, align="l", anchor="t", name=None, **kw):
        """Texto que reduce su tamaño hasta caber; avisa si aun así desborda."""
        sz = fit_size(text if isinstance(text, str) else _plain(text), w, h, size, bold, min_size)
        flat = text if isinstance(text, str) else _plain(text)
        if text_height(flat, w, sz, bold) > h + 1.5:
            self.warn(f"texto desborda ({sz}pt, {h:.0f}pt alto): '{flat[:45]}…'")
        return P.text(s, x, y, w, h, text, size=sz, bold=bold, color=color, align=align, anchor=anchor, name=name, **kw)

    def logo(self, s, x, y, w=104, variant="white"):
        p = skill_root() / "assets" / "logos" / f"iag_transform_{variant}.png"
        if p.exists():
            P.picture(s, p, x, y, w, w * 122 / 900, mode="contain", name="Logo IAG Transform")

    def save(self, path):
        self.prs.save(str(path))


def _plain(paras):
    if isinstance(paras, str):
        return paras
    out = []
    for p in paras:
        if isinstance(p, str):
            out.append(p)
        else:
            runs = p.get("runs", p.get("text", "")) if isinstance(p, dict) else p
            out.append(runs if isinstance(runs, str) else "".join(r if isinstance(r, str) else r["text"] for r in runs))
    return "\n".join(out)


def _tone(i):
    return TONES[i % len(TONES)]


# =============================================================== PORTADA
def build_cover(d: Deck, sp):
    s = d.new_slide("Contents Slide", "hero")
    for cx, cy, dia, col, al in ((750, 190, 560, ORANGE, 55), (810, 460, 420, ORANGE_AMBER, 35), (790, 300, 300, ORANGE_AMBER, 45)):
        P.glow(s, cx, cy, dia, col, al)
    eyebrow = (sp.get("eyebrow") or d.tool_name).upper()
    P.pill_auto(s, 40, 96, eyebrow, h=26, size=10)
    title = sp["title"]
    tsz = fit_size(title, 470, 150, 40, True, 28)
    d.set_title(s, title, size=tsz, color=WHITE, box=(40, 130, 470, 150), anchor="t", min_size=28)
    th = text_height(title, 470, tsz, True)
    sub = sp.get("subtitle", "")
    sy = 130 + th + 16
    d.t(s, 40, sy, 440, 100, sub, size=14, color=WHITE, name="Propuesta de valor")
    px = 40.0
    for lab in sp.get("pills", [])[:3]:
        w = text_width(lab, 11, True) + 30
        P.pill(s, px, 404, w, 30, lab, fill=None, line=WHITE, size=11)
        px += w + 10
    # derecha: monograma o captura
    img = d.img(sp.get("image"), sp.get("crop"))
    if img:
        P.browser_window(s, 520, 112, 410, 250, img)
    else:
        mono = sp.get("monogram") or "".join(w[0] for w in d.tool_name.split())[:4].upper() or "IAG"
        msz = 190
        while text_width(mono, msz, True) > 340 and msz > 60:
            msz -= 5
        d.t(s, 560, 120, 380, 250, mono, size=msz, bold=True, color=WHITE, align="c", anchor="m", name="Monograma", min_size=60)
    tiles = sp.get("tiles", [])[:4]
    for i, tl in enumerate(tiles):
        x = 540 + (i % 2) * 190; y = 380 + (i // 2) * 62
        P.shape(s, "round", x, y, 176, 50, GLASS, angle=0, radius=30, name="Tarjeta")
        P.icon_chip(s, tl.get("icon", "sparkles"), x + 8, y + 7, 36)
        d.t(s, x + 54, y + 2, 116, 46, tl["label"], size=13, bold=True, color=WHITE, anchor="m", min_size=10)
    d.logo(s, 40, 488, 104)
    return d.finish(s, sp, dark=True)


# =============================================================== SEPARADOR
def build_section(d: Deck, sp):
    s = d.new_slide("Contents Slide", "section")
    P.glow(s, 830, 370, 620, ORANGE, 50)
    d.set_title(s, sp["title"], size=40, color=WHITE, box=(40, 60, 520, 100), anchor="t", min_size=28)
    th = text_height(sp["title"], 520, fit_size(sp["title"], 520, 100, 40, True, 28), True)
    if sp.get("number"):
        mono = str(sp["number"])
        d.t(s, 560, 60, 380, 300, mono, size=230, bold=True, color=WHITE, align="c", anchor="m", name="Número", min_size=80)
    y = max(186.0, 60 + th + 26)
    if sp.get("subtitle"):
        d.t(s, 40, 60 + th + 6, 520, 40, sp["subtitle"], size=14, color=PEACH)
        y = max(y, 60 + th + 54)
    rows = sp.get("items", [])[:5]
    step = min(58, (500 - y) / max(1, len(rows)))
    for i, it in enumerate(rows):
        yy = y + i * step
        P.shape(s, "round", 40, yy, 520, step - 10, GLASS_ROW, angle=0, radius=30, name="Fila")
        chip = min(38, step - 18)
        P.icon_chip(s, it.get("icon", "check"), 48, yy + (step - 10 - chip) / 2, chip)
        txt = [{"runs": [{"text": it["title"], "b": True}], "size": 15, "color": WHITE}]
        if it.get("text"):
            txt.append({"runs": [it["text"]], "size": 11, "color": PEACH})
        d.t(s, 98, yy, 450, step - 10, txt, size=15, color=WHITE, anchor="m", min_size=10)
    d.logo(s, 40, 500, 90)
    return d.finish(s, sp, dark=True)


# =============================================================== PROBLEMA → PROPUESTA DE VALOR
def build_problem_solution(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = d.lead(s, sp.get("lead"), 84) + 14
    y0 = max(y0, 124)
    groups = sp.get("problems", [])[:4]
    avail = 492 - y0
    gap = 10
    chip_w = 358.0
    csz, ch_, step = 10, 24, 31
    heights, layouts, blocks = [], [], []
    for g in groups:
        x = 0.0; row = 0; pos = []
        for it in g.get("items", []):
            w = text_width(it, csz, True) + 20
            if x + w > chip_w and x > 0:
                row += 1; x = 0
            pos.append((x, row, w)); x += w + 6
        layouts.append(pos)
        blocks.append((row + 1) * step - (step - ch_))
        heights.append(max(84.0, blocks[-1] + 28))
    tot = sum(heights) + gap * (len(groups) - 1)
    if tot < avail and groups:           # reparte el espacio sobrante (máx. +60 por grupo)
        add = min(60.0, (avail - tot) / len(groups))
        heights = [h + add for h in heights]
        tot = sum(heights) + gap * (len(groups) - 1)
    elif tot > avail:
        d.warn(f"grupos del problema ocupan {tot:.0f}pt > {avail:.0f}pt disponibles; reduce ítems")
    yy = y0
    for i, g in enumerate(groups):
        h = heights[i]
        P.card(s, X0, yy, 512, h, name=f"Grupo {g['title']}", radius=10)
        P.shape(s, "round", X0, yy, 134, h, [(0, ORANGE_LIGHT), (100, ORANGE)] if i % 2 == 0 else [(0, ORANGE), (100, ORANGE_DARK)], angle=45, radius=10, name=f"Cabecera {g['title']}")
        P.shape(s, "round", X0 + 12, yy + h / 2 - 18, 36, 36, WHITE, radius=30, name="Icono fondo")
        P.icon(s, g.get("icon", "database"), X0 + 18, yy + h / 2 - 12, 24, tone="o")
        d.t(s, X0 + 54, yy + 6, 76, h - 12, g["title"], size=12, bold=True, color=WHITE, anchor="m", min_size=9)
        oy = yy + (h - blocks[i]) / 2
        for it, (cx, cr, cw) in zip(g.get("items", []), layouts[i]):
            P.shape(s, "round", 172 + cx, oy + cr * step, cw, ch_, CREAM, line=PEACH, radius=50, name=f"Variable {it[:20]}",
                    text=it, size=csz, bold=True, color=ORANGE_DARK)
        yy += h + gap
    # panel derecho
    sol = sp["solution"]
    ph = min(tot if groups else avail, avail)
    P.shape(s, "round", 548, y0, 384, ph, G_PANEL, angle=50, radius=5, name="Panel")
    P.glow(s, 700, y0 + 60, 200, "F99357", 50)
    bw = text_width(sol.get("badge", ""), 10, True) + 30
    if sol.get("badge"):
        P.pill(s, 574, y0 + 20, bw, 26, sol["badge"], size=10)
    hh = 70
    d.t(s, 574, y0 + 56, 332, hh, sol["headline"], size=24, bold=True, color=WHITE, min_size=17)
    hy = y0 + 56 + min(hh, text_height(sol["headline"], 332, fit_size(sol["headline"], 332, hh, 24, True, 17), True)) + 6
    if sol.get("sub"):
        d.t(s, 574, hy, 332, 34, sol["sub"], size=12, color=PEACH)
        hy += 38
    pts = sol.get("points", [])[:4]
    room = y0 + ph - 16 - hy
    ph_pt = min(58.0, (room - 6 * (len(pts) - 1)) / max(1, len(pts)))
    for i, pt in enumerate(pts):
        py = hy + i * (ph_pt + 6)
        P.shape(s, "round", 574, py, 332, ph_pt, ("FFFFFF", 16), radius=18, name="Beneficio")
        c = min(32, ph_pt - 14)
        P.icon_chip(s, pt.get("icon", "check"), 580, py + (ph_pt - c) / 2, c)
        txt = [{"runs": [{"text": pt["title"], "b": True}], "size": 13, "color": WHITE}]
        if pt.get("text"):
            txt.append({"runs": [pt["text"]], "size": 10, "color": PEACH})
        d.t(s, 622, py, 278, ph_pt, txt, size=13, color=WHITE, anchor="m", min_size=9)
    return d.finish(s, sp)


# =============================================================== TARJETAS (visión general / funcionalidades / consideraciones)
def build_cards(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    cards = sp["cards"][:9]
    aside = sp.get("aside")
    gw = CW - (320 if aside else 0)
    n = len(cards)
    if aside:
        cols = 2
    else:
        cols = n if n <= 3 else (2 if n == 4 else 3)
    rows = (n + cols - 1) // cols
    gap = 12
    avail = 492 - y0
    cw = (gw - gap * (cols - 1)) / cols
    ch = min((avail - gap * (rows - 1)) / rows, 170 if rows == 1 else 176 if rows == 2 else 104)
    if rows == 1:
        ch = min(avail, 210)
    horizontal = rows >= 3 or (cw > 400 and ch < 110)
    accent = sp.get("style", "chip")  # chip | gradient
    for i, c in enumerate(cards):
        x = X0 + (i % cols) * (cw + gap); y = y0 + (i // cols) * (ch + gap)
        if accent == "gradient":
            P.shape(s, "round", x, y, cw, ch, _tone(i), angle=45, radius=7, name=f"Tarjeta {c['title'][:20]}")
            tcol, bcol, chipfill = WHITE, WHITE, ("FFFFFF", 25)
        else:
            P.card(s, x, y, cw, ch, radius=9, name=f"Tarjeta {c['title'][:20]}")
            tcol, bcol, chipfill = NAVY, SLATE, None
        if horizontal:
            chip = 44 if ch >= 80 else 36
            P.icon_chip(s, c.get("icon", "sparkles"), x + 14, y + (ch - chip) / 2, chip, fill=chipfill)
            tx, tw = x + 14 + chip + 14, cw - chip - 40
            body = [{"runs": [{"text": c["title"], "b": True}], "size": 15, "color": tcol, "space_after": 3}]
            if c.get("text"):
                body.append({"runs": [c["text"]], "size": 12, "color": bcol})
            d.t(s, tx, y + 6, tw, ch - 12, body, size=14, anchor="m", min_size=9)
        else:
            chip = 44
            P.icon_chip(s, c.get("icon", "sparkles"), x + 16, y + 16, chip, fill=chipfill)
            d.t(s, x + 16, y + 16 + chip + 10, cw - 32, 24, c["title"], size=15, bold=True, color=tcol, min_size=11)
            if c.get("text"):
                ty = y + 16 + chip + 10 + min(24, text_height(c["title"], cw - 32, fit_size(c["title"], cw - 32, 24, 15, True, 11), True)) + 4
                d.t(s, x + 16, ty, cw - 32, y + ch - ty - 10, c["text"], size=13, color=bcol, min_size=9)
    if aside:
        ax = X0 + gw + 20; aw = X1 - ax; ah = avail
        P.shape(s, "round", ax, y0, aw, ah, G_CTA, angle=60, radius=6, name="Panel lateral")
        P.glow(s, ax + aw - 40, y0 + 50, 260, WHITE, 30)
        P.icon_chip(s, aside.get("icon", "download"), ax + 22, y0 + 24, 48, fill=("FFFFFF", 25))
        if aside.get("badge"):
            P.pill(s, ax + 22, y0 + 92, text_width(aside["badge"], 10, True) + 28, 24, aside["badge"], fill=("FFFFFF", 25), size=10)
        hsz = fit_size(aside["headline"], aw - 44, 90, 22, True, 14)
        d.t(s, ax + 22, y0 + 128, aw - 44, 90, aside["headline"], size=22, bold=True, color=WHITE, min_size=14)
        if aside.get("text"):
            ty = y0 + 128 + text_height(aside["headline"], aw - 44, hsz, True) + 12
            d.t(s, ax + 22, ty, aw - 44, y0 + ah - ty - 20, aside["text"], size=13, color=WHITE, min_size=9)
    return d.finish(s, sp)


# =============================================================== FUNCIONALIDAD (captura + llamadas + IO)
def _io_strip(d: Deck, s, y, h, io, x=X0, w=CW):
    items = [("log-in", io.get("inputs_label", "INPUTS"), io.get("inputs")),
             ("file-down", io.get("outputs_label", "OUTPUTS"), io.get("outputs")),
             ("trending-up", io.get("benefit_label", "BENEFIT"), io.get("benefit"))]
    items = [it for it in items if it[2]]
    if not items:
        return
    gap = 12
    cw = (w - gap * (len(items) - 1)) / len(items)
    for i, (ic, lab, val) in enumerate(items):
        xx = x + i * (cw + gap)
        P.card(s, xx, y, cw, h, radius=12, name=f"IO {lab}")
        P.icon_chip(s, ic, xx + 10, y + (h - 34) / 2, 34, fill=[(0, ORANGE_LIGHT), (100, ORANGE)] if i < 2 else [(0, ORANGE), (100, ORANGE_DARK)])
        val_txt = "; ".join(val) if isinstance(val, list) else val
        body = [{"runs": [{"text": lab, "b": True}], "size": 9, "color": ORANGE, "space_after": 1},
                {"runs": [val_txt], "size": 11, "color": NAVY}]
        d.t(s, xx + 54, y + 4, cw - 62, h - 8, body, size=11, anchor="m", min_size=8)


def build_feature(d: Deck, sp):
    """Con captura: panel oscuro + ventana + llamadas numeradas + leyenda. Sin captura: flujo Inputs → Qué hace → Outputs."""
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(112.0, d.lead(s, sp.get("lead"), 84) + 10)
    io = sp.get("io")
    strip_h = 62 if io else 0
    ybot = 496
    area_h = ybot - y0 - (strip_h + 10 if io else 0)
    points = sp.get("points", [])[:4]
    raw = d.img(sp.get("image")) if sp.get("image") else None
    img = None
    if raw:
        from PIL import Image
        pw = 676.0 if points else CW
        win_w = pw - 40
        win_h = area_h - 28
        ph = win_h + 28
        # zona visible de la ventana (descontando marco): proporción objetivo
        tgt = (win_w - 8) / (win_h - 19)
        W0, H0 = Image.open(raw).size
        if sp.get("focus"):            # focus=[x%, y%, ancho%] -> recorte con la proporción de la ventana
            fx, fy, fw = sp["focus"]
            cw_ = W0 * fw / 100; ch_ = cw_ / tgt
            fh = min(100 - fy, ch_ / H0 * 100)
            crop = [fx, fy, fx + fw, fy + fh]
            if fy + ch_ / H0 * 100 > 100.5:
                d.warn(f"focus excede la imagen en vertical ({fy + ch_ / H0 * 100:.0f}%)")
        else:
            crop = sp.get("crop")
        img = d.img(sp["image"], crop)
        crop = crop or [0, 0, 100, 100]
        iw, ih = Image.open(img).size
        P.shape(s, "round", X0, y0, pw, ph, G_PANEL, angle=45, radius=4, name="Escenario")
        P.glow(s, X0 + pw - 80, y0 + 40, 280, "F99357", 35)
        wx, wy = X0 + 20, y0 + 14
        ix, iy, iw_, ih_ = P.browser_window(s, wx, wy, win_w, win_h, img)
        ir, tr = iw / ih, iw_ / ih_
        # parte visible (cover anclado arriba): si la imagen es más ancha se recorta centrada en horizontal; si es más alta, por abajo
        vx0, vw = (0.0, 1.0) if ir <= tr else ((1 - tr / ir) / 2, tr / ir)
        vh = 1.0 if ir > tr else ir / tr
        if ir > tr * 1.08 or ir < tr * 0.92:
            d.warn(f"la captura se recorta para encajar en la ventana (aspecto {ir:.2f} vs {tr:.2f}); usa `focus` o `crop`")
        cx0, cy0, cx1, cy1 = crop
        for c in sp.get("callouts", []):
            # c.x, c.y: % de la imagen TAL COMO SE VE (tras focus/crop) → % de la parte visible en la ventana
            ox = c["x"] / 100; oy = c["y"] / 100
            dx = (ox - vx0) / vw; dy = oy / vh
            if not (0 <= dx <= 1 and 0 <= dy <= 1):
                d.warn(f"llamada {c['n']} queda fuera de la parte visible de la captura (x={c['x']}%, y={c['y']}%)")
                continue
            P.number_dot(s, ix + iw_ * dx - 11, iy + ih_ * dy - 11, 22, c["n"])
        if points:
            lx = X0 + pw + 18; lw = X1 - lx
            numbered = bool(sp.get("callouts"))
            slot = min(ph / len(points), 120)
            for i, pt in enumerate(points):
                yy = y0 + i * slot
                if numbered:
                    P.shape(s, "ellipse", lx, yy + 2, 30, 30, [(0, ORANGE_LIGHT), (100, ORANGE_DARK)], angle=45, name=f"Nº {i+1}",
                            text=str(pt.get("n", i + 1)), size=13, bold=True, color=WHITE)
                else:
                    P.icon_chip(s, pt.get("icon", "check"), lx, yy + 2, 30)
                body = [{"runs": [{"text": pt["title"], "b": True}], "size": 13, "color": NAVY, "space_after": 2}]
                if pt.get("text"):
                    body.append({"runs": [pt["text"]], "size": 11, "color": SLATE})
                d.t(s, lx + 40, yy, lw - 40, slot - 10, body, size=13, min_size=9)
                if i < len(points) - 1:
                    P.rect(s, lx, yy + slot - 6, lw, 1, PEACH, name="Separador")
        content_bottom = y0 + ph
    else:
        # sin captura: tres columnas Inputs → qué hace → Outputs
        io = io or {}
        colh = area_h
        cw1, cw2 = 250.0, 316.0
        gap = (CW - 2 * cw1 - cw2) / 2
        x1, x2, x3 = X0, X0 + cw1 + gap, X0 + cw1 + gap + cw2 + gap
        for x, lab, items, ic in ((x1, io.get("inputs_label", "INPUTS"), io.get("inputs_list") or [], "log-in"),
                                  (x3, io.get("outputs_label", "OUTPUTS"), io.get("outputs_list") or [], "file-down")):
            P.card(s, x, y0, cw1, colh, radius=6, name=f"Columna {lab}")
            P.icon_chip(s, ic, x + 16, y0 + 16, 36)
            d.t(s, x + 62, y0 + 16, cw1 - 76, 36, lab, size=12, bold=True, color=ORANGE, anchor="m")
            paras = [{"runs": [it], "bullet": True, "space_after": 6} for it in items[:7]]
            d.t(s, x + 16, y0 + 68, cw1 - 32, colh - 80, paras, size=12, color=NAVY, min_size=9)
        P.shape(s, "round", x2, y0, cw2, colh, G_PANEL, angle=50, radius=5, name="Qué hace")
        P.glow(s, x2 + cw2 - 40, y0 + 40, 220, "F99357", 45)
        if sp.get("badge"):
            P.pill(s, x2 + 20, y0 + 18, text_width(sp["badge"], 10, True) + 28, 24, sp["badge"], size=10)
        d.t(s, x2 + 20, y0 + 54, cw2 - 40, 70, sp.get("headline", sp["title"]), size=21, bold=True, color=WHITE, min_size=14)
        paras = [{"runs": [{"text": pt["title"] + (": " if pt.get("text") else ""), "b": True}, pt.get("text", "")], "bullet": True, "space_after": 6, "color": WHITE}
                 for pt in points]
        d.t(s, x2 + 20, y0 + 132, cw2 - 40, colh - 148, paras, size=12, color=WHITE, min_size=9, bullet_color=ORANGE_AMBER)
        for ax in (x1 + cw1 + gap / 2, x2 + cw2 + gap / 2):
            P.icon(s, "arrow-right", ax - 9, y0 + colh / 2 - 9, 18, tone="o")
        content_bottom = y0 + colh
    if io and (img or io.get("inputs") or io.get("outputs") or io.get("benefit")):
        sy = max(content_bottom + 10, ybot - strip_h) if img else content_bottom + 10
        sy = min(sy, ybot - strip_h)
        _io_strip(d, s, sy, strip_h, io)
    elif io and not img and io.get("benefit"):
        _io_strip(d, s, content_bottom + 10, strip_h, {"benefit": io["benefit"]})
    return d.finish(s, sp)


# =============================================================== BANDAS (resultados / extras) con capturas pequeñas
def build_bands(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(112.0, d.lead(s, sp.get("lead"), 84) + 12)
    rows = sp["rows"][:4]
    gap = 8
    h = min(124.0, (494 - y0 - gap * (len(rows) - 1)) / len(rows))
    for i, r in enumerate(rows):
        y = y0 + i * (h + gap)
        P.card(s, X0, y, CW, h, radius=9, name=f"Banda {r['title'][:20]}")
        hdr = [[(0, ORANGE_LIGHT), (100, ORANGE)], [(0, ORANGE), (100, ORANGE_DARK)], [(0, "334652"), (100, ORANGE)], G_CARD_B][i % 4]
        P.shape(s, "round", X0, y, 200, h, hdr, angle=45, radius=9, name=f"Cabecera {r['title'][:20]}")
        P.shape(s, "round", X0 + 14, y + h / 2 - 22, 44, 44, WHITE, radius=30, name="Icono fondo")
        P.icon(s, r.get("icon", "chart-line"), X0 + 14 + 8, y + h / 2 - 14, 28, tone="o")
        d.t(s, X0 + 66, y + 8, 128, h - 16, r["title"], size=15, bold=True, color=WHITE, anchor="m", min_size=10)
        img = d.img(r.get("image"), r.get("crop"))
        txt_w = 210 if img else 640
        d.t(s, X0 + 216, y + 8, txt_w + (0 if img else 40), h - 16, r.get("text", ""), size=11, color=SLATE, anchor="m", min_size=9)
        if img:
            fx, fw = X0 + 442, CW - 442 - 12
            P.shape(s, "round", fx, y + 8, fw, h - 16, CREAM, radius=6, name="Marco")
            P.browser_window(s, fx + 14, y + 14, fw - 28, h - 28, img, bar=10)
    return d.finish(s, sp)


# =============================================================== FLUJO DE TRABAJO
def build_flow(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    steps = sp["steps"][:6]
    n = len(steps)
    gap = 6
    sw = (CW - gap * (n - 1)) / n
    hh = 52
    foot = sp.get("footer")
    ybot = 492 - (58 if foot else 0)
    for i, st in enumerate(steps):
        x = X0 + i * (sw + gap)
        P.shape(s, "pentagon" if i == 0 else "chevron", x, y0, sw + (0 if i == n - 1 else 10), hh,
                [(0, ORANGE_LIGHT), (100, ORANGE)] if i % 2 == 0 else [(0, ORANGE), (100, ORANGE_DARK)], angle=0, name=f"Paso {i+1}")
        P.shape(s, "ellipse", x + (10 if i == 0 else 22), y0 + 11, 30, 30, WHITE, name=f"Nº {i+1}", text=f"{i+1:02d}", size=11, bold=True, color=ORANGE)
        d.t(s, x + (46 if i == 0 else 58), y0 + 4, sw - 80, hh - 8, st["title"], size=14, bold=True, color=WHITE, anchor="m", min_size=9)
    cy = y0 + hh + 14
    ch = ybot - cy
    for i, st in enumerate(steps):
        x = X0 + i * (sw + gap)
        P.card(s, x, cy, sw, ch, radius=6, name=f"Detalle {i+1}")
        P.icon_chip(s, st.get("icon", "check"), x + 14, cy + 16, 46)
        tail = 84 if (st.get("input") and st.get("output")) else 44
        d.t(s, x + 14, cy + 74, sw - 28, ch - 74 - tail - 8, st.get("text", ""), size=13, color=SLATE, min_size=9)
        ty = cy + ch - tail - 4
        P.rect(s, x + 14, ty - 8, sw - 28, 1, PEACH, name="Separador")
        for lab, key, col in (("IN", "input", ORANGE), ("OUT", "output", GREEN_DARK)):
            if st.get(key):
                P.pill(s, x + 14, ty + 3, 32, 16, lab, fill=col, size=9, angle=0)
                d.t(s, x + 54, ty, sw - 66, 36, st[key], size=11, color=NAVY, min_size=8, bold=True)
                ty += 40
    if foot:
        fy = ybot + 12
        P.shape(s, "round", X0, fy, CW, 46, [(0, NAVY), (100, "334652")], angle=0, radius=30, name="Banda final")
        P.icon_chip(s, foot.get("icon", "refresh-cw"), X0 + 10, fy + 5, 36)
        d.t(s, X0 + 58, fy, CW - 74, 46, foot["text"], size=13, bold=True, color=WHITE, anchor="m", min_size=9)
    return d.finish(s, sp)


# =============================================================== PESTAÑAS / COLUMNAS GRADIENTE
def build_tabs(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    cols = sp["columns"][:5]
    n = len(cols)
    gap = 12
    w = (CW - gap * (n - 1)) / n
    h = min(366.0, 494 - y0)
    k = 1.3 if n <= 3 else 1.0   # pocas columnas: tipografía mayor
    for i, c in enumerate(cols):
        x = X0 + i * (w + gap)
        P.shape(s, "round", x, y0, w, h, _tone(i), angle=70, radius=7, name=f"Columna {c['title'][:20]}")
        yy = y0 + 14
        if c.get("icon"):
            P.icon_chip(s, c["icon"], x + 14, yy, int(44 * k), fill=("FFFFFF", 25))
            yy += int(56 * k)
        else:
            d.t(s, x + 14, yy, w - 28, 48, f"{i+1:02d}", size=34, bold=True, color=WHITE)
            yy += 54
        tsz = fit_size(c["title"], w - 28, 54, 19 * k, True, 12)
        d.t(s, x + 14, yy, w - 28, 54, c["title"], size=19 * k, bold=True, color=WHITE, min_size=12)
        yy += min(54, text_height(c["title"], w - 28, tsz, True)) + 4
        if c.get("subtitle"):
            d.t(s, x + 14, yy, w - 28, 40, c["subtitle"], size=12 * k, bold=True, color=PEACH, min_size=9)
            yy += min(40, text_height(c["subtitle"], w - 28, fit_size(c["subtitle"], w - 28, 40, 12 * k, True, 9), True)) + 8
        paras = [{"runs": [b], "bullet": True, "space_after": 9 * k} for b in c.get("bullets", [])[:6]]
        d.t(s, x + 14, yy + 4, w - 28, y0 + h - yy - 18, paras, size=13 * k, color=WHITE, min_size=9, bullet_color=WHITE)
    return d.finish(s, sp)


# =============================================================== IA
def build_ai(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    ph = 494 - y0
    P.shape(s, "round", X0, y0, 456, ph, G_PANEL, angle=50, radius=4, name="Panel chat")
    P.glow(s, X0 + 380, y0 + 60, 260, "F99357", 40)
    wx, wy, ww, wh = X0 + 22, y0 + 22, 412, ph - 44
    img = d.img(sp.get("image"), sp.get("crop"))
    if img:
        P.browser_window(s, wx, wy, ww, wh, img)
        msgs = []
    else:
        msgs = sp.get("chat", [])[:4]
    if not img:
        P.shape(s, "round", wx, wy, ww, wh, "FFFFFF", radius=3, name="Ventana chat")
        P.shape(s, "round", wx, wy, ww, 36, NAVY, radius=18, name="Cabecera chat")
        P.rect(s, wx, wy + 24, ww, 12, NAVY, name="Cabecera chat 2")
        P.icon_chip(s, "sparkles", wx + 10, wy + 5, 26, radius=30)
        d.t(s, wx + 44, wy + 4, ww - 60, 28, sp.get("chat_title", "Assistant"), size=12, bold=True, color=WHITE, anchor="m")
    my = wy + 48
    avail = wy + wh - 12 - my
    for m in msgs:
        user = m["role"] == "user"
        mw = 300.0
        sz = 11
        th = text_height(m["text"], mw - 24, sz) + 18
        x = wx + ww - mw - 12 if user else wx + 12
        P.shape(s, "round", x, my, mw, th, G_BADGE if user else (CREAM), line=None if user else PEACH, radius=16, angle=30,
                name="Mensaje usuario" if user else "Mensaje asistente")
        d.t(s, x + 12, my + 8, mw - 24, th - 12, m["text"], size=sz, color=WHITE if user else NAVY, min_size=8)
        my += th + 10
    if msgs and my > wy + wh:
        d.warn(f"el chat de ejemplo excede el panel ({my - (wy + wh):.0f}pt); acorta los mensajes")
    # tarjetas derecha
    cards = sp["cards"][:4]
    rx = X0 + 456 + 18; rw = X1 - rx
    gap = 10
    ch = min(100.0, (ph - gap * (len(cards) - 1)) / len(cards))
    for i, c in enumerate(cards):
        y = y0 + i * (ch + gap)
        P.card(s, rx, y, rw, ch, radius=9, name=f"Tarjeta IA {c['title'][:20]}")
        P.icon_chip(s, c.get("icon", "sparkles"), rx + 14, y + (ch - 44) / 2, 44, fill=[G_CHIP, [(0, ORANGE), (100, ORANGE_DARK)], G_CARD_D, G_CARD_B][i % 4])
        body = []
        if c.get("tag"):
            body.append({"runs": [{"text": c["tag"].upper(), "b": True}], "size": 9, "color": ORANGE, "space_after": 1})
        body.append({"runs": [{"text": c["title"], "b": True}], "size": 14, "color": NAVY, "space_after": 2})
        if c.get("text"):
            body.append({"runs": [c["text"]], "size": 11, "color": SLATE})
        d.t(s, rx + 72, y + 4, rw - 86, ch - 8, body, size=14, anchor="m", min_size=8)
    return d.finish(s, sp)


# =============================================================== CIERRE
def build_closing(d: Deck, sp):
    s = d.new_slide("Contents Slide", "hero")
    for cx, cy, dia, col, al in ((780, 150, 600, ORANGE, 50), (200, 520, 420, ORANGE_AMBER, 28)):
        P.glow(s, cx, cy, dia, col, al)
    cta = sp.get("cta")
    tw = 470 if cta else 620
    d.set_title(s, sp["title"], size=38, color=WHITE, box=(60, 70, tw, 130), anchor="t", min_size=26)
    th = text_height(sp["title"], tw, fit_size(sp["title"], tw, 130, 38, True, 26), True)
    y = 70 + th + 14
    if sp.get("subtitle"):
        d.t(s, 60, y, min(tw, 440), 60, sp["subtitle"], size=15, color=PEACH)
        y += 70
    pts = sp.get("points", [])[:4]
    y = max(y, 230)
    step = min(62, (470 - y) / max(1, len(pts)))
    pw = 440 if cta else 600
    for i, pt in enumerate(pts):
        yy = y + i * step
        P.shape(s, "round", 60, yy, pw, step - 10, GLASS_ROW, angle=0, radius=30, name="Punto")
        c = min(38, step - 18)
        P.icon_chip(s, pt.get("icon", "check"), 68, yy + (step - 10 - c) / 2, c)
        txt = [{"runs": [{"text": pt["title"], "b": True}], "size": 15, "color": WHITE}]
        if pt.get("text"):
            txt.append({"runs": [pt["text"]], "size": 11, "color": PEACH})
        d.t(s, 118, yy, pw - 70, step - 10, txt, size=15, color=WHITE, anchor="m", min_size=9)
    if cta:
        P.shape(s, "round", 560, 140, 340, 280, GLASS, angle=60, radius=6, name="Tarjeta CTA")
        P.icon_chip(s, cta.get("icon", "message-square-text"), 584, 162, 48)
        d.t(s, 584, 224, 292, 70, cta["title"], size=24, bold=True, color=WHITE, min_size=16)
        d.t(s, 584, 232 + min(70, text_height(cta["title"], 292, fit_size(cta["title"], 292, 70, 24, True, 16), True)), 292, 70, cta.get("text", ""), size=13, color=PEACH, min_size=9)
        lines = [l for l in cta.get("contact", []) if l]
        if lines:
            P.pill(s, 584, 354, 292, 34, " · ".join(lines)[:60], fill=G_CTA, size=12)
    d.logo(s, 60, 492, 120)
    return d.finish(s, sp, dark=True)


# =============================================================== helper: captura en ventana con recorte automático
def _shot(d: Deck, s, sp, x, y, w, h):
    """Ventana de navegador con `image` + `focus`/`crop` + `callouts`. Devuelve True si se dibujó."""
    from PIL import Image
    if not sp.get("image"):
        return False
    raw = d.img(sp["image"])
    if not raw:
        return False
    tgt = (w - 8) / (h - 19)
    W0, H0 = Image.open(raw).size
    if sp.get("focus"):
        fx, fy, fw = sp["focus"]
        ch_ = (W0 * fw / 100) / tgt
        crop = [fx, fy, fx + fw, min(100, fy + ch_ / H0 * 100)]
    else:
        crop = sp.get("crop")
    img = d.img(sp["image"], crop)
    iw, ih = Image.open(img).size
    ix, iy, iw_, ih_ = P.browser_window(s, x, y, w, h, img)
    ir, tr = iw / ih, iw_ / ih_
    vx0, vw = (0.0, 1.0) if ir <= tr else ((1 - tr / ir) / 2, tr / ir)
    vh = 1.0 if ir > tr else ir / tr
    for c in sp.get("callouts", []):
        dx = (c["x"] / 100 - vx0) / vw; dy = c["y"] / 100 / vh
        if 0 <= dx <= 1 and 0 <= dy <= 1:
            P.number_dot(s, ix + iw_ * dx - 11, iy + ih_ * dy - 11, 22, c["n"])
        else:
            d.warn(f"llamada {c['n']} fuera de la parte visible")
    return True


# =============================================================== ANTES / DESPUÉS
def build_before_after(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    h = 492 - y0
    b, a = sp["before"], sp["after"]
    P.card(s, X0, y0, 420, h, radius=4, name="Antes")
    P.pill(s, X0 + 22, y0 + 20, text_width(b["label"], 10, True) + 30, 26, b["label"], fill=[(0, "819095"), (100, STEEL_)], size=10)
    d.t(s, X0 + 22, y0 + 58, 376, 62, b["headline"], size=21, bold=True, color=NAVY, min_size=15)
    P.shape(s, "round", 512, y0, 420, h, G_PANEL, angle=50, radius=4, name="Después")
    P.glow(s, 860, y0 + 50, 220, "F99357", 45)
    P.pill(s, 534, y0 + 20, text_width(a["label"], 10, True) + 30, 26, a["label"], size=10)
    d.t(s, 534, y0 + 58, 376, 62, a["headline"], size=21, bold=True, color=WHITE, min_size=15)
    for side, col in ((b, "before"), (a, "after")):
        pts = side["points"][:5]
        top = y0 + 132
        step = min(64.0, (y0 + h - 18 - top) / max(1, len(pts)))
        x = X0 + 22 if col == "before" else 534
        wtx = 376 - 52
        for i, pt in enumerate(pts):
            yy = top + i * step
            if col == "before":
                P.shape(s, "ellipse", x, yy + 2, 34, 34, "F3F6F6", name="Marca", text="×", size=18, bold=True, color="819095")
                d.t(s, x + 48, yy, wtx, step - 6, pt, size=13, color=SLATE, anchor="m", min_size=9)
            else:
                P.icon_chip(s, "check", x, yy + 2, 34)
                d.t(s, x + 48, yy, wtx, step - 6, pt, size=13, color=WHITE, anchor="m", min_size=9)
    P.shape(s, "ellipse", 458, y0 + h / 2 - 22, 44, 44, G_CHIP, line=WHITE, line_w=2, angle=45, name="Flecha")
    P.icon(s, "arrow-right", 468, y0 + h / 2 - 12, 24)
    return d.finish(s, sp)


# =============================================================== CIFRAS CLAVE
def build_kpis(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    ks = sp["kpis"][:4]
    n = len(ks)
    gap = 14
    w = (CW - gap * (n - 1)) / n
    foot = sp.get("footer")
    h = min(300.0, 492 - y0 - (66 if foot else 0))
    for i, k in enumerate(ks):
        x = X0 + i * (w + gap)
        P.card(s, x, y0, w, h, radius=5, name=f"Cifra {k['label'][:18]}")
        P.rect(s, x + 20, y0 + 20, 36, 4, ORANGE, name="Acento")
        vs = fit_size(str(k["value"]), w - 40, 70, 58, True, 28)
        d.t(s, x + 20, y0 + 36, w - 40, 72, str(k["value"]), size=vs, bold=True, color=ORANGE, min_size=28, anchor="m")
        d.t(s, x + 20, y0 + 118, w - 40, 44, k["label"], size=16, bold=True, color=NAVY, min_size=11)
        if k.get("text"):
            d.t(s, x + 20, y0 + 168, w - 40, h - 184, k["text"], size=12.5, color=SLATE, min_size=9)
    if foot:
        fy = y0 + h + 14
        P.shape(s, "round", X0, fy, CW, 50, [(0, NAVY), (100, "334652")], angle=0, radius=30, name="Banda final")
        P.icon_chip(s, foot.get("icon", "sparkles"), X0 + 10, fy + 7, 36)
        d.t(s, X0 + 58, fy, CW - 74, 50, foot["text"], size=14, bold=True, color=WHITE, anchor="m", min_size=9)
    return d.finish(s, sp)


# =============================================================== CAPTURA A TODO ANCHO
def build_fullshot(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(112.0, d.lead(s, sp.get("lead"), 84) + 10)
    pts = sp.get("points", [])[:3]
    strip = 74 if pts else 0
    ph = 496 - y0 - (strip + 12 if pts else 0)
    P.shape(s, "round", X0, y0, CW, ph, G_PANEL, angle=40, radius=3, name="Escenario")
    P.glow(s, X1 - 90, y0 + 40, 300, "F99357", 35)
    if not _shot(d, s, sp, X0 + 22, y0 + 14, CW - 44, ph - 28):
        d.warn("fullshot sin imagen")
    if pts:
        gap = 12
        w = (CW - gap * (len(pts) - 1)) / len(pts)
        for i, pt in enumerate(pts):
            x = X0 + i * (w + gap); y = y0 + ph + 12
            P.card(s, x, y, w, strip, radius=10, name=f"Pie {pt['title'][:18]}")
            P.icon_chip(s, pt.get("icon", "check"), x + 12, y + (strip - 38) / 2, 38)
            body = [{"runs": [{"text": pt["title"], "b": True}], "size": 13, "color": NAVY, "space_after": 1}]
            if pt.get("text"):
                body.append({"runs": [pt["text"]], "size": 11, "color": SLATE})
            d.t(s, x + 60, y + 4, w - 70, strip - 8, body, size=13, anchor="m", min_size=8)
    return d.finish(s, sp)


# =============================================================== GALERÍA DE RESULTADOS
def build_gallery(d: Deck, sp):
    s = d.new_slide()
    d.set_title(s, sp["title"], size=34)
    y0 = max(124.0, d.lead(s, sp.get("lead"), 84) + 14)
    items = sp["items"][:3]
    n = len(items)
    gap = 14
    w = (CW - gap * (n - 1)) / n
    h = 492 - y0
    for i, it in enumerate(items):
        x = X0 + i * (w + gap)
        P.card(s, x, y0, w, h, radius=4, name=f"Galería {it['title'][:18]}")
        P.shape(s, "round", x + 8, y0 + 8, w - 16, h - 112, G_PANEL if i % 2 == 0 else G_CARD_D, angle=45, radius=4, name="Marco")
        _shot(d, s, {**it}, x + 16, y0 + 16, w - 32, h - 128)
        P.icon_chip(s, it.get("icon", "chart-column"), x + 14, y0 + h - 92, 34)
        d.t(s, x + 58, y0 + h - 94, w - 72, 36, it["title"], size=14, bold=True, color=NAVY, anchor="m", min_size=10)
        d.t(s, x + 14, y0 + h - 52, w - 28, 44, it.get("text", ""), size=11.5, color=SLATE, min_size=8)
    return d.finish(s, sp)


# =============================================================== ONE SLIDE DE VENTA (primera diapositiva)
def _pitch_title(d: Deck, s, title, highlight, box):
    """Titular con una parte resaltada en ámbar (una sola diapositiva de marketing: el gancho)."""
    x, y, w, h = box
    t = s.shapes.title
    t.left, t.top, t.width, t.height = P.E(x), P.E(y), P.E(w), P.E(h)
    sz = fit_size(title, w, h, 40, True, 26)
    if text_height(title, w, sz, True) > h + 1:
        d.warn(f"titular demasiado largo ({len(title)} car.): '{title[:50]}…'")
    runs = [{"text": title, "b": True}]
    if highlight and highlight in title:
        a, b = title.split(highlight, 1)
        warm = int(ORANGE[0:2], 16) - int(ORANGE[4:6], 16) > 60                 # orange / peach: amber highlight; cool accents (slate, steel): white on a peach-tinted line
        hl, rest = (ORANGE_AMBER, WHITE) if warm else (WHITE, PEACH)
        runs = [r for r in ({"text": a, "b": True, "color": rest}, {"text": highlight, "b": True, "color": hl}, {"text": b, "b": True, "color": rest}) if r["text"]]
    P.fill_text(t.text_frame, [{"runs": runs}], size=sz, color=WHITE, bold=True, anchor="t")
    return text_height(title, w, sz, True)


def build_pitch(d: Deck, sp):
    """ONE SLIDE para vender la herramienta (va antes de la portada): gancho + problemas del «Why» → propuesta de la herramienta
    (+ captura opcional) + 3 resultados. Campos: eyebrow, title, highlight?, subtitle, problems[≤4]{icon,title,text?}, problems_label?,
    solution{label,headline,points[≤4]{icon,title,text?}}, image?+focus|crop, punch[≤3]{icon,label}."""
    s = d.new_slide("Contents Slide", "hero")
    for cx, cy, dia, col, al in ((790, 150, 640, ORANGE, 55), (110, 520, 480, ORANGE_AMBER, 30), (470, 330, 380, ORANGE_AMBER, 20)):
        P.glow(s, cx, cy, dia, col, al)
    P.pill_auto(s, 40, 22, (sp.get("eyebrow") or d.tool_name).upper(), h=24, size=10)
    d.logo(s, 820, 24, 100)
    title = sp["title"]
    th = _pitch_title(d, s, title, sp.get("highlight"), (40, 54, 880, 96))
    y = 54 + th + 8
    if sp.get("subtitle"):
        d.t(s, 40, y, 760, 36, sp["subtitle"], size=14, color=PEACH, min_size=11, name="Subtítulo")
        y += 42
    y0 = max(176.0, y + 6)
    yb = 448.0                                   # base de los paneles; debajo, la franja de resultados
    h = yb - y0
    # ---- izquierda: el reto (cristal oscuro, iconos grises)
    probs = sp.get("problems", [])[:4]
    LW = 352
    P.pill(s, 40, y0, text_width(sp.get("problems_label", "THE CHALLENGE"), 10, True) + 30, 24, sp.get("problems_label", "THE CHALLENGE"),
           fill=[(0, "819095"), (100, STEEL_)], size=10)
    top = y0 + 34
    step = (yb - top) / max(1, len(probs))
    for i, pb in enumerate(probs):
        yy = top + i * step
        P.shape(s, "round", 40, yy, LW, step - 8, GLASS_ROW, angle=0, radius=30, name="Reto")
        c = min(34, step - 20)
        P.icon_chip(s, pb.get("icon", "triangle-alert"), 48, yy + (step - 8 - c) / 2, c, fill=[(0, "819095"), (100, STEEL_)])
        txt = [{"runs": [{"text": pb["title"], "b": True}], "size": 12.5, "color": WHITE}]
        if pb.get("text"):
            txt.append({"runs": [pb["text"]], "size": 10, "color": PEACH})
        d.t(s, 48 + c + 10, yy, LW - c - 28, step - 8, txt, size=12.5, color=WHITE, anchor="m", min_size=9)
    # ---- centro: flecha
    cx = 40 + LW + 24
    P.glow(s, cx, y0 + h / 2, 120, ORANGE_AMBER, 45)
    P.shape(s, "ellipse", cx - 23, y0 + h / 2 - 23, 46, 46, G_CHIP, line=WHITE, line_w=2, angle=45, name="Flecha")
    P.icon(s, "arrow-right", cx - 13, y0 + h / 2 - 13, 26)
    # ---- derecha: la propuesta (tarjeta clara que destaca sobre el fondo oscuro)
    sol = sp["solution"]
    px, pw = cx + 24, 920 - (cx + 24)
    P.shape(s, "round", px, y0, pw, h, WHITE, radius=4, name="Propuesta", shadow=True)
    P.shape(s, "round", px, y0, pw, 8, G_CTA, radius=50, angle=0, name="Cinta")
    img = sp.get("image")
    cw = pw - 40 - (196 if img else 0)
    P.pill_auto(s, px + 20, y0 + 20, sol.get("label", "WITH THE TOOL").upper(), h=24, size=10)
    d.t(s, px + 20, y0 + 50, cw, 44, sol["headline"], size=18, bold=True, color=NAVY, min_size=13, name="Titular propuesta")
    pts = sol.get("points", [])[:4]
    ptop = y0 + 100
    if img:
        _shot(d, s, sp, px + pw - 20 - 176, y0 + 20, 176, h - 40)
        step2 = (yb - 12 - ptop) / max(1, len(pts))
        for i, pt in enumerate(pts):
            yy = ptop + i * step2
            c = min(30, step2 - 6)
            P.icon_chip(s, pt.get("icon", "check"), px + 20, yy + (step2 - c) / 2, c)
            txt = [{"runs": [{"text": pt["title"], "b": True}], "size": 11.5, "color": NAVY}]
            if pt.get("text") and step2 >= 30:
                txt.append({"runs": [pt["text"]], "size": 9.5, "color": SLATE})
            d.t(s, px + 20 + c + 10, yy, cw - c - 10, step2 - 2, txt, size=11.5, color=NAVY, anchor="m", min_size=9)
    else:
        cols = 2
        cwid = (pw - 40 - 16) / cols
        rows = (len(pts) + cols - 1) // cols
        rh = (yb - 14 - ptop) / max(1, rows)
        for i, pt in enumerate(pts):
            xx = px + 20 + (i % cols) * (cwid + 16)
            yy = ptop + (i // cols) * rh
            c = 34
            P.icon_chip(s, pt.get("icon", "check"), xx, yy + 2, c)
            txt = [{"runs": [{"text": pt["title"], "b": True}], "size": 12.5, "color": NAVY}]
            if pt.get("text"):
                txt.append({"runs": [pt["text"]], "size": 10, "color": SLATE})
            d.t(s, xx + c + 10, yy, cwid - c - 10, rh - 6, txt, size=12.5, color=NAVY, min_size=9)
    # ---- franja inferior: tres resultados en grande
    punch = sp.get("punch", [])[:3]
    if punch:
        gap = 12.0
        w3 = (880 - gap * (len(punch) - 1)) / len(punch)
        for i, pu in enumerate(punch):
            xx = 40 + i * (w3 + gap)
            P.shape(s, "round", xx, 460, w3, 40, WHITE, radius=50, angle=0, name="Resultado")
            P.icon_chip(s, pu.get("icon", "check"), xx + 6, 466, 28, radius=50)
            d.t(s, xx + 44, 460, w3 - 58, 40, pu["label"], size=14, bold=True, color=NAVY, anchor="m", min_size=10)
    tree = s.shapes._spTree                       # el titular (marcador de posición) va por encima de los resplandores
    tel = s.shapes.title._element
    tree.remove(tel); tree.append(tel)
    return d.finish(s, sp, dark=True)



BUILDERS = {
    "cover": build_cover, "section": build_section, "problem_solution": build_problem_solution,
    "cards": build_cards, "feature": build_feature, "bands": build_bands, "flow": build_flow,
    "tabs": build_tabs, "ai": build_ai, "closing": build_closing,
    "before_after": build_before_after, "kpis": build_kpis, "fullshot": build_fullshot, "gallery": build_gallery, "pitch": build_pitch,
}
