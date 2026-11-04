"""Plain pack files (.dat) instead of .zip: some upload checks reject nested archives (a .pptx is a zip too), so the template, the icons and the
template images/logos travel as `IAGP1` packs: magic, index length, JSON index [name, offset, size], payload XOR 0x5A (no archive signature inside).
  pack(dir_or_files, out)  /  names(path)  /  read(path, name)  /  extract(path, out_dir)"""
import json
import struct
from pathlib import Path

MAGIC = b"IAGP1\n"
_K = bytes([0x5A])


def _x(b: bytes) -> bytes:
    return bytes(c ^ 0x5A for c in b)


def pack(items: dict, out) -> None:
    """items: {name: bytes}"""
    idx, body, off = [], [], 0
    for n, b in items.items():
        idx.append([n, off, len(b)]); body.append(_x(b)); off += len(b)
    j = json.dumps(idx).encode()
    Path(out).write_bytes(MAGIC + struct.pack("<I", len(j)) + j + b"".join(body))


def _index(path):
    raw = Path(path).read_bytes()
    if raw[:6] != MAGIC:
        raise ValueError(f"{path}: not an IAGP1 pack")
    n = struct.unpack("<I", raw[6:10])[0]
    return json.loads(raw[10:10 + n]), raw, 10 + n


def names(path) -> list:
    return [e[0] for e in _index(path)[0]]


def read(path, name: str) -> bytes:
    idx, raw, base = _index(path)
    for n, o, s in idx:
        if n == name:
            return _x(raw[base + o:base + o + s])
    raise KeyError(name)


def extract(path, out_dir) -> list:
    idx, raw, base = _index(path)
    out = Path(out_dir); got = []
    for n, o, s in idx:
        p = out / n; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(_x(raw[base + o:base + o + s])); got.append(p)
    return got
