"""Checks that an exported workbook with a formula model opens in desktop Excel without "Repair" (the parts LibreOffice
forgives), and, on a recalculated copy, that no calc cell shows an error.

    python xlsx_formula_check.py exported.xlsx [recalculated.xlsx]

Fails (exit 1) on: shared formulas (<f t="shared">), formulas over 8,192 characters, formulas that do not tokenise or have
unbalanced parentheses, functions that need the _xlfn. prefix / newer Excel (LET, LAMBDA, XLOOKUP, FILTER...), frozen panes
with no split, formulas inside an array formula's range, and (with the recalculated copy) error values in Calc_* / Summary /
(and the sheets listed with --check-sheets a,b,c) / Outputs.
"""
import html
import re
import sys
import zipfile

from openpyxl.formula import Tokenizer

NEW_FUNCS = re.compile(r'_xlfn\.|_xlws\.|@|(?<![A-Z0-9_.])(LET|LAMBDA|XLOOKUP|XMATCH|FILTER|SORT|SORTBY|UNIQUE|SEQUENCE|MAXIFS|MINIFS|IFS|SWITCH|CONCAT|TEXTJOIN|IFNA)\(', re.I)


def dec(a):
    m = re.match(r'\$?([A-Z]+)\$?(\d+)$', a)
    c = 0
    for ch in m.group(1):
        c = c * 26 + ord(ch) - 64
    return int(m.group(2)), c


def sheet_names(z):
    wbx = z.read('xl/workbook.xml').decode('utf-8')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8')
    rid = {}
    for m in re.finditer(r'<Relationship [^>]*>', rels):
        t = dict(re.findall(r'(\w+)="([^"]*)"', m.group(0)))
        rid[t.get('Id')] = t.get('Target', '').lstrip('/').replace('xl/', '')
    out = {}
    for m in re.finditer(r'<sheet [^>]*>', wbx):
        t = dict(re.findall(r'([\w:]+)="([^"]*)"', m.group(0)))
        out['xl/' + rid.get(t.get('r:id'), '')] = html.unescape(t.get('name', ''))
    return out


def check(path):
    z = zipfile.ZipFile(path)
    names = sheet_names(z)
    problems, n_formulas = [], 0
    for part in sorted(n for n in z.namelist() if n.startswith('xl/worksheets/sheet')):
        s = z.read(part).decode('utf-8')
        name = names.get(part, part)
        n_shared = s.count('t="shared"')
        if n_shared:
            problems.append(f'{name}: {n_shared} shared formulas (Excel removes them)')
        for pane in re.findall(r'<pane [^>]*>', s):
            at = dict(re.findall(r'(\w+)="([^"]*)"', pane))
            if at.get('state') == 'frozen' and float(at.get('xSplit', 0)) == 0 and float(at.get('ySplit', 0)) == 0:
                problems.append(f'{name}: frozen pane without split (Excel repairs the view)')
        arrays = []
        for m in re.finditer(r'<c r="([A-Z]+\d+)"[^>]*>(.*?)</c>', s):
            f = re.search(r'<f([^>]*?)(?:/>|>(.*?)</f>)', m.group(2))
            if not f:
                continue
            at = dict(re.findall(r'(\w+)="([^"]*)"', f.group(1)))
            r, c = dec(m.group(1))
            for (r1, c1, r2, c2) in arrays:
                if r1 <= r <= r2 and c1 <= c <= c2:
                    problems.append(f'{name}!{m.group(1)}: formula inside an array range')
            if at.get('t') == 'array' and 'ref' in at:
                a, b = (at['ref'].split(':') + [at['ref']])[:2]
                (r1, c1), (r2, c2) = dec(a), dec(b)
                arrays.append((r1, c1, r2, c2))
            text = html.unescape(f.group(2) or '')
            if not text:
                continue
            n_formulas += 1
            if len(text) > 8192:
                problems.append(f'{name}!{m.group(1)}: formula of {len(text)} characters (Excel max 8192)')
            bare = re.sub(r'"(?:[^"]|"")*"', '""', text)
            bare = re.sub(r"'(?:[^']|'')*'!", 'S!', bare)
            new = NEW_FUNCS.search(bare)
            if new:
                problems.append(f'{name}!{m.group(1)}: {new.group(0).rstrip("(")} needs a newer Excel')
            try:
                depth = 0
                for tk in Tokenizer('=' + text).items:
                    if tk.subtype == 'OPEN':
                        depth += 1
                    elif tk.subtype == 'CLOSE':
                        depth -= 1
                if depth != 0:
                    raise ValueError('unbalanced parentheses')
            except Exception as e:  # noqa: BLE001
                problems.append(f'{name}!{m.group(1)}: does not parse ({e})')
    return n_formulas, problems


def errors_after_recalc(path, extra=()):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        if not (ws.title.startswith('Calc_') or ws.title in ('Outputs', 'Summary') or ws.title in extra):
            continue
        for row in ws.iter_rows():
            for cell in row:
                v = cell.value
                if isinstance(v, str) and v in ('#N/A', '#VALUE!', '#REF!', '#DIV/0!', '#NUM!', '#NAME?', '#NULL!', 'Err:502', 'Err:504', 'Err:508'):
                    out.append(f'{ws.title}!{cell.coordinate}: {v}')
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--check-sheets')]
    extra = ()
    for i, a in enumerate(sys.argv):
        if a.startswith('--check-sheets'):
            v = a.split('=', 1)[1] if '=' in a else (sys.argv[i + 1] if i + 1 < len(sys.argv) else '')
            extra = tuple(x.strip() for x in v.split(',') if x.strip())
            if '=' not in a and v in args: args.remove(v)
    n, probs = check(args[0])
    if len(args) > 1:
        probs += errors_after_recalc(args[1], extra)
    print(f'{n} formulas checked, {len(probs)} problems')
    for p in probs[:40]:
        print(' -', p)
    sys.exit(1 if probs else 0)
