#!/usr/bin/env python3
"""Mosaico de imágenes con etiqueta para revisarlas de un vistazo (capturas o diapositivas renderizadas).
Uso: python contact_sheet.py carpeta_png salida.png [--cols 4] [--cell 420]"""
import argparse, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("folder"); ap.add_argument("out")
    ap.add_argument("--cols", type=int, default=4); ap.add_argument("--cell", type=int, default=420)
    ap.add_argument("--start", type=int, default=0); ap.add_argument("--count", type=int, default=999)
    a = ap.parse_args()
    files = sorted(Path(a.folder).glob("*.png"))[a.start:a.start + a.count]
    if not files: sys.exit("sin PNG")
    cw = a.cell; ch = int(cw * 0.62) + 22
    rows = (len(files) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * (cw + 8) + 8, rows * (ch + 8) + 8), (40, 44, 52))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB"); im.thumbnail((cw, ch - 22))
        x = 8 + (i % a.cols) * (cw + 8); y = 8 + (i // a.cols) * (ch + 8)
        sheet.paste(im, (x, y + 20)); d.text((x + 2, y + 4), f.name[:60], fill=(255, 220, 120))
    sheet.save(a.out); print(a.out, sheet.size)

if __name__ == "__main__":
    main()
