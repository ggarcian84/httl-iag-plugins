/* xlsx-slim.js (v3n): Load Model drops the formula-model sheets of an exported workbook before parsing and embedding it.
   Fill MODEL_OUTPUT_SHEETS with the sheet names your Export model adds (set window.MODEL_OUTPUT_SHEETS, or edit the list below: it must hold exactly the sheets your export adds). Needs SheetJS (XLSX.CFB). */
/* The sheets of the formula model (and the information sheets) that Export model adds to the inputs workbook: outputs, never read back. */
const MODEL_OUTPUT_SHEETS = new Set(window.MODEL_OUTPUT_SHEETS || [
  // the information and output sheets every formula export writes ...
  'Contents', 'Template_Info', 'Changes', 'Outputs', 'Guide', 'Summary', 'Settings', 'Scenarios', 'Scenario_cost',
  // ... plus the model sheets of YOUR export (one per step)
]);
const isModelOutputSheet = (n) => MODEL_OUTPUT_SHEETS.has(n) || /^Calc_/i.test(n);
/* The same .xlsx without those sheets (the zip is edited: the input sheets stay byte for byte). Any problem: the file as it is. */
function slimInputsWorkbook(buf) {
  try {
    const CFB = XLSX.CFB, dec = new TextDecoder(), enc = new TextEncoder();
    const z = CFB.read(new Uint8Array(buf), { type: 'array' });
    const get = (p) => { const e = CFB.find(z, '/' + p); return e && e.content ? dec.decode(e.content) : null; };
    const put = (p, txt) => { CFB.utils.cfb_add(z, '/' + p, enc.encode(txt)); };
    const del = (p) => { if (CFB.find(z, '/' + p)) CFB.utils.cfb_del(z, '/' + p); };
    const wbx = get('xl/workbook.xml'), rels = get('xl/_rels/workbook.xml.rels'), ct = get('[Content_Types].xml');
    if (!wbx || !rels || !ct) return buf;
    const relTarget = {};
    rels.replace(/<Relationship\b[^>]*>/g, (r) => { const id = (r.match(/\bId="([^"]+)"/) || [])[1], tg = (r.match(/\bTarget="([^"]+)"/) || [])[1]; if (id) relTarget[id] = tg; return r; });
    const drop = [], keepNames = [];
    const unx = (s) => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'");
    let wb2 = wbx.replace(/<sheet\b[^>]*\/>/g, (tag) => {
      const name = unx((tag.match(/\bname="([^"]*)"/) || [])[1] || ''), rid = (tag.match(/\br:id="([^"]+)"/) || [])[1];
      if (!isModelOutputSheet(name)) { keepNames.push(name); return tag; }
      drop.push({ name, rid, target: relTarget[rid] }); return '';
    });
    if (!drop.length || !keepNames.length) return buf;
    // defined names that point at a dropped sheet (filters, print areas) go too; the local ones are renumbered by position, so all local ones are dropped
    wb2 = wb2.replace(/<definedName\b[^>]*>[\s\S]*?<\/definedName>/g, (d) => (/\blocalSheetId=/.test(d) || drop.some((x) => d.includes(x.name.replace(/&/g, '&amp;') + '!') || d.includes("'" + x.name.replace(/&/g, '&amp;') + "'!")) ? '' : d)).replace(/<definedNames>\s*<\/definedNames>/, '');
    put('xl/workbook.xml', wb2);
    const dropIds = new Set(drop.map((x) => x.rid));
    let rels2 = rels.replace(/<Relationship\b[^>]*>/g, (r) => { const id = (r.match(/\bId="([^"]+)"/) || [])[1], ty = (r.match(/\bType="([^"]+)"/) || [])[1] || ''; return dropIds.has(id) || /calcChain$/.test(ty) ? '' : r; });
    put('xl/_rels/workbook.xml.rels', rels2);
    let ct2 = ct;
    drop.forEach((x) => {
      if (!x.target) return;
      const path = x.target.replace(/^\/?(xl\/)?/, 'xl/');
      del(path);
      del(path.replace(/([^/]+)$/, '_rels/$1.rels'));
      ct2 = ct2.replace(new RegExp('<Override[^>]*PartName="/' + path.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '"[^>]*/>'), '');
    });
    del('xl/calcChain.xml');
    ct2 = ct2.replace(/<Override[^>]*PartName="\/xl\/calcChain\.xml"[^>]*\/>/, '');
    put('[Content_Types].xml', ct2);
    const out = CFB.write(z, { type: 'array', fileType: 'zip', compression: true });
    return out instanceof ArrayBuffer ? out : new Uint8Array(out).buffer;
  } catch (e) {
    console.warn('Could not leave out the model sheets', e);
    return buf;
  }
}
