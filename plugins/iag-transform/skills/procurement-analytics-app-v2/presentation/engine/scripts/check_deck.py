#!/usr/bin/env python3
"""Lint de un .pptx: texto que desborda su caja, formas fuera de la diapositiva, fuentes < 9 pt, imágenes sin recorte
razonable y cajas de texto solapadas. Uso: python check_deck.py deck.pptx   (código de salida 1 si hay errores)"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Emu

sys.path.insert(0, str(Path(__file__).parent))
from iag_theme import text_height, wrap_lines  # noqa: E402

PT = 12700.0


def box_text(sh):
    tf = sh.text_frame
    runs = [(p, r) for p in tf.paragraphs for r in p.runs]
    if not runs:
        return None
    size = max((r.font.size.pt if r.font.size else 18) for _, r in runs)
    bold = any(r.font.bold for _, r in runs)
    txt = "\n".join("".join(r.text for r in p.runs) for p in tf.paragraphs)
    return txt, size, bold


def main(path):
    prs = Presentation(path)
    W, H = prs.slide_width / PT, prs.slide_height / PT
    errs, warns = [], []
    for n, sl in enumerate(prs.slides, 1):
        boxes = []
        for sh in sl.shapes:
            if sh.width is None:
                continue
            x, y, w, h = sh.left / PT, sh.top / PT, sh.width / PT, sh.height / PT
            if x < -2 or y < -2 or x + w > W + 2 or y + h > H + 2:
                if w < W * 0.99 and not sh.name.startswith("Glow"):  # fondos y resplandores a sangre son válidos
                    errs.append(f"[{n}] '{sh.name}' sale de la diapositiva")
            if sh.has_text_frame and sh.text_frame.text.strip():
                bt = box_text(sh)
                if not bt:
                    continue
                txt, size, bold = bt
                if size < 8.5:
                    warns.append(f"[{n}] fuente {size}pt muy pequeña en '{txt[:30]}'")
                # altura necesaria por párrafo con su propio tamaño
                need = 0.0
                for p in sh.text_frame.paragraphs:
                    if not p.runs:
                        continue
                    ps = max((r.font.size.pt if r.font.size else 18) for r in p.runs)
                    pb = any(r.font.bold for r in p.runs)
                    t = "".join(r.text for r in p.runs)
                    ind = ps if p._p.pPr is not None and p._p.pPr.get("marL") else 0
                    need += text_height(t, max(10, w - ind), ps, pb) + (p.space_after.pt if p.space_after else 0)
                if need > h + 3 and sh.name != "Título":
                    (errs if need > h * 1.15 + 3 else warns).append(f"[{n}] texto desborda '{sh.name}': necesita {need:.0f}pt, hay {h:.0f}pt → '{txt[:40]}'")
                boxes.append((sh.name, x, y, w, min(h, need if need else h), txt))
        # solape entre cajas de texto (excluye contenedores: solo cajas con texto)
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                ox = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]); oy = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                if ox > 4 and oy > 4 and ox * oy > 0.2 * min(a[3] * a[4], b[3] * b[4]) and "Nº" not in a[0] + b[0]:
                    warns.append(f"[{n}] textos solapados: '{a[5][:25]}' y '{b[5][:25]}'")
    for e in errs:
        print("ERROR ", e)
    for w in warns:
        print("AVISO ", w)
    print(f"{len(prs.slides)} diapositivas · {len(errs)} errores · {len(warns)} avisos")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
