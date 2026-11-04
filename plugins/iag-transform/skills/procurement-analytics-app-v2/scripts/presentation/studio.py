#!/usr/bin/env python3
"""Run the presentation engine bundled with this skill (presentation/engine: analysis, captures, slide builders, checks) on a tool.

The engine does the work. This wrapper only adds what a tool of this skill needs:
  - locates the engine inside the skill folder (no other skill needed),
  - applies the tool's ACCENT to the deck (palette-only recolour, section 2b of SKILL.md),
  - lets the deck use the tool's own icons (names `iag-<name>`, see the `iag-*` icons in presentation/engine/assets/icons.dat),
  - launches the browser installed on this machine ($IAG_BROWSER / chrome / msedge / playwright's),
  - recompresses the pictures inside the finished .pptx (PNG -> JPEG) so the deck stays small enough to embed.

usage (python3 with presentation/requirements.txt installed, or the .venv made by `python3 presentation/engine/scripts/setup.py`; use that .venv's python if it exists):
  studio.py analyze  tool.html work/            [--accent auto]     -> work/analysis.json, work/screens/*.png
  studio.py capture  tool.html work/plan.json work/                 -> extra demonstrative captures (studio capture_plan)
  studio.py build    work/deck.json out.pptx --screens work/screens [--accent auto|orange|slate|steel|peach]
  studio.py check    out.pptx work/prev                             -> check_deck + preview PNGs + contact sheet
"""
import argparse, glob, json, os, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent.parent                       # procurement-analytics-app-v2/

# accent -> deck colours (all inside the IAG palette). acc = surfaces/accent, light/dark = gradient stops,
# alt = second tone for the section colours, edge = borders, wash = pale backgrounds.
ACCENTS = {
    'orange': dict(acc='F15D22', light='F99357', dark='C2400C', alt='F99357', edge='FDD9C4', wash='FEEDE4', icon='F15D22'),
    'slate':  dict(acc='415057', light='5F6D71', dark='313C41', alt='819095', edge='C1D1D3', wash='E5EBEF', icon='415057'),
    # steel and peach are light accents: white text on them fails 4.5:1, so filled surfaces of the deck use the deeper tone of the
    # same family (steel -> 657479, peach -> D9692A); the pure accent colour appears in borders, washes and the series.
    'steel':  dict(acc='5F6D71', light='819095', dark='415057', alt='8499A3', edge='C1D1D3', wash='F3F6F6', icon='5F6D71'),
    'peach':  dict(acc='EE7432', light='EE7432', dark='C2400C', alt='F9A477', edge='FDD9C4', wash='FEEDE4', icon='EE7432'),
}


def find_studio():
    """The engine travels with this skill (presentation/engine). $IAG_STUDIO_DIR may point to another copy of it (same layout)."""
    for c in (os.environ.get('IAG_STUDIO_DIR', ''), str(PKG / 'presentation' / 'engine')):
        if c and (Path(c) / 'scripts' / 'build_deck.py').exists():
            return Path(c)
    sys.exit('presentation engine not found: expected presentation/engine/scripts/build_deck.py inside the skill folder')


def accent_of(html_path, wanted):
    if wanted and wanted != 'auto':
        return wanted
    m = re.search(r'<html[^>]*data-accent="(\w+)"', Path(html_path).read_text(encoding='utf-8', errors='ignore')[:4000]) if html_path else None
    return m.group(1) if m else 'orange'


def blend(a, b, t):
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]; cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join('%02X' % round(x + (y - x) * t) for x, y in zip(ca, cb))


