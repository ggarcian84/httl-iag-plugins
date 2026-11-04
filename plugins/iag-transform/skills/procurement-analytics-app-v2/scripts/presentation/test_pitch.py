#!/usr/bin/env python3
"""Test of the one-slide sales pitch (first slide of every deck): builds a minimal deck with each of the four accents, with an explicit `pitch`
and with the automatic draft, and checks that the pitch is slide 1, the sections are untouched, check_deck finds no errors and the warnings are as expected.
Usage: python3 test_pitch.py   (needs the engine's Python: presentation/engine/.venv if it exists; $IAG_BROWSER is not needed)"""
import json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent.parent / 'presentation' / 'engine'
sys.path.insert(0, str(HERE))
import studio  # noqa: E402

SPEC = {"tool": "Demo Tool", "slides": [
    {"kind": "cover", "section": "Cover", "eyebrow": "DEMO TOOL", "title": "Compare offers on one page", "subtitle": "Line up every offer and see the result.",
     "pills": ["Set up", "Compare", "Decide"], "monogram": "DT", "tiles": [{"icon": "iag-settings", "label": "Setup"}]},
    {"kind": "section", "section": "Why it matters", "title": "Why it matters", "number": "01", "items": "auto"},
    {"kind": "before_after", "title": "From scattered offers to one view", "lead": "Every supplier answers in its own way.",
     "before": {"label": "THE CHALLENGE", "headline": "Offers arrive in different shapes", "points": ["Prices in separate files", "No common reference", "Dates tracked by hand"]},
     "after": {"label": "WITH THE TOOL", "headline": "One view of everything", "points": ["Each offer against the reference", "Compliance next to price", "Key dates in one place"]}},
    {"kind": "cards", "title": "What you get", "lead": "Three things.", "cards": [{"icon": "check", "title": "A", "text": "a"}, {"icon": "check", "title": "B", "text": "b"}]},
    {"kind": "closing", "title": "Ready?", "subtitle": "Try it.", "points": [{"icon": "check", "title": "Compare", "text": "now"}]}]}
PITCH = {"eyebrow": "DEMO TOOL", "title": "Offers never compare themselves. This tool does.", "highlight": "This tool does.", "subtitle": "One reference for every offer.",
         "problems": [{"icon": "file-x", "title": "Separate files"}, {"icon": "scale", "title": "No reference"}, {"icon": "calendar", "title": "Dates by hand"}],
         "solution": {"label": "WITH DEMO TOOL", "headline": "One view", "points": [{"icon": "check", "title": "Against the reference"}, {"icon": "layers", "title": "Side by side"}]},
         "punch": [{"icon": "tag", "label": "Set up"}, {"icon": "layers", "label": "Compare"}, {"icon": "check", "label": "Decide"}]}


def run(accent, with_pitch):
    from pptx import Presentation
    spec = json.loads(json.dumps(SPEC))
    if with_pitch:
        spec["pitch"] = PITCH
    studio.load(studio.find_studio(), accent)
    import build_deck as B
    out = Path(tempfile.mkdtemp()) / f"t_{accent}.pptx"
    warns = B.build(spec, out)
    prs = Presentation(str(out))
    first = [sh.name for sh in prs.slides[0].shapes]
    assert "Propuesta" in first and "Resultado" in first, f"{accent}: slide 1 is not the pitch: {first[:8]}"
    assert len(prs.slides) == len(SPEC["slides"]) + 1, f"{accent}: expected {len(SPEC['slides']) + 1} slides, got {len(prs.slides)}"
    assert "Franja de sección" not in first, f"{accent}: the pitch must not carry a section strip"
    assert bool([w for w in warns if "automáticamente" in w]) == (not with_pitch), f"{accent}: draft warning mismatch: {warns}"
    r = subprocess.run([sys.executable, str(ENGINE / 'scripts' / 'check_deck.py'), str(out)], capture_output=True, text=True)
    assert " 0 errores" in r.stdout, f"{accent}: check_deck: {r.stdout[-300:]}"
    return len(prs.slides)


if __name__ == "__main__":
    n = 0
    for acc in ("orange", "slate", "steel", "peach"):
        for wp in (True, False):
            for m in [k for k in sys.modules if k in ("iag_theme", "iag_prims", "iag_slides", "build_deck")]:
                del sys.modules[m]
            run(acc, wp); n += 1
    print(f"OK: {n} decks (4 accents × explicit pitch / automatic draft), the pitch is slide 1, 0 check_deck errors")
