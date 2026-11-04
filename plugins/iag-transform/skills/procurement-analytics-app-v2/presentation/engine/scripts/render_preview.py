#!/usr/bin/env python3
"""Previsualizador aproximado de un .pptx -> PNG por diapositiva, en Python puro (PIL + numpy).
No requiere PowerPoint ni LibreOffice; funciona en Windows/macOS/Linux. Dibuja formas, degradados (con alfa),
imágenes (con recorte) y texto con Arial real. Sirve para revisar composición, desbordes y legibilidad.
(El renderizado definitivo lo hace PowerPoint; las diferencias son de píxeles, no de composición.)

Uso: python render_preview.py deck.pptx carpeta_salida [--width 1280]"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).parent))
from iag_theme import font_path  # noqa: E402

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main", "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EMU = 12700.0


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _fill_info(spPr):
    if spPr is None:
        return None
    if spPr.find("a:noFill", NS) is not None:
        return None
    sf = spPr.find("a:solidFill", NS)
    if sf is not None:
        c = sf.find("a:srgbClr", NS)
        if c is None:
            return None
        al = c.find("a:alpha", NS)
        return {"type": "solid", "rgb": hex2rgb(c.get("val")), "alpha": (int(al.get("val")) / 100000 if al is not None else 1.0)}
    gf = spPr.find("a:gradFill", NS)
    if gf is not None:
        stops = []
        for gs in gf.findall("a:gsLst/a:gs", NS):
            c = gs.find("a:srgbClr", NS)
            al = c.find("a:alpha", NS)
            stops.append((int(gs.get("pos")) / 100000, hex2rgb(c.get("val")), int(al.get("val")) / 100000 if al is not None else 1.0))
        lin = gf.find("a:lin", NS)
        path = gf.find("a:path", NS)
        return {"type": "radial" if path is not None else "linear", "stops": stops,
                "ang": (int(lin.get("ang")) / 60000.0 if lin is not None else 0.0)}
    return None


def _gradient(w, h, info):
    w, h = max(1, int(w)), max(1, int(h))
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    if info["type"] == "radial":
        t = np.sqrt(((xs - w / 2) / (w / 2)) ** 2 + ((ys - h / 2) / (h / 2)) ** 2)
    else:
        a = np.deg2rad(info["ang"]); ca, sa = np.cos(a), np.sin(a)
        L = abs(w * ca) + abs(h * sa) or 1
        t = ((xs - w / 2) * ca + (ys - h / 2) * sa) / L + 0.5
    t = np.clip(t, 0, 1)
    pos = [s[0] for s in info["stops"]]
    out = np.zeros((h, w, 4), np.float32)
    for k in range(3):
        out[..., k] = np.interp(t, pos, [s[1][k] for s in info["stops"]])
    out[..., 3] = np.interp(t, pos, [s[2] * 255 for s in info["stops"]])
    return Image.fromarray(out.astype(np.uint8), "RGBA")


class Renderer:
    def __init__(self, prs, scale):
        self.prs = prs
        self.sw = prs.slide_width / EMU; self.sh = prs.slide_height / EMU
        self.S = scale
        self._fc = {}

    def font(self, size, bold):
        key = (round(size * self.S * 4), bold)
        if key not in self._fc:
            p = font_path(bold)
            self._fc[key] = ImageFont.truetype(p, size * self.S) if p else ImageFont.load_default()
        return self._fc[key]

    # --------------------------------------------------------------- slide
    def slide(self, slide):
        S = self.S
        img = Image.new("RGBA", (int(self.sw * S), int(self.sh * S)), (255, 255, 255, 255))
        for el in slide.shapes._spTree:
            tag = etree.QName(el).localname
            try:
                if tag == "sp":
                    self.sp(img, el, slide)
                elif tag == "pic":
                    self.pic(img, el, slide)
                elif tag == "cxnSp":
                    self.cxn(img, el)
            except Exception as ex:  # pragma: no cover
                print("  render ✗", tag, etree.QName(el).localname, ex)
        return img.convert("RGB")

    def box(self, spPr):
        xf = spPr.find("a:xfrm", NS) if spPr is not None else None
        if xf is None:
            return None
        o, e = xf.find("a:off", NS), xf.find("a:ext", NS)
        return (int(o.get("x")) / EMU * self.S, int(o.get("y")) / EMU * self.S, int(e.get("cx")) / EMU * self.S, int(e.get("cy")) / EMU * self.S)

    def mask(self, size, prst, adj):
        w, h = int(size[0]), int(size[1])
        m = Image.new("L", (max(1, w), max(1, h)), 0)
        d = ImageDraw.Draw(m)
        if prst == "ellipse":
            d.ellipse([0, 0, w - 1, h - 1], fill=255)
        elif prst == "roundRect":
            r = min(w, h) * (adj if adj is not None else 16667) / 100000
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
        elif prst in ("chevron", "homePlate"):
            k = min(h * 0.5, w * 0.3)
            pts = [(0, 0), (w - k, 0), (w, h / 2), (w - k, h), (0, h)] if prst == "homePlate" else [(0, 0), (w - k, 0), (w, h / 2), (w - k, h), (0, h), (k, h / 2)]
            d.polygon(pts, fill=255)
        else:
            d.rectangle([0, 0, w, h], fill=255)
        return m

    def sp(self, img, el, slide):
        spPr = el.find("p:spPr", NS)
        b = self.box(spPr)
        if b is None:
            return
        x, y, w, h = b
        geom = spPr.find("a:prstGeom", NS)
        prst = geom.get("prst") if geom is not None else "rect"
        gd = geom.find("a:avLst/a:gd", NS) if geom is not None else None
        adj = int(re.sub(r"\D", "", gd.get("fmla"))) if gd is not None else None
        if prst == "roundRect" and adj is None:
            adj = 16667
        fill = _fill_info(spPr)
        if fill and w > 0 and h > 0:
            m = self.mask((w, h), prst, adj)
            if fill["type"] == "solid":
                layer = Image.new("RGBA", m.size, fill["rgb"] + (int(255 * fill["alpha"]),))
            else:
                layer = _gradient(m.size[0], m.size[1], fill)
            a = np.array(layer.getchannel("A"), np.float32) * (np.array(m, np.float32) / 255.0)
            layer.putalpha(Image.fromarray(a.astype(np.uint8)))
            img.alpha_composite(layer, (int(round(x)), int(round(y))), ) if (x >= 0 and y >= 0) else self._paste_neg(img, layer, x, y)
        ln = spPr.find("a:ln", NS)
        if ln is not None and ln.find("a:solidFill", NS) is not None and w > 0:
            c = ln.find("a:solidFill/a:srgbClr", NS)
            lw = max(1, int(int(ln.get("w", "12700")) / EMU * self.S))
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
            col = hex2rgb(c.get("val")) + (255,)
            if prst == "ellipse":
                dd.ellipse([x, y, x + w, y + h], outline=col, width=lw)
            elif prst == "roundRect":
                dd.rounded_rectangle([x, y, x + w, y + h], radius=min(w, h) * (adj or 16667) / 100000, outline=col, width=lw)
            else:
                dd.rectangle([x, y, x + w, y + h], outline=col, width=lw)
            img.alpha_composite(ov)
        tb = el.find("p:txBody", NS)
        if tb is not None and "".join(tb.itertext()).strip():
            self.text(img, tb, (x, y, w, h), slide)

    def _paste_neg(self, img, layer, x, y):
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ov.paste(layer, (int(round(x)), int(round(y))))
        img.alpha_composite(ov)

    def pic(self, img, el, slide):
        spPr = el.find("p:spPr", NS)
        b = self.box(spPr)
        rid = el.find("p:blipFill/a:blip", NS).get("{%s}embed" % NS["r"])
        part = slide.part.related_part(rid)
        import io
        im = Image.open(io.BytesIO(part.blob)).convert("RGBA")
        src = el.find("p:blipFill/a:srcRect", NS)
        if src is not None:
            iw, ih = im.size
            l, t, r, bt = (int(src.get(k, "0")) / 100000 for k in ("l", "t", "r", "b"))
            im = im.crop((int(iw * l), int(ih * t), int(iw * (1 - r)), int(ih * (1 - bt))))
        x, y, w, h = b
        im = im.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
        geom = spPr.find("a:prstGeom", NS)
        if geom is not None and geom.get("prst") == "roundRect":
            gd = geom.find("a:avLst/a:gd", NS)
            m = self.mask(im.size, "roundRect", int(re.sub(r"\D", "", gd.get("fmla"))) if gd is not None else None)
            a = np.array(im.getchannel("A"), np.float32) * (np.array(m, np.float32) / 255)
            im.putalpha(Image.fromarray(a.astype(np.uint8)))
        self._paste_neg(img, im, x, y)

    def cxn(self, img, el):
        spPr = el.find("p:spPr", NS)
        b = self.box(spPr)
        c = spPr.find("a:ln/a:solidFill/a:srgbClr", NS)
        d = ImageDraw.Draw(img)
        x, y, w, h = b
        d.line([x, y, x + w, y + h], fill=hex2rgb(c.get("val")) if c is not None else (200, 200, 200), width=max(1, int(self.S)))

    # --------------------------------------------------------------- texto
    def text(self, img, tb, box, slide):
        S = self.S
        x, y, w, h = box
        bp = tb.find("a:bodyPr", NS)
        li, ti, ri, bi = (int(bp.get(k, d)) / EMU * S for k, d in (("lIns", "91440"), ("tIns", "45720"), ("rIns", "91440"), ("bIns", "45720")))
        anchor = bp.get("anchor", "t")
        wrap = bp.get("wrap", "square") != "none"
        avail = w - li - ri
        lines = []  # (items[(text,font,color)], width, height, align, indent)
        for p in tb.findall("a:p", NS):
            pPr = p.find("a:pPr", NS)
            algn = (pPr.get("algn") if pPr is not None else None) or "l"
            marL = int(pPr.get("marL", "0")) / EMU * S if pPr is not None else 0
            indent = int(pPr.get("indent", "0")) / EMU * S if pPr is not None else 0
            bullet = pPr is not None and pPr.find("a:buChar", NS) is not None
            spc = p.find("a:pPr/a:spcAft/a:spcPts", NS)
            after = int(spc.get("val")) / 100 * S if spc is not None else 0
            lnspc = p.find("a:pPr/a:lnSpc/a:spcPct", NS)
            lsf = int(lnspc.get("val")) / 100000 if lnspc is not None else 1.0
            toks = []
            for r in list(p):
                tg = etree.QName(r).localname
                if tg == "fld":
                    txt = str(self.prs.slides.index(slide) + 1)
                elif tg == "r":
                    txt = r.findtext("a:t", "", NS)
                else:
                    continue
                rPr = r.find("a:rPr", NS)
                sz = int(rPr.get("sz", "1800")) / 100 if rPr is not None else 18
                bold = rPr is not None and rPr.get("b") == "1"
                c = rPr.find("a:solidFill/a:srgbClr", NS) if rPr is not None else None
                col = hex2rgb(c.get("val")) if c is not None else (35, 48, 56)
                for i, wd in enumerate(re.split(r"( )", txt)):
                    if wd:
                        toks.append((wd, self.font(sz, bold), col, sz))
            if not toks:
                endp = p.find("a:endParaRPr", NS)
                lines.append(([], 0, 12 * S * 1.2, algn, 0, after, False)); continue
            cur, curw, maxsz = [], 0.0, 0
            first = True
            limit = (avail - marL - (0 if first else 0)) if wrap else 1e9
            def flush(first_line):
                nonlocal cur, curw, maxsz
                while cur and cur[-1][0] == " ":
                    curw -= cur[-1][1].getlength(" "); cur.pop()
                lines.append((cur, curw, maxsz * S * 1.2 * lsf, algn, marL + (indent if first_line and bullet else 0) if bullet else marL, 0, bullet and first_line))
                cur, curw, maxsz = [], 0.0, 0
            for tok in toks:
                wd, f, col, sz = tok
                wlen = f.getlength(wd)
                if wrap and curw + wlen > limit and cur and wd != " ":
                    flush(first); first = False
                if wd == " " and not cur:
                    continue
                cur.append(tok); curw += wlen; maxsz = max(maxsz, sz)
            flush(first)
            lines[-1] = lines[-1][:5] + (after,) + lines[-1][6:]
        total = sum(l[2] + l[5] for l in lines)
        if anchor == "ctr":
            cy = y + ti + (h - ti - bi - total) / 2
        elif anchor == "b":
            cy = y + h - bi - total
        else:
            cy = y + ti
        d = ImageDraw.Draw(img)
        for items, lw_, lh, algn, mar, after, isb in lines:
            if algn == "ctr" or algn == "c":
                cx = x + li + (avail - lw_) / 2
            elif algn == "r":
                cx = x + li + avail - lw_
            else:
                cx = x + li + mar
            if isb and items:
                d.text((x + li + mar - (abs(0) or 0) - items[0][3] * S * 0.9 + (0), cy + (lh - items[0][3] * S) / 2), "•", font=self.font(items[0][3], True), fill=(241, 93, 34))
            for wd, f, col, sz in items:
                d.text((cx, cy + (lh - sz * S * 1.0) / 2 - sz * S * 0.12), wd, font=f, fill=col)
                cx += f.getlength(wd)
            cy += lh + after


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx"); ap.add_argument("out"); ap.add_argument("--width", type=int, default=1280)
    a = ap.parse_args()
    prs = Presentation(a.pptx)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("s*.png"):
        old.unlink()
    S = a.width / (prs.slide_width / EMU)
    r = Renderer(prs, S)
    for i, sl in enumerate(prs.slides, 1):
        r.slide(sl).save(out / f"s{i:02d}.png")
    print(f"{len(prs.slides)} diapositivas → {out}")


if __name__ == "__main__":
    main()
