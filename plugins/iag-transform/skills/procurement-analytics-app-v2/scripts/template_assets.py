#!/usr/bin/env python3
"""The 26 header images and the extra IAG logos travel in ONE file (assets/template/template_assets.dat) so the skill stays under the file-count limit.

  template_assets.py list                      → names (imagenes/IAG_NN_*.jpeg, logos/imageNN.svg)
  template_assets.py get 15 out_dir            → extracts header image number 15 (or an exact name, e.g. logos/image32.svg) into out_dir
  template_assets.py get-all out_dir           → extracts everything (only to look at it; embed ONE compressed image in a tool)
Show the user `assets/template/galeria_imagenes_cabecera.png` (the numbered gallery) to pick the header image."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'presentation' / 'engine' / 'scripts'))
import iagpack

DAT = Path(__file__).resolve().parent.parent / 'assets' / 'template' / 'template_assets.dat'


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('list', 'get', 'get-all'):
        sys.exit(__doc__)
    names = iagpack.names(DAT)
    if a[0] == 'list':
        print('\n'.join(names)); return
    out = Path(a[-1]); out.mkdir(parents=True, exist_ok=True)
    if a[0] == 'get-all':
        iagpack.extract(DAT, out); print(f'{len(names)} files -> {out}'); return
    key = a[1]
    hit = [n for n in names if n == key or (key.isdigit() and n.startswith(f'imagenes/IAG_{int(key):02d}_'))]
    if not hit:
        sys.exit(f'not found: {key}. Run: template_assets.py list')
    for n in hit:
        p = out / Path(n).name; p.write_bytes(iagpack.read(DAT, n)); print(p)


if __name__ == '__main__':
    main()
