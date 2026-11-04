#!/usr/bin/env python3
"""List the icons a tool really uses, so the deck shows the same ones. Every inline <svg> of a tool built with this skill carries
data-icon="<name>" (`iag-<name>` = template icon, else a Lucide name). Output: JSON with the accent, the tabs, the sections
and the header buttons, each with its icon, and a check that the studio can draw every name.
  tool_icons.py tool.html [--json out.json]"""
import argparse, json, re, sys
from pathlib import Path
from bs4 import BeautifulSoup

PKG = Path(__file__).resolve().parent.parent.parent


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('html'); ap.add_argument('--json'); a = ap.parse_args()
    raw = Path(a.html).read_text(encoding='utf-8')
    raw = re.sub(r'<script type="application/octet-stream" id="toolPptx"[^>]*>[^<]*</script>', '', raw)
    soup = BeautifulSoup(raw, 'html.parser')
    ic = lambda el: (el.find('svg', attrs={'data-icon': True}) or {}).get('data-icon') if el else None
    txt = lambda el: re.sub(r'\s+', ' ', el.get_text(' ', strip=True))
    out = {'accent': (soup.html.get('data-accent') or 'orange') if soup.html else 'orange', 'tabs': [], 'sections': [], 'buttons': []}
    for b in soup.select('.tab-btn'): out['tabs'].append({'view': b.get('data-view'), 'title': txt(b), 'icon': ic(b)})
    for s in soup.select('section.sec'):
        h = s.select_one('h2'); v = s.find_parent(class_='view')
        out['sections'].append({'id': s.get('id'), 'title': txt(h) if h else '', 'icon': ic(s.select_one('.sec-badge')), 'tab': v.get('data-view') if v else None})
    for b in soup.select('.hdr-actions .hdr-btn'): out['buttons'].append({'title': txt(b), 'icon': ic(b)})
    names = {x['icon'] for k in ('tabs', 'sections', 'buttons') for x in out[k] if x['icon']}
    sys.path.insert(0, str(PKG / 'presentation' / 'engine' / 'scripts')); import iagpack
    packed = set(iagpack.names(PKG / 'presentation' / 'engine' / 'assets' / 'icons.dat'))     # the icon pack: Lucide + the tool's `iag-*` template icons
    have = {n[:-6] for n in packed if n.endswith('.w.png')}
    studio_idx = set()
    out['missing_for_deck'] = sorted(n for n in names if n not in have and n not in studio_idx)
    missing_svg = [k for k in ('sections', 'buttons') for x in out[k] if not x['icon']]       # tabs are text-only since v2u
    if missing_svg: out['warning'] = 'some items have no data-icon on their svg: add it (SKILL.md section 4)'
    s = json.dumps(out, indent=1, ensure_ascii=False); print(s)
    if a.json: Path(a.json).write_text(s, encoding='utf-8')


if __name__ == '__main__':
    main()
