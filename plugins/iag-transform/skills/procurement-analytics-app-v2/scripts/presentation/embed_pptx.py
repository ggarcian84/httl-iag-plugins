#!/usr/bin/env python3
"""Embed a .pptx in the tool's HTML so the "Tool presentation" button downloads it offline, and keep it in step with the tool.

  embed_pptx.py embed tool.html deck.pptx out.html [--name "RFP Comparator - presentation.pptx"]
  embed_pptx.py check tool.html                 exit 1 if the embedded deck was built from a different version of the tool
  embed_pptx.py strip tool.html out.html        the tool without the deck (what the studio must analyse and photograph)

The block is  <script type="application/octet-stream" id="toolPptx" data-name=".." data-sha="..">base64</script>  placed before the
first <script> of the body, so Kit.presentation() (kit.js) finds it at load. `data-sha` is the SHA-256 (first 16 hex) of the page WITHOUT
the block and WITHOUT the deck itself, so `check` tells whether tabs, sections or text changed since the deck was made.
Re-embedding replaces the old block; nothing else in the file changes."""
import argparse, base64, hashlib, re, sys
from pathlib import Path

BLOCK = re.compile(r'<script type="application/octet-stream" id="toolPptx"[^>]*>[^<]*</script>\n?')


def strip(html):
    return BLOCK.sub('', html, count=1)


def sha(html):
    return hashlib.sha256(strip(html).encode('utf-8')).hexdigest()[:16]


def embed(html, pptx_bytes, name):
    base = strip(html)
    b64 = base64.b64encode(pptx_bytes).decode()
    blk = f'<script type="application/octet-stream" id="toolPptx" data-name="{name}" data-sha="{sha(base)}">{b64}</script>\n'
    i = base.find('<script', base.find('<body'))
    if i < 0: sys.exit('no <script> in <body>: the tool has no kit.js?')
    return base[:i] + blk + base[i:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['embed', 'check', 'strip']); ap.add_argument('args', nargs='+'); ap.add_argument('--name')
    a = ap.parse_args()
    if a.cmd == 'embed':
        html = Path(a.args[0]).read_text(encoding='utf-8'); data = Path(a.args[1]).read_bytes()
        t = re.search(r'<title>([^<]*)</title>', html); name = a.name or ((t.group(1).strip() if t else 'Tool') + ' - presentation.pptx')
        out = embed(html, data, name); Path(a.args[2]).write_text(out, encoding='utf-8')
        print(f'embedded {len(data)/1e6:.2f} MB deck (+{len(data)*4/3/1e6:.2f} MB base64) -> {a.args[2]}  ({len(out)/1e6:.2f} MB)  name="{name}"')
        if len(data) > 6e6: print('  ! deck > 6 MB: reduce screenshots (JPEG, fewer, smaller crops)')
    elif a.cmd == 'strip':
        Path(a.args[1]).write_text(strip(Path(a.args[0]).read_text(encoding='utf-8')), encoding='utf-8'); print('written', a.args[1])
    else:
        html = Path(a.args[0]).read_text(encoding='utf-8'); m = re.search(r'id="toolPptx" data-name="[^"]*" data-sha="(\w+)"', html)
        if not m: print('NO embedded presentation'); sys.exit(1)
        ok = m.group(1) == sha(html); print('up to date' if ok else 'STALE: the tool changed after the deck was built; regenerate'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
