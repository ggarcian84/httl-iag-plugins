#!/usr/bin/env python3
"""Logos of the MRO suppliers allowed in IAG tools (source: MRO_Logos.pptx). ONE pack: assets/template/mro_logos.dat (IAGP1, png/<key>.png trimmed, transparent, colour, max 420 px wide, + index.json).
Categories (as in the source slide): I&C, HM, Cabin, Logistic, C&E, plus IAG MRO (British Airways Engineering, Iberia Maintenance: the group's own).

  mro_logos.py list [category]            -> key | name | categories | aliases
  mro_logos.py match "Name" ["Name"...]   -> key for each name (case/spaces/signs ignored; name, key or alias) or NOT ALLOWED
  mro_logos.py get key [key...] out_dir   -> extracts the PNGs      ·   get-all out_dir  -> all of them (only to look at them)
  mro_logos.py js "Name,Name,..." [out.js] -> `Kit.addMroLogos({key:[w,h,'<b64 png>']}, {alias:key})` with ONLY the logos the tool uses (embed that, never all ~90)
  mro_logos.py json "Name,Name,..." [out.json] -> same data as JSON {logos:{key:[w,h,b64]}, aliases:{alias:key}} (for ppt-kit.js: pptMroLogos)
A supplier that is not in the list is NOT an allowed MRO supplier of the group: show it by name, never invent or download its logo."""
import base64, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'presentation' / 'engine' / 'scripts'))
import iagpack

DAT = Path(__file__).resolve().parent.parent / 'assets' / 'template' / 'mro_logos.dat'
norm = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower().replace('&', 'and'))


def index():
    return json.loads(iagpack.read(DAT, 'index.json'))


def alias_map(idx):
    m = {}
    for e in idx:
        for n in [e['key'], e['name'], *e['aliases']]:
            m.setdefault(norm(n), e['key'])
    return m


def pick(names):
    idx = index(); am = alias_map(idx); by = {e['key']: e for e in idx}; out = []
    for n in names:
        k = am.get(norm(n))
        if not k:
            print(f'NOT ALLOWED / no logo: {n}', file=sys.stderr)
        elif k not in out:
            out.append(k)
    return [by[k] for k in out], am


def bundle(names):
    es, am = pick(names)
    logos = {e['key']: [e['w'], e['h'], base64.b64encode(iagpack.read(DAT, f"png/{e['key']}.png")).decode()] for e in es}
    return {'logos': logos, 'aliases': {a: k for a, k in am.items() if k in logos}}


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = a[0]; idx = index()
    if c == 'list':
        for e in idx:
            if len(a) < 2 or a[1] in e['categories']:
                print(f"{e['key']:34} | {e['name']:30} | {','.join(e['categories']):10} | {', '.join(e['aliases'])}")
    elif c == 'match':
        es, _ = pick(a[1:]); print('\n'.join(e['key'] for e in es))
    elif c == 'get':
        out = Path(a[-1]); out.mkdir(parents=True, exist_ok=True)
        for k in a[1:-1]:
            (out / f'{k}.png').write_bytes(iagpack.read(DAT, f'png/{k}.png')); print(out / f'{k}.png')
    elif c == 'get-all':
        out = Path(a[1]); out.mkdir(parents=True, exist_ok=True)
        for e in idx:
            (out / f"{e['key']}.png").write_bytes(iagpack.read(DAT, f"png/{e['key']}.png"))
        print(f'{len(idx)} logos -> {out}')
    elif c in ('js', 'json'):
        b = bundle([s.strip() for s in a[1].split(',') if s.strip()])
        txt = ('Kit.addMroLogos(' + json.dumps(b['logos'], separators=(',', ':')) + ',' + json.dumps(b['aliases'], separators=(',', ':')) + ');') if c == 'js' else json.dumps(b, separators=(',', ':'))
        if len(a) > 2:
            Path(a[2]).write_text(txt); print(f'{len(b["logos"])} logos, {len(txt)//1024} KB -> {a[2]}')
        else:
            print(txt)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
