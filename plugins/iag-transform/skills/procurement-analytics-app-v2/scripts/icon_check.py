#!/usr/bin/env python3
"""icon_check.py: fail when an inline icon of a tool can fall back to the SVG default paint (black).

Usage: python scripts/icon_check.py tool.html [more.html ...]

An "icon" is any <svg> that carries class "ic" (or "ic-l") or a data-icon attribute. Rules (SKILL.md, section 4):
  * Lucide / stroke icons (viewBox "0 0 24 24", or a data-icon that does not start with "iag-"):
      fill="none" (or class ic-l) AND stroke="currentColor" (or class ic-l); never fill="currentColor".
  * Template / filled icons (viewBox "0 0 68 68", or data-icon "iag-*"): fill="currentColor".
  * No literal colour (#hex, rgb(), a colour name) in the fill/stroke of the <svg> tag: the colour comes from currentColor.
  * Every icon has a viewBox.
  (A missing aria-hidden is only a warning.)
Icons are also found inside JavaScript template strings (the regex reads the whole file).
Exit code 0 = ok, 1 = problems (listed with line numbers).
"""
import re
import sys

SVG_TAG = re.compile(r"<svg\b([^>]*)>", re.I | re.S)
ATTR = re.compile(r"([\w:-]+)\s*=\s*(\"([^\"]*)\"|'([^']*)')", re.S)
OK_PAINT = {"none", "currentcolor", "inherit", "transparent"}


def attrs(tag):
    d = {}
    for m in ATTR.finditer(tag):
        d[m.group(1).lower()] = m.group(3) if m.group(3) is not None else m.group(4)
    return d


def is_icon(a):
    classes = (a.get("class") or "").split()
    return "ic" in classes or "ic-l" in classes or "data-icon" in a


def check(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    problems, warnings, n = [], [], 0
    for m in SVG_TAG.finditer(text):
        a = attrs(m.group(1))
        if not is_icon(a):
            continue
        n += 1
        line = text.count("\n", 0, m.start()) + 1
        name = a.get("data-icon") or (a.get("class") or "?")
        classes = (a.get("class") or "").split()
        vb = re.sub(r"\s+", " ", (a.get("viewbox") or "").strip())
        di = a.get("data-icon") or ""
        fill, stroke = (a.get("fill") or "").lower(), (a.get("stroke") or "").lower()
        stroke_cls = "ic-l" in classes
        if not vb:
            problems.append((line, name, "no viewBox"))
        template = vb == "0 0 68 68" or di.startswith("iag-")
        lucide = vb == "0 0 24 24" or (di and not di.startswith("iag-"))
        if template and lucide and vb == "0 0 24 24":
            problems.append((line, name, "iag-* icon with a 24x24 viewBox"))
        elif template:
            if fill != "currentcolor":
                problems.append((line, name, f'template icon needs fill="currentColor" (has fill="{fill or "-"}": renders black)'))
        elif lucide:
            if not (fill == "none" or stroke_cls):
                problems.append((line, name, f'Lucide icon needs fill="none" or class ic-l (has fill="{fill or "-"}": renders as a black blob)'))
            if fill == "currentcolor":
                problems.append((line, name, 'Lucide icon with fill="currentColor": the strokes become a solid shape'))
            if not (stroke == "currentcolor" or stroke_cls):
                problems.append((line, name, 'Lucide icon needs stroke="currentColor" or class ic-l (no stroke: invisible)'))
        for k, v in (("fill", fill), ("stroke", stroke)):
            if v and v not in OK_PAINT:
                problems.append((line, name, f'literal colour {k}="{v}": use currentColor'))
        if "aria-hidden" not in a and "aria-label" not in a and "role" not in a:
            warnings.append((line, name, 'no aria-hidden="true" (ok if the container sets it)'))
    return n, problems, warnings


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for p in sys.argv[1:]:
        n, probs, warns = check(p)
        print(f"{p}: {n} icons, {len(probs)} problems, {len(warns)} warnings")
        for line, name, msg in probs:
            print(f"  PROBLEM line {line}  [{name}]  {msg}")
        for line, name, msg in warns[:5]:
            print(f"  warning line {line}  [{name}]  {msg}")
        bad += len(probs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