def load(studio, accent):
    """Import the studio modules with the accent applied (must run before anything imports iag_slides)."""
    sys.path.insert(0, str(studio / 'scripts'))
    import iag_theme as T
    a = ACCENTS.get(accent, ACCENTS['orange'])
    navy = T.NAVY
    old = {T.ORANGE: a['acc'], T.ORANGE_LIGHT: a['light'], T.ORANGE_DARK: a['dark'], T.ORANGE_AMBER: a['alt'], T.PEACH: a['edge'], T.CREAM: a['wash']}
    T.ORANGE, T.ORANGE_LIGHT, T.ORANGE_DARK, T.ORANGE_AMBER, T.PEACH, T.CREAM = a['acc'], a['light'], a['dark'], a['alt'], a['edge'], a['wash']
    mid = blend(navy, a['acc'], .22)
    T.G_DARK_HERO = [(0, navy), (50, mid), (100, a['acc'])]
    T.G_DARK_SECTION = [(0, navy), (50, blend(navy, a['acc'], .2)), (100, blend(a['acc'], a['dark'], .3))]
    T.G_PANEL = [(0, navy), (50, blend(navy, a['acc'], .3)), (100, a['acc'])]
    T.G_CHIP = [(0, a['light']), (100, a['acc'])]
    T.G_BADGE = [(0, a['light']), (100, a['dark'])]
    T.G_CARD_A = [(0, blend(a['light'], 'FFFFFF', .15)), (100, a['acc'])]
    T.G_CARD_B = [(0, a['light']), (100, blend(a['acc'], a['dark'], .4))]
    T.G_CARD_C = [(0, a['acc']), (100, a['dark'])]
    T.G_LIGHT_BG = [(0, T.WHITE), (100, a['wash'])]
    T.G_CTA = [(0, a['light']), (50, a['acc']), (100, a['dark'])]
    T._TINTS['o'] = tuple(int(a['icon'][i:i + 2], 16) for i in (0, 2, 4))
    extra = T.icon_dir()                                 # the pack (assets/icons.dat) holds the Lucide icons and the tool's `iag-*` template icons
    orig = T.icon_path

    def icon_path(name, tone='w'):                      # tool icons (`iag-*`) first, accent-aware tint cache
        base = extra / f'{name}.w.png'
        if not base.exists():
            base = None if name.startswith('iag-') else None
        if tone == 'w' and base is None:
            return orig(name, tone)
        src = base or (extra / f'{name}.w.png')
        if not src.exists():
            return None
        if tone == 'w':
            return src
        from PIL import Image
        cache = Path(tempfile.gettempdir()) / 'iag_studio_icons' / (accent + ('x' if base else ''))
        cache.mkdir(parents=True, exist_ok=True)
        out = cache / f'{name}.{tone}.png'
        if not out.exists():
            im = Image.open(src).convert('RGBA'); solid = Image.new('RGBA', im.size, T._TINTS[tone] + (255,)); solid.putalpha(im.getchannel('A')); solid.save(out)
        return out
    T.icon_path = icon_path
    import iag_prims as P
    P.icon_path = icon_path
    for n in ('ORANGE', 'PEACH'): setattr(P, n, getattr(T, n))
    for n in ('G_BADGE', 'G_CHIP', 'G_LIGHT_BG'): setattr(P, n, getattr(T, n))
    _glow = P.glow
    P.glow = lambda slide, cx, cy, d, color, alpha=40, name='Glow': _glow(slide, cx, cy, d, a['light'] if color == 'F99357' else color, alpha, name)   # literal orange glows
    import iag_slides as S
    for n in ('CREAM', 'G_BADGE', 'G_CARD_A', 'G_CARD_B', 'G_CARD_C', 'G_CHIP', 'G_CTA', 'G_PANEL', 'ORANGE', 'ORANGE_AMBER', 'ORANGE_DARK', 'ORANGE_LIGHT', 'PEACH'):
        setattr(S, n, getattr(T, n))
    S.SEC_COLORS = [[(0, a['light']), (100, a['acc'])], [(0, a['acc']), (100, a['dark'])], [(0, '4B6778'), (100, navy)],
                    [(0, a['alt']), (100, a['acc'])], [(0, '334652'), (100, a['acc'])]]
    import types                                       # default arguments were bound to the orange at import time: remap them
    def remap(fn):
        if fn.__defaults__: fn.__defaults__ = tuple(old.get(x, x) if isinstance(x, str) else x for x in fn.__defaults__)
        if fn.__kwdefaults__: fn.__kwdefaults__ = {k: old.get(v, v) if isinstance(v, str) else v for k, v in fn.__kwdefaults__.items()}
    for mod in (P, S):
        for v in list(vars(mod).values()):
            if isinstance(v, types.FunctionType): remap(v)
            elif isinstance(v, type):
                for m in list(vars(v).values()):
                    if isinstance(m, types.FunctionType): remap(m)
    return T, P, S


def patch_browser(studio):
    sys.path.insert(0, str(studio / 'scripts'))
    import analyze_html as A
    exe = os.environ.get('IAG_BROWSER')

    def find(pw):
        if exe:
            return pw.chromium.launch(executable_path=exe, headless=True, args=['--no-sandbox'])
        return orig(pw)
    orig = A.find_browser_channel
    A.find_browser_channel = find
    return A


