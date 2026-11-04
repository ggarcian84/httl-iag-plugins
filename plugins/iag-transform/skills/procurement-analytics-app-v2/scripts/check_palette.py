#!/usr/bin/env python3
"""Fail on any colour outside the IAG Transform palette (slide 12) + red/green/yellow.
  python check_palette.py FILE [FILE...]     .html .css .js .py .md .svg, and .pptx/.xlsx (unzipped, XML colours)
Skipped on purpose: base64 / data: payloads, embedded libraries (lines longer than 20000 chars), colours that come from the data.
A line carrying `palette-ok` is skipped (e.g. a data colour read from the user's Excel)."""
import re, sys, zipfile, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import ALLOWED
HEX = re.compile(r'(?<![0-9A-Za-z&])#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z])')
QHEX = re.compile(r"""['"](?:FF)?([0-9A-Fa-f]{6})['"]""")
XMLHEX = re.compile(r'(?:srgbClr val|rgb|color|val)="(?:FF)?([0-9A-Fa-f]{6})"')
RGBA = re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)')
B64 = re.compile(r'data:[^"\')\s]{0,60};base64,[A-Za-z0-9+/=]+|[A-Za-z0-9+/=]{300,}')


def exp(h): return (h[0] * 2 + h[1] * 2 + h[2] * 2) if len(h) == 3 else h


def scan_text(txt, name, bad, py=False):
    for n, ln in enumerate(txt.split('\n'), 1):
        if len(ln) > 20000 or 'palette-ok' in ln: continue
        ln = B64.sub('', ln)
        for m in HEX.finditer(ln):
            h = exp(m.group(1)).upper()
            if h not in ALLOWED: bad.setdefault(h, []).append('%s:%d' % (name, n))
        if py or name.endswith(('.js', '.html')):
            for m in QHEX.finditer(ln):
                h = m.group(1).upper()
                if h not in ALLOWED and not re.fullmatch(r'\d{6}', h): bad.setdefault(h, []).append('%s:%d' % (name, n))
        for m in RGBA.finditer(ln):
            h = '%02X%02X%02X' % tuple(int(x) for x in m.groups())
            if h not in ALLOWED: bad.setdefault(h, []).append('%s:%d (rgb)' % (name, n))


def main(files):
    bad = {}
    for f in files:
        if f.endswith(('.pptx', '.xlsx')):
            z = zipfile.ZipFile(f)
            for n in z.namelist():
                if n.endswith('.xml') and ('slides/' in n or 'styles' in n or 'sharedStrings' not in n and 'worksheets' in n or 'charts/' in n):
                    for m in XMLHEX.finditer(z.read(n).decode('utf8', 'ignore')):
                        h = m.group(1).upper()
                        if h not in ALLOWED: bad.setdefault(h, []).append(f + ':' + n)
        else:
            scan_text(open(f, encoding='utf-8', errors='ignore').read(), f, bad, f.endswith('.py'))
    for h, w in sorted(bad.items()): print('#%s  x%d  %s' % (h, len(w), ', '.join(w[:3])))
    print('OUTSIDE THE PALETTE: %d colours' % len(bad) if bad else 'OK: every colour is in the palette')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
