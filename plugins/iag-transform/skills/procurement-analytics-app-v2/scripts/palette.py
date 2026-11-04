#!/usr/bin/env python3
"""The IAG Transform colour palette (slide 12 of the template, "Brand colour palette").
  python palette.py list            every colour: name, hex
  python palette.py tints HEX       the 5 tints of a colour
  python palette.py sheet out.png   draw the palette as the slide does (needs playwright or PIL); out.html if the extension is .html
  python palette.py has HEX         is it allowed? (exit code 0/1)
Red, green and yellow are allowed only to indicate (SEMANTIC)."""
import colorsys, sys

THEME = [('white', 'FFFFFF'), ('asphalt', '233038'), ('light-blue', 'E0F2F3'), ('asphalt-plus-1', '1D1D1B'), ('orange', 'F15D22'),
         ('peach', 'F9A477'), ('light-peach', 'FDD9C4'), ('slate', '415057'), ('steel', '819095'), ('grey-blue', 'C1D1D3')]
CUSTOM = [('asphalt-plus-1', '1D1D1B'), ('asphalt', '233038'), ('asphalt-minus-1', '425057'), ('asphalt-minus-2', '819095'), ('asphalt-minus-3', 'C1D1D4'),
          ('light-blue-c', 'E0F1F3'), ('orange-c', 'EB5C1E'), ('orange-minus-1', 'EE7432'), ('orange-minus-2', 'F5A478'), ('orange-minus-3', 'FCD8C4')]
SEMANTIC = {'red': ('D64545', 'FDECEC', 'B42F2F'), 'green': ('2F9E5B', 'E3F5EA', '1C7A45'), 'yellow': ('E6A700', 'FFF2B8', '7A5B00')}  # indicating only


def _hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def _th(t): return '%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in t)


def _lum(c, mod, off):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in _hx(c)])
    return _th([v * 255 for v in colorsys.hls_to_rgb(h, min(1, l * mod + off), s)])


def tints(c):
    """5 tints as PowerPoint computes them: mid colours 20/40/60 % lighter and 25/50 % darker; very dark (L<.2) 10/25/50/75/90 % lighter;
    very light (L>.8) 10/25/50/75/90 % darker (lumMod 90..10); white 5/15/25/35/50 % darker."""
    c = c.lstrip('#').upper()
    if c == 'FFFFFF': return [_th([255 * f] * 3) for f in (.95, .85, .75, .65, .5)]
    l = colorsys.rgb_to_hls(*[v / 255 for v in _hx(c)])[1]
    if l < 0.2: return [_lum(c, m, o) for m, o in ((.1, .9), (.25, .75), (.5, .5), (.75, .25), (.9, .1))]
    if l > 0.8: return [_lum(c, m, 0) for m in (.9, .75, .5, .25, .1)]
    return [_lum(c, .2, .8), _lum(c, .4, .6), _lum(c, .6, .4), _lum(c, .75, 0), _lum(c, .5, 0)]


NAMES = {}
for n, h in THEME + CUSTOM: NAMES.setdefault(n, h)
ALLOWED = {h for _, h in THEME + CUSTOM}
for _, h in THEME: ALLOWED.update(tints(h))
ALLOWED.update(x for t in SEMANTIC.values() for x in t)
ALLOWED.add('000000')  # pure black only for hairlines of print/PPT defaults


def contrast(a, b):
    def L(c):
        r = []
        for v in _hx(c):
            v /= 255; r.append(v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4)
        return .2126 * r[0] + .7152 * r[1] + .0722 * r[2]
    x, y = sorted((L(a), L(b)), reverse=True); return (x + .05) / (y + .05)


def sheet(out):
    rows = ''.join('<div class=row><b>%s</b><span class=sw style="background:#%s" title=%s></span>%s</div>' % (
        n, h, h, ''.join('<span class=sw style="background:#%s" title=%s></span>' % (t, t) for t in tints(h))) for n, h in THEME)
    cu = ''.join('<div class=cu><span class=sw style="background:#%s"></span>%s<br><small>#%s</small></div>' % (h, n, h) for n, h in CUSTOM)
    html = ('<meta charset=utf-8><style>body{font:13px Arial;margin:24px;width:900px;color:#233038}.row{display:flex;align-items:center;gap:6px;margin:4px 0}'
            '.row b{width:110px}.sw{display:inline-block;width:56px;height:40px;border:1px solid #C1D1D3}.cu{display:inline-block;width:120px;margin:6px}</style>'
            '<h2>IAG Transform palette (slide 12)</h2>' + rows + '<h3>Custom colours</h3>' + cu + '<h3>Indicating only</h3>'
            + ''.join('<span class=sw style="background:#%s"></span>' % x for t in SEMANTIC.values() for x in t))
    if out.endswith('.html'): open(out, 'w').write(html); return
    open(out + '.html', 'w').write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 960, 'height': 800}); pg.goto('file://' + __import__('os').path.abspath(out + '.html'))
        pg.screenshot(path=out, full_page=True); b.close()


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'list':
        for n, h in THEME + CUSTOM: print('%-16s #%s' % (n, h))
    elif a[0] == 'tints': print(' '.join('#' + t for t in tints(a[1])))
    elif a[0] == 'has': sys.exit(0 if a[1].lstrip('#').upper() in ALLOWED else 1)
    elif a[0] == 'sheet': sheet(a[1])
