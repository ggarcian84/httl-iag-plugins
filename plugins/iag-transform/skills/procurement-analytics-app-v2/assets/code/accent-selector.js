/* Accent selector for a tool that does not use kit.js: any colour of the IAG Transform palette (slide 12), derived with contrast, applied to CSS variables.
   Use: paste this file in a <script> in <head> (engine) and call initAccentUI() once the header exists; the header button is
   <button class="hdr-btn" id="accentBtn">…<span>Accent</span></button>. Globals: ACC (name, main, ink, dim, rgb, on, hex, inkHex, dimHex, darkHex) for charts, Excel and PPT,
   applyAccent(value), accentApi. The tool's CSS reads --accent --accent-rgb --accent-ink --accent-dim --on-accent; chart/Excel/PPT code reads ACC at draw / export time
   (never a literal orange) and the tool re-renders its charts on the `accentchange` event. Its CSS (popover) is at the end of this file as ACCENT_UI_CSS.
   The choice is kept in localStorage under window.ACCENT_STORAGE_KEY (set it per tool before this script; default 'tool.accent'). */

/* Accent colour: any colour of the IAG Transform palette (slide 12). Every derived colour is itself a palette colour. */
(function () {
  const root = document.documentElement;
const PAL = { theme: ['FFFFFF', '233038', 'E0F2F3', '1D1D1B', 'F15D22', 'F9A477', 'FDD9C4', '415057', '819095', 'C1D1D3'],
    custom: ['1D1D1B', '233038', '425057', '819095', 'C1D1D4', 'E0F1F3', 'EB5C1E', 'EE7432', 'F5A478', 'FCD8C4'],
    names: { white: 'FFFFFF', asphalt: '233038', 'light-blue': 'E0F2F3', 'asphalt-plus-1': '1D1D1B', orange: 'F15D22', peach: 'F9A477', 'light-peach': 'FDD9C4', slate: '415057', steel: '819095', 'grey-blue': 'C1D1D3',
      'asphalt-minus-1': '425057', 'asphalt-minus-2': '819095', 'asphalt-minus-3': 'C1D1D4', 'orange-minus-1': 'EE7432', 'orange-minus-2': 'F5A478', 'orange-minus-3': 'FCD8C4' } };
  const hx = (s) => [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16));
  const th = (t) => t.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('').toUpperCase();
  function toHls(c) { const [r, g, b] = hx(c).map((v) => v / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
    if (mx !== mn) { const d = mx - mn; s = l > .5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? ((g - b) / d + (g < b ? 6 : 0)) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h /= 6; } return [h, l, s]; }
  function fromHls(h, l, s) { const f = (p, q, t) => { t = (t + 1) % 1; return t < 1 / 6 ? p + (q - p) * 6 * t : t < .5 ? q : t < 2 / 3 ? p + (q - p) * (2 / 3 - t) * 6 : p; };
    if (!s) return th([l * 255, l * 255, l * 255]); const q = l < .5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q; return th([f(p, q, h + 1 / 3) * 255, f(p, q, h) * 255, f(p, q, h - 1 / 3) * 255]); }
  const lum = (c, m, o) => { const [h, l, s] = toHls(c); return fromHls(h, Math.min(1, l * m + o), s); };
  function tints(c) { if (c === 'FFFFFF') return [.95, .85, .75, .65, .5].map((f) => th([255 * f, 255 * f, 255 * f]));   // same rules as scripts/palette.py
    const l = toHls(c)[1];
    if (l < .2) return [[.1, .9], [.25, .75], [.5, .5], [.75, .25], [.9, .1]].map(([m, o]) => lum(c, m, o));
    if (l > .8) return [.9, .75, .5, .25, .1].map((m) => lum(c, m, 0));
    return [lum(c, .2, .8), lum(c, .4, .6), lum(c, .6, .4), lum(c, .75, 0), lum(c, .5, 0)]; }
  const dist = (u, v) => hx(u).reduce((q, x, k) => q + (x - hx(v)[k]) ** 2, 0);
  const lin = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
  const relL = (c) => { const [r, g, b] = hx(c).map(lin); return .2126 * r + .7152 * g + .0722 * b; };
  const ratio = (a, b) => { const x = relL(a), y = relL(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const palSet = (() => { const s = new Set([...PAL.theme, ...PAL.custom]); PAL.theme.forEach((c) => tints(c).forEach((t) => s.add(t))); return s; })();
  const SERIES = ['415057', 'F15D22', 'C1D1D3', 'F9A477', '819095', '233038', 'FDD9C4'];
  const TICK = (c) => `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23${c}' stroke-width='3.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M20 6 9 17l-5-5'/%3E%3C/svg%3E")`;
  function accentTokens(value) {
    let c = String(value == null ? 'orange' : value).trim().toLowerCase().replace(/^#/, '');
    if (PAL.names[c]) c = PAL.names[c];
    if (!/^[0-9a-f]{6}$/i.test(c)) return { ok: false, why: 'Unknown palette colour: ' + value };
    c = c.toUpperCase(); if (!palSet.has(c)) return { ok: false, why: '#' + c + ' is not in the IAG palette (slide 12)' };
    /* every derived colour is a palette colour: the ramp is the family of c (its theme colour and the 5 tints), light to dark; c's neighbours give the tokens */
    const fam = PAL.theme.find((f) => f === c || tints(f).includes(c)) || PAL.theme.filter((f) => f !== 'FFFFFF').sort((u, v) => dist(u, c) - dist(v, c))[0];
    const ramp = [...new Set([fam, ...tints(fam), c])].sort((u, v) => relL(v) - relL(u)), i0 = ramp.indexOf(c), n = ramp.length;
    const at = (k) => ramp[Math.max(0, Math.min(n - 1, k))], dk = ramp.slice(i0);
    const ink = dk.find((x) => ratio(x, 'FFFFFF') >= 4.5) || dk[dk.length - 1], icon = dk.find((x) => ratio(x, 'FFFFFF') >= 3) || dk[dk.length - 1];
    const wash = at(i0 - 3), soft = at(i0 - 2), lo = at(i0 - 1), hi = at(i0 + 1);
    const brand = c === 'F15D22' || c === 'EB5C1E';   // the brand orange keeps white text (3.3:1, bold UI text); any other colour needs 4.5:1 for white, else dark ink
    const onAcc = brand || ratio('FFFFFF', c) >= 4.5 ? 'FFFFFF' : '233038', cr = ratio(onAcc, c);
    if (cr < 3.3) return { ok: false, why: '#' + c + ' gives only ' + cr.toFixed(1) + ':1 for text on it (3.3:1 needed)' };
    if (ratio(ink, 'FFFFFF') < 4.5) return { ok: false, why: '#' + c + ' is too light for accent-coloured text on white (no darker palette shade reaches 4.5:1)' };
    const s = SERIES.slice(), i = s.indexOf(c);
    if (c !== 'F15D22') { if (i >= 0) { s[i] = s[1]; s[1] = c; } else { s[6] = s[1]; s[1] = c; } }
    const rgb = hx(c).join(',');
    const tokens = { '--accent': '#' + c, '--accent-rgb': rgb, '--accent-ink': '#' + ink, '--accent-icon': '#' + icon, '--accent-wash': '#' + wash, '--accent-soft': '#' + soft,
      '--accent-grad': `linear-gradient(135deg,#${lo === c ? wash : lo} 0%,#${c} 55%,#${hi} 100%)`, '--on-accent': '#' + onAcc, '--tick': TICK(onAcc) };
    s.forEach((x, k) => (tokens['--c' + (k + 1)] = '#' + x));
    return { ok: true, ramp, accent: '#' + c, contrast: { onAccent: +cr.toFixed(2), ink: +ratio(ink, 'FFFFFF').toFixed(2), icon: +ratio(icon, 'FFFFFF').toFixed(2) }, tokens, series: s };
  };
  
  window.ACC = { name: 'orange', main: '#f15d22', ink: '#c2400c', dim: '#feede4', rgb: '241,93,34', on: '#ffffff', hex: 'F15D22', inkHex: 'C2400C', dimHex: 'FEEDE4', darkHex: 'F15D22' };
  window.accentApi = { PAL, tints, accentTokens, palSet, ratio };
  window.applyAccent = function (value, quiet) {
    const r = accentTokens(value); if (!r.ok) return r;
    const T = r.tokens, c = T['--accent'].slice(1);
    const dark = r.ramp.slice(0, r.ramp.indexOf(c) + 1).reverse().find((x) => ratio(x, '233038') >= 4.5) || r.ramp[0];
    Object.assign(window.ACC, { name: String(value), main: '#' + c.toLowerCase(), ink: T['--accent-ink'].toLowerCase(), dim: T['--accent-wash'].toLowerCase(), rgb: T['--accent-rgb'], on: T['--on-accent'].toLowerCase(), hex: c, inkHex: T['--accent-ink'].slice(1), dimHex: T['--accent-wash'].slice(1), darkHex: dark });
    const A = window.ACC, s = root.style;
    s.setProperty('--accent', A.main); s.setProperty('--accent-rgb', A.rgb); s.setProperty('--accent-ink', A.ink); s.setProperty('--accent-dim', A.dim);
    s.setProperty('--accent-grad', A.main); s.setProperty('--on-accent', A.on); s.setProperty('--gold', A.main); s.setProperty('--ring', '0 0 0 4px rgba(' + A.rgb + ',.16)');
    root.setAttribute('data-accent', A.name);
    if (!quiet) { try { localStorage.setItem(window.ACCENT_STORAGE_KEY || 'tool.accent', A.name); } catch (e) {} }
    window.dispatchEvent(new CustomEvent('accentchange', { detail: r })); return r;
  };
  try { const v = localStorage.getItem(window.ACCENT_STORAGE_KEY || 'tool.accent'); if (v && v !== 'orange') window.applyAccent(v, true); } catch (e) {}
})();


function initAccentUI() {
(function () {
  const btn = document.getElementById('accentBtn'); if (!btn) return;
  const api = window.accentApi, NAMES = { 'FFFFFF': 'White', '233038': 'Asphalt', 'E0F2F3': 'Light blue', '1D1D1B': 'Asphalt Plus 1', 'F15D22': 'Transform Orange', 'F9A477': 'Peach', 'FDD9C4': 'Light peach', '415057': 'Slate', '819095': 'Steel', 'C1D1D3': 'Grey-blue' };
  let menu = null;
  const rows = () => api.PAL.theme.filter((c) => c !== 'FFFFFF').map((c) => [NAMES[c], [c, ...api.tints(c)]]).concat([['Custom colours', api.PAL.custom.filter((c, i, a) => a.indexOf(c) === i)]]);
  function build() {
    menu = document.createElement('div'); menu.className = 'accent-menu'; menu.id = 'accentMenu'; menu.setAttribute('role', 'dialog'); menu.setAttribute('aria-label', 'Accent colour'); menu.hidden = true;
    let h = '<h4>Accent colour</h4><p>Any colour of the IAG Transform palette. It colours the tool, the Excel and the PowerPoint you export. Colours that would be unreadable are disabled.</p>';
    rows().forEach(([name, list]) => {
      h += '<div class="acc-row"><b title="' + name + '">' + name + '</b><span class="acc-list">' + list.map((c) => { const r = api.accentTokens(c); return '<button type="button" class="acc-sw" data-c="' + c + '" style="background:#' + c + '" title="#' + c + (r.ok ? '' : ' — ' + r.why) + '"' + (r.ok ? '' : ' disabled') + ' aria-pressed="false" aria-label="' + name + ' #' + c + '"></button>'; }).join('') + '</span></div>';
    });
    h += '<div class="acc-foot"><span id="accCur"></span><button type="button" data-acc-reset>Back to orange</button></div>';
    menu.innerHTML = h; document.body.appendChild(menu);
    menu.addEventListener('click', (e) => { const sw = e.target.closest('.acc-sw'); if (sw && !sw.disabled) pick(sw.dataset.c); if (e.target.closest('[data-acc-reset]')) pick('F15D22'); });
  }
  function mark() { const cur = window.ACC.hex; menu.querySelectorAll('.acc-sw').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.c === cur))); menu.querySelector('#accCur').textContent = '#' + cur; }
  function pick(c) {
    window.applyAccent(c);
    mark(); try { if (typeof renderAll === 'function' && MODEL && MODEL.fleet && MODEL.fleet.length) renderAll(); } catch (e) { console.warn(e); }
  }
  function place() { const r = btn.getBoundingClientRect(); menu.style.top = Math.min(r.bottom + 8, innerHeight - menu.offsetHeight - 8) + 'px'; menu.style.left = Math.max(12, Math.min(r.right - menu.offsetWidth, innerWidth - menu.offsetWidth - 12)) + 'px'; }
  function toggle(open) { if (!menu) build(); menu.hidden = !open; btn.setAttribute('aria-expanded', String(open)); if (open) { mark(); place(); } }
  btn.addEventListener('click', (e) => { e.stopPropagation(); toggle(!menu || menu.hidden); });
  document.addEventListener('click', (e) => { if (menu && !menu.hidden && !e.target.closest('#accentMenu')) toggle(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu && !menu.hidden) toggle(false); });
  addEventListener('resize', () => { if (menu && !menu.hidden) place(); });
})();
}
/* popover CSS (put it in a <style>) */
const ACCENT_UI_CSS = `
  .accent-menu{position:fixed; z-index:9000; background:#fff; border:1px solid var(--line); border-radius:14px; padding:14px 16px 12px; box-shadow:0 18px 40px -16px rgba(35,48,56,.45); width:372px; max-width:calc(100vw - 24px);}
  .accent-menu h4{margin:0 0 2px; font-size:13px; color:var(--ink);} .accent-menu p{margin:0 0 10px; font-size:11.5px; color:var(--ink-soft);}
  .accent-menu .acc-row{display:flex; gap:5px; margin:0 0 5px; align-items:flex-start;}
  .accent-menu .acc-list{display:flex; flex-wrap:wrap; gap:5px; flex:1; min-width:0;}   /* a long row (Custom colours: 10) wraps inside the box */
  .accent-menu .acc-row b{width:106px; line-height:26px; font-size:10.5px; font-weight:600; color:var(--ink-soft); flex:none; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}
  .accent-menu .acc-sw{width:30px; height:26px; border-radius:6px; border:1px solid rgba(35,48,56,.18); cursor:pointer; padding:0; position:relative; flex:none;}
  .accent-menu .acc-sw:hover{transform:scale(1.12);} .accent-menu .acc-sw[aria-pressed="true"]{box-shadow:0 0 0 2px #fff,0 0 0 4px var(--ink);}
  .accent-menu .acc-sw:disabled{cursor:not-allowed; opacity:.35; transform:none;}
  .accent-menu .acc-foot{display:flex; justify-content:space-between; align-items:center; margin-top:8px; font-size:11px; color:var(--ink-soft);}
  .accent-menu .acc-foot button{border:0; background:var(--panel-alt); border-radius:8px; padding:5px 10px; font:inherit; font-weight:600; cursor:pointer; color:var(--ink);}
  #accentBtn .acc-dot{width:12px; height:12px; border-radius:50%; background:var(--accent); display:inline-block; margin-right:2px; box-shadow:0 0 0 2px rgba(255,255,255,.8);}
`;
