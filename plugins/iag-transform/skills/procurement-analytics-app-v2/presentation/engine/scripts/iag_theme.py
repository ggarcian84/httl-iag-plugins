"""Tema IAG Transform (paleta, tipografía, medidas) y medición de texto.
Todo en puntos (diapositiva 16:9 = 960 x 540 pt). Sin dependencias de plataforma."""
from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

SW, SH = 960.0, 540.0          # tamaño de diapositiva (pt)
EMU = 12700

# --- Paleta (extraída de la plantilla IAG Transform y de la presentación de referencia) ---
ORANGE = "F15D22"      # acento principal
ORANGE_LIGHT = "F99357"
ORANGE_DARK = "C2400C"
ORANGE_AMBER = "F99357"
PEACH = "FDD9C4"       # bordes / separadores
CREAM = "FEEDE4"       # fondo claro (degradado final)
NAVY = "233038"        # texto/fondo oscuro
SLATE = "415057"       # texto secundario
STEEL = "4B6778"
GREY = "819095"
MIST = "F3F6F6"
AQUA = "E0F2F3"
GREEN = "2F9E5B"
GREEN_DARK = "2F9E5B"
YELLOW = "E6A700"
WHITE = "FFFFFF"

# Degradados de marca (stops: (pos 0-100, hex, alpha 0-100))
G_DARK_HERO = [(0, NAVY), (50, "B42F2F"), (100, ORANGE)]            # portada
G_DARK_SECTION = [(0, NAVY), (50, "40484B"), (100, "D95507")]       # separadores
G_PANEL = [(0, NAVY), (50, "B42F2F"), (100, ORANGE)]                # panel oscuro->naranja
G_CHIP = [(0, ORANGE_LIGHT), (100, ORANGE)]                         # chip de icono
G_BADGE = [(0, ORANGE_LIGHT), (100, ORANGE_DARK)]                   # píldora/badge
G_CARD_A = [(0, "F9A477"), (100, ORANGE)]
G_CARD_B = [(0, ORANGE_LIGHT), (100, "D95507")]
G_CARD_C = [(0, ORANGE), (100, ORANGE_DARK)]
G_CARD_D = [(0, STEEL), (100, NAVY)]
G_LIGHT_BG = [(0, WHITE), (100, CREAM)]
G_CTA = [(0, ORANGE_LIGHT), (50, ORANGE), (100, ORANGE_DARK)]

FONT = "Arial"

# --- Medición de texto (Arial real si existe; si no, estimación) ---
_FONT_CANDIDATES = {
    False: ["/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/liberation/LiberationSans-Regular.ttf", "/Library/Fonts/Arial.ttf"],
    True: ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
           "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
           "/usr/share/fonts/liberation/LiberationSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf"],
}


def font_path(bold: bool) -> str | None:
    for p in _FONT_CANDIDATES[bool(bold)]:
        if os.path.exists(p):
            return p
    return None


@lru_cache(maxsize=256)
def _font(size_x10: int, bold: bool):
    p = font_path(bold)
    if p:
        try:
            return ImageFont.truetype(p, size_x10)  # 10x para precisión subpíxel
        except Exception:
            pass
    return None


def text_width(s: str, size: float, bold: bool = False) -> float:
    f = _font(int(round(size * 10)), bold)
    if f is None:
        return len(s) * size * (0.58 if bold else 0.53)
    return f.getlength(s) / 10.0


def wrap_lines(text: str, width: float, size: float, bold: bool = False) -> list[str]:
    """Ajuste de línea tipo PowerPoint (por palabras; respeta saltos \\n)."""
    out: list[str] = []
    for para in str(text).split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else cur + " " + w
            if text_width(trial, size, bold) <= width or not cur:
                cur = trial
                # palabra sola más ancha que la caja: se parte (PowerPoint también la corta)
                while text_width(cur, size, bold) > width and len(cur) > 1:
                    k = len(cur)
                    while k > 1 and text_width(cur[:k], size, bold) > width:
                        k -= 1
                    out.append(cur[:k]); cur = cur[k:]
            else:
                out.append(cur); cur = w
        out.append(cur)
    return out


LINE_H = 1.2   # altura de línea relativa (Arial ≈ 1.15 + margen)


def text_height(text: str, width: float, size: float, bold: bool = False, line_h: float = LINE_H) -> float:
    return len(wrap_lines(text, width, size, bold)) * size * line_h


def fit_size(text: str, width: float, height: float, size: float, bold: bool = False, min_size: float = 9,
             line_h: float = LINE_H) -> float:
    """Mayor tamaño ≤ size cuyo texto cabe en (width x height)."""
    s = size
    while s > min_size and text_height(text, width, s, bold, line_h) > height + 0.5:
        s -= 0.5
    return s


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


_TINTS = {"o": (0xF1, 0x5D, 0x22), "d": (0x23, 0x30, 0x38)}

_ICON_DIR: Path | None = None


def _unpack(pack_name: str, marker: str, prefix: str) -> Path:
    """Unpack assets/<pack_name> (an IAGP1 pack, see iagpack.py) once into the temp folder and reuse it; safe with concurrent processes."""
    import shutil
    import tempfile
    import iagpack
    z = skill_root() / "assets" / pack_name
    st = z.stat()
    d = Path(tempfile.gettempdir()) / "iag_studio_icons" / f"{prefix}_{st.st_size}_{int(st.st_mtime)}"
    if not (d / marker).exists():
        tmp = d.with_name(d.name + f"_tmp{os.getpid()}")
        iagpack.extract(z, tmp)
        try:
            tmp.rename(d)
        except OSError:                       # another process unpacked it first
            shutil.rmtree(tmp, ignore_errors=True)
    return d


def icon_dir() -> Path:
    """Folder with the white icon PNGs (`<name>.w.png`: 150 Lucide + the 20 IAG template icons `iag-*`) and INDEX.txt. They travel in ONE pack,
    assets/icons.dat (a skill with hundreds of loose files, or with nested zips, cannot be uploaded); unpacked once into the temp folder."""
    global _ICON_DIR
    if _ICON_DIR is None:
        _ICON_DIR = _unpack("icons.dat", "INDEX.txt", "pack")
    return _ICON_DIR


def template_path() -> Path:
    """The corporate template (.pptx), stored in assets/iag_template.dat so no .pptx (a zip) sits inside the skill."""
    return _unpack("iag_template.dat", "iag_template.pptx", "tpl") / "iag_template.pptx"


def icon_path(name: str, tone: str = "w") -> Path | None:
    """tone: w=blanco, o=naranja, d=navy. Solo se guarda el blanco; los demás colores se generan y cachean al vuelo."""
    base = icon_dir() / f"{name}.w.png"
    if not base.exists():
        return None
    if tone == "w":
        return base
    import tempfile
    from PIL import Image
    cache = Path(tempfile.gettempdir()) / "iag_studio_icons"
    cache.mkdir(exist_ok=True)
    out = cache / f"{name}.{tone}.png"
    if not out.exists():
        im = Image.open(base).convert("RGBA")
        solid = Image.new("RGBA", im.size, _TINTS[tone] + (255,))
        solid.putalpha(im.getchannel("A"))
        solid.save(out)
    return out


def icon_names() -> list[str]:
    idx = icon_dir() / "INDEX.txt"
    return idx.read_text().split() if idx.exists() else []