def shrink_screens(folder, max_w=1600, q=82):
    """PNG -> JPEG (flat UI screenshots compress ~5x). Keeps the file names' stem; the spec refers to `name.jpg` afterwards."""
    from PIL import Image
    n = 0
    for p in Path(folder).glob('*.png'):
        im = Image.open(p).convert('RGB')
        if im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        im.save(p.with_suffix('.jpg'), quality=q, optimize=True); n += 1
    return n


def slim(pptx, min_kb=120, q=82):
    """Recompress opaque PNG pictures inside the .pptx as JPEG (screenshots of a flat UI shrink ~5x). Rewrites the slide relationships."""
    import zipfile, io, shutil
    from PIL import Image
    src = zipfile.ZipFile(pptx); items = {i.filename: src.read(i.filename) for i in src.infolist()}; order = [i.filename for i in src.infolist()]; src.close()
    ren = {}
    for n, b in items.items():
        if n.startswith('ppt/media/') and n.lower().endswith('.png') and len(b) > min_kb * 1024:
            im = Image.open(io.BytesIO(b))
            if im.mode in ('RGBA', 'LA') and im.getchannel('A').getextrema()[0] < 255: continue
            out = io.BytesIO(); im.convert('RGB').save(out, 'JPEG', quality=q, optimize=True)
            if len(out.getvalue()) < len(b) * .8: ren[n] = (n[:-4] + '.jpg', out.getvalue())
    if not ren: return 0, 0
    before = sum(len(items[n]) for n in ren); after = sum(len(v[1]) for v in ren.values())
    for n, (m, data) in ren.items():
        items.pop(n); items[m] = data; order[order.index(n)] = m
    for n in list(items):
        if n.endswith('.rels'):
            t = items[n].decode('utf-8')
            for o, (m, _) in ren.items(): t = t.replace(o.split('/')[-1], m.split('/')[-1])
            items[n] = t.encode('utf-8')
    ct = items['[Content_Types].xml'].decode('utf-8')
    if 'Extension="jpg"' not in ct: ct = ct.replace('<Default ', '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
    items['[Content_Types].xml'] = ct.encode('utf-8')
    tmp = str(pptx) + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in order: z.writestr(n, items[n])
    shutil.move(tmp, pptx)
    return len(ren), (before - after)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['analyze', 'capture', 'build', 'check'])
    ap.add_argument('args', nargs='+'); ap.add_argument('--screens'); ap.add_argument('--accent', default='auto'); ap.add_argument('--no-jpeg', action='store_true')
    a = ap.parse_args()
    studio = find_studio()
    if a.cmd == 'analyze':
        html, out = a.args[0], a.args[1]
        A = patch_browser(studio)
        sys.argv = ['analyze_html.py', html, '--out', out]
        A.main()
    elif a.cmd == 'capture':
        html, plan, out = a.args[:3]
        A = patch_browser(studio)
        import capture_plan as C
        C.find_browser_channel = A.find_browser_channel
        sys.argv = ['capture_plan.py', html, plan, '--out', out]
        C.main()
    elif a.cmd == 'build':
        spec, out = a.args[:2]
        acc = accent_of(a.args[2] if len(a.args) > 2 else None, a.accent)
        load(studio, acc)
        import build_deck as B
        d = json.loads(Path(spec).read_text(encoding='utf-8'))
        w = B.build(d, Path(out), Path(a.screens) if a.screens else None)
        k, saved = slim(out) if not a.no_jpeg else (0, 0)
        print(f'OK -> {out}  accent={acc}  {Path(out).stat().st_size/1e6:.2f} MB  {len(d["slides"])} slides' + (f'  (slimmed {k} pictures, -{saved/1e6:.1f} MB)' if k else ''))
        for x in w: print('  !', x)
    else:
        pptx, prev = a.args[:2]
        sys.path.insert(0, str(studio / 'scripts'))
        import subprocess
        py = sys.executable
        subprocess.call([py, str(studio / 'scripts' / 'check_deck.py'), pptx])
        subprocess.call([py, str(studio / 'scripts' / 'render_preview.py'), pptx, prev])
        subprocess.call([py, str(studio / 'scripts' / 'contact_sheet.py'), prev, str(Path(prev) / 'mosaic.png')])


if __name__ == '__main__':
    main()
