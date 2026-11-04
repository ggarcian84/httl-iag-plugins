/* formula-model-kit.js — helpers to write the model's outputs as live Excel formulas (Outputs, Summary and the model sheets)
   into the workbook that Export model builds with ExcelJS, in a way desktop Excel opens without "Repair".
   See SKILL.md section 13 ("Export model with the outputs as formulas").
   (readable sheets, one row per thing, links to the inputs in green, a Summary with
   one column per scenario and the check against the tool). mirror() and the slot layout are the older slot style (Calc_*),
   only for models that must take new entities in Excel without a new export.

   Rules this kit enforces:
   - No shared formulas: ExcelJS fillFormula() writes <f t="shared"> that desktop Excel deletes ("Registros quitados: Fórmula
     compartida") although LibreOffice computes them. FILL() writes one plain formula per cell, moving the relative references of
     the top-left formula like a copy-paste.
   - Array (CSE) formulas only for the INDIRECT mirrors (mirror()): one <f t="array" ref> on the top-left cell is valid.
   - Sheet names written as Excel writes them: bare when a plain identifier, quoted (quotes doubled) otherwise.
   - Frozen panes only with a split > 0.

   Usage (inside the export function, after the input sheets are written):
     const K = formulaKit(wb);
     const ws = K.mk('Settings', 'Settings — the general assumptions, read from the assumptions sheet', 'Column B links to the inputs.');
     K.FL(ws, 5, 2, `${K.A('Assumptions', 2, 7)}`);              // a link to an input cell, in green
     K.F(ws, 5, 2, `INDEX(${K.q('Assumptions')}!$B:$B,MATCH("Discount rate",${K.q('Assumptions')}!$A:$A,0))`);
     K.FILL(ws, 5, 12, 5, 12 + nQ - 1, `DATE(L$3,3*L$4-2,1)`);          // a block: written for L5, moved for every cell
     K.mirror(K.mk('Calc_Offer_1'), `${K.A('Calc_Setup', 2, 74)}&"_Offer"`, 850, 44);  // a sheet read by the entity's name
     ...
     wb.calcProperties.fullCalcOnLoad = true;
     console.log(K.stats());                                           // formula text per sheet (keep it in tens of MB)
*/
function formulaKit(wb, opts = {}) {
  const TAB = opts.tabColor || 'FF819095'; // grey tabs for the calc sheets
  const HEAD = { font: { bold: true, color: { argb: 'FFFFFFFF' } }, fill: { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF233038' } } };

  // column number -> letters
  const L = (c) => { let s = ''; while (c > 0) { const m = (c - 1) % 26; s = String.fromCharCode(65 + m) + s; c = Math.floor((c - 1) / 26); } return s; };
  // sheet name as Excel writes it in a formula
  const q = (n) => {
    n = String(n);
    const bare = /^[A-Za-z_][A-Za-z0-9_]*$/.test(n) && !/^[A-Za-z]{1,3}[0-9]+$/.test(n) && !/^(TRUE|FALSE|R|C|RC)$/i.test(n);
    return bare ? n : `'${n.replace(/'/g, "''")}'`;
  };
  // a cell (absolute by default) and a range, optionally on another sheet
  const A = (sh, c, r, ac = true, ar = true) => `${sh ? q(sh) + '!' : ''}${ac ? '$' : ''}${L(c)}${ar ? '$' : ''}${r}`;
  const RG = (sh, c1, r1, c2, r2) => `${sh ? q(sh) + '!' : ''}$${L(c1)}$${r1}:$${L(c2)}$${r2}`;
  const COL = (sh, c1, c2 = c1) => `${sh ? q(sh) + '!' : ''}$${L(c1)}:$${L(c2)}`; // whole columns: short and fast inside INDEX

  /* ---- reference translator: a formula written for the top-left cell of a block, moved to (dr, dc) ---- */
  // skipped: "strings", 'quoted sheet'! and bare sheet names!; moved: A1 refs ($ parts kept) and column ranges L:L
  const TOK = /"(?:[^"]|"")*"|'(?:[^']|'')*'!|[A-Za-z_][A-Za-z0-9_.]*!|(?<![A-Za-z0-9_.$])(\$?)([A-Z]{1,3}):(\$?)([A-Z]{1,3})(?![0-9A-Za-z_(])|(?<![A-Za-z0-9_.$])(\$?)([A-Z]{1,3})(\$?)([0-9]+)(?![0-9A-Za-z_(])/g;
  const cnum = (s) => { let c = 0; for (let i = 0; i < s.length; i++) c = c * 26 + s.charCodeAt(i) - 64; return c; };
  const compile = (f) => {
    const parts = []; let last = 0, m;
    TOK.lastIndex = 0;
    while ((m = TOK.exec(f))) {
      if (m[2] === undefined && m[6] === undefined) continue;
      parts.push(f.slice(last, m.index));
      if (m[2] !== undefined) parts.push([m[1] === '$', cnum(m[2]), true, 0, m[3] === '$', cnum(m[4])]);
      else parts.push([m[5] === '$', cnum(m[6]), m[7] === '$', +m[8]]);
      last = m.index + m[0].length;
    }
    parts.push(f.slice(last));
    return parts;
  };
  const emit = (parts, dr, dc) => {
    let s = parts[0];
    for (let i = 1; i < parts.length; i += 2) {
      const x = parts[i];
      if (x.length === 6) s += `${x[0] ? '$' : ''}${L(x[0] ? x[1] : x[1] + dc)}:${x[4] ? '$' : ''}${L(x[4] ? x[5] : x[5] + dc)}`;
      else s += `${x[0] ? '$' : ''}${L(x[0] ? x[1] : x[1] + dc)}${x[2] ? '$' : ''}${x[2] ? x[3] : x[3] + dr}`;
      s += parts[i + 1];
    }
    return s;
  };
  const move = (f, dr, dc) => emit(compile(f), dr, dc);

  /* ---- writing cells ---- */
  const F = (ws, r, c, f, fmt) => { const cell = ws.getCell(r, c); cell.value = { formula: f }; if (fmt) cell.numFmt = fmt; return cell; };
  const V = (ws, r, c, v, fmt) => { const cell = ws.getCell(r, c); cell.value = v; if (fmt) cell.numFmt = fmt; return cell; };
  const LINK = { color: { argb: 'FF1C7A45' } }; // semantic link colour: a cell that links to an input sheet
  const FL = (ws, r, c, f, fmt) => { const cell = F(ws, r, c, f, fmt); cell.font = LINK; return cell; };
  const H = (ws, r, c, v) => { const cell = V(ws, r, c, v); cell.font = HEAD.font; cell.fill = HEAD.fill; return cell; };
  // a block r1..r2 × c1..c2 with one formula written for (r1, c1): a plain formula in every cell, never a shared one
  const FILL = (ws, r1, c1, r2, c2, f, fmt) => {
    if (r2 < r1 || c2 < c1) return;
    const parts = compile(f);
    for (let r = r1; r <= r2; r++) {
      const row = ws.getRow(r);
      for (let c = c1; c <= c2; c++) { const cell = row.getCell(c); cell.value = { formula: emit(parts, r - r1, c - c1) }; if (fmt) cell.numFmt = fmt; }
    }
  };
  // a calc sheet: grey tab, title (row 1), plain-words note (row 2); headers on row 4, data from row 5
  const sheets = {};
  const mk = (name, title, notes) => {
    const ws = wb.addWorksheet(name, { properties: { tabColor: { argb: TAB } } });
    if (title) { ws.getCell(1, 1).value = title; ws.getCell(1, 1).font = { bold: true, size: 13, color: { argb: 'FFC2400C' } }; }
    if (notes) { ws.getCell(2, 1).value = notes; ws.getCell(2, 1).font = { italic: true, color: { argb: 'FF415057' } }; }
    sheets[name] = ws;
    return ws;
  };
  const freeze = (ws, xSplit, ySplit) => { if (xSplit > 0 || ySplit > 0) ws.views = [{ state: 'frozen', xSplit: xSplit || 0, ySplit: ySplit || 0 }]; };
  // A1:<cols><rows> of the sheet whose name is the text formula `nameExpr` (e.g. a provider name & "_Offer"), as one array
  // (CSE) formula on A1: a renamed or new entity is followed as long as its sheet carries the same name. Blank -> "".
  const mirror = (ws, nameExpr, rows, cols) => {
    const ref = `A1:${L(cols)}${rows}`;
    const ind = `INDIRECT("'"&${nameExpr}&"'!${ref}")`;
    ws.fillFormula(ref, `IFERROR(IF(${ind}="","",${ind}),"")`, null, 'array');
  };

  /* ---- text rules shared by most models ---- */
  const yesNo = (x, d) => `IF(OR(${x}="yes",${x}="y",${x}="true",${x}="si",${x}="sí",${x}="1"),1,IF(OR(${x}="no",${x}="n",${x}="false",${x}="0"),0,${d}))`;
  const pctOf = (x) => `IF(ISNUMBER(${x}),IF(${x}>1,${x}/100,${x}),IFERROR(VALUE(SUBSTITUTE(${x},"%",""))/100,0))`; // 13, 13% or 0.13
  const numOf = (x) => `IF(ISNUMBER(${x}),${x},IFERROR(VALUE(TRIM(${x}&"")),0))`;
  const dateOf = (x) => `IF(ISNUMBER(${x}),INT(${x}),IFERROR(DATEVALUE(LEFT(TRIM(${x}&""),10)),""))`; // serial or ISO text
  const valueOf = (sheet, label, col = 'B') => `INDEX(${q(sheet)}!$${col}:$${col},MATCH("${label}",${q(sheet)}!$A:$A,0))`;

  /* ---- size: formula text per sheet (plain formulas cost text; keep the total in tens of MB) ---- */
  const stats = () => {
    const per = {}; let tot = 0, cells = 0, max = 0, where = '';
    wb.worksheets.forEach((ws) => ws.eachRow({ includeEmpty: false }, (row) => row.eachCell({ includeEmpty: false }, (c) => {
      const v = c.value;
      if (v && typeof v === 'object' && typeof v.formula === 'string') {
        const n = v.formula.length; tot += n; cells++; per[ws.name] = (per[ws.name] || 0) + n;
        if (n > max) { max = n; where = `${ws.name}!${c.address}`; }
      }
    })));
    return { cells, MB: +(tot / 1e6).toFixed(1), longest: max, longestAt: where, overLimit: max > 8192,
      topSheets: Object.entries(per).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => `${k}: ${(n / 1e6).toFixed(1)} MB`) };
  };

  return { L, q, A, RG, COL, move, F, FL, LINK, V, H, FILL, mk, freeze, mirror, yesNo, pctOf, numOf, dateOf, valueOf, stats, sheets, HEAD };
}
if (typeof module !== 'undefined') module.exports = { formulaKit };
