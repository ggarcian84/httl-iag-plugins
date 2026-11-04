#!/usr/bin/env python3
"""Recolour the orange template PNGs (dot pattern, orange icon) to another accent of the IAG palette.
usage: recolor_png.py <in.png> <out.png> <orange|slate|steel|peach>
Keeps alpha and the per-pixel lightness of the original, only the colour changes."""
import sys
from PIL import Image
ACC={'orange':(0xF1,0x5D,0x22),'slate':(0x41,0x50,0x57),'steel':(0x81,0x90,0x95),'peach':(0xF9,0xA4,0x77)}
src,dst,name=sys.argv[1:4]
tr,tg,tb=ACC[name]; REF=(0xF1,0x5D,0x22)
im=Image.open(src).convert('RGBA'); px=im.load()
lum=lambda r,g,b:.299*r+.587*g+.114*b
for y in range(im.height):
    for x in range(im.width):
        r,g,b,a=px[x,y]
        if a==0: continue
        k=lum(r,g,b)/lum(*REF)               # 1.0 = the reference orange
        px[x,y]=(min(255,round(tr*k)),min(255,round(tg*k)),min(255,round(tb*k)),a)
im.save(dst); print('saved',dst,name)
