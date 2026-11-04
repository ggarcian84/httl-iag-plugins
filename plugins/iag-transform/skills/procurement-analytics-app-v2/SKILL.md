---
name: procurement-analytics-app-v2
description: Build, restyle or extend any single-file HTML analytics tool for IAG (procurement dashboards, scenario labs, TCO/NPV models, supplier or RFP comparators, simulators, forms, Excel models ported to an app) in the modern IAG Transform format. Fixes template imagery, tokens, type scale, fixed semantic colours, a fixed header with a standard button bar, a header whose title and buttons settle into the navigation as the page scrolls, a sticky navigation dock, a choosable accent colour (any colour of the IAG palette, slide 12 of the template), the OPCO logos, a **Tool presentation** deck embedded in the file, sections, controls, tables, charts, states, European number format, Export model (the inputs workbook, plus every output as live Excel formulas for other tools) and Export PPT. Use it instead of procurement-analytics-app (v1) whenever the user asks to build, restyle, fix or extend an IAG / IAG Transform tool, or mentions Export model, Export PPT or the house format for an HTML tool, even without saying "skill".
---

# IAG Transform analytics tools — house standard v2

One standard for every single-file HTML tool for IAG, whatever it does: a KPI dashboard, a supplier or RFP comparator, a scenario simulator, a long form, a model ported from Excel. It fixes **identity** (template imagery, logo, icons, palette), **tokens and type**, **semantic colour**, **page structure** (header, button bar, navigation, sections), **components** (controls, reset, KPI cards, tables, charts, states, overlays), **numbers** and the two **exports**. Business logic, tabs and features belong to each project. **This skill is generic**: its rules talk about inputs, entities, items, periods, scenarios and switches, never about the features of one tool. Words used below: *entity* = a thing the user names and edits (a supplier, an OPCO, a product); *item* = the rows a result is computed from (an asset, a part, a line of a bid); *period* = the time unit of the model; *scenario* = whatever the tool compares side by side (scenarios, offers, options, suppliers; a tool that compares nothing has a single one); *category* = the parts a result is split into (cost types, KPIs); *switch* = any on/off or choice that changes the results. The rules are written for any tool; the worked examples are in `examples/`.

The look must be modern, attractive and impactful, **not like a slide**. Changes with respect to the previous version (v1, `procurement-analytics-app`) are listed at the end ("Diferencias").

**Reference kit** (folder `kit/`): `kit/kit.css` (tokens and components, Inter already embedded), `kit/kit.js` (behaviour, plane and guide already built in; `Kit.setAccent(any palette colour)`, `Kit.opcoTag(name)`) and two worked examples in `examples/` (a single-view KPI dashboard and a three-tab RFP comparator with a photo) accompany this skill. Template assets are in `assets/template/` (`template_assets.dat` with the 26 header images `IAG_NN_*` and the extra logos, the gallery `galeria_imagenes_cabecera.png`, icons `iconos/`, `dot_pattern_orange.png`), logos in `assets/img/`, code helpers in `assets/code/` (`accent-selector.js`: the accent picker for tools without the kit) and the alignment check in `scripts/align_check.py`. A new tool starts from the kit as it is (class names and data attributes of section 14). A tool that already exists keeps its own classes and a theme layer maps them onto these components (section 14). Everything the kit needs is also written out below, so the rules still hold without the files.

## Files of this skill

```
procurement-analytics-app-v2/
├─ SKILL.md                      this file
├─ kit/        kit.css  kit.js  plane.svg     tokens, components, behaviour, guide, plane (Inter and plane already embedded)
├─ examples/   dashboard-single-view.html (orange, no deck)  rfp-comparator-tabs.html (slate, with its deck embedded)  many-tabs-stress.html (12 tabs, 9 sections: the test mock for horizontal scrolling bars)  presentation/deck.json + tool_icons.json (the spec behind that deck)
├─ assets/
│  ├─ template/  opco_logos/ (colour + white SVG of each OPCO, slides 15-16)  galeria_imagenes_cabecera.png  template_assets.dat (imagenes/IAG_01…26_*, logos/)  iconos/iag-*.svg  dot_pattern_orange.png
│  ├─ img/       iag-transform-logo-{dark,white}.{svg,png}  iag-transform-icon-orange.png  dot-pattern.png
│  └─ code/      xlsx-inject.js  ppt-kit.js  number-format.js  accent-selector.js (accent picker over the whole palette: engine + popover, for tools without kit.js)  formula-model-kit.js (outputs as Excel formulas, section 13)  preview-download-guard.js (notice when a preview blocks downloads, v3p)  xlsx-slim.js (Load Model drops the model sheets of an exported workbook, v3n)
├─ scripts/    palette.py (the slide 12 palette: list, tints, sheet)  check_palette.py (fails on any colour outside it)  icon_check.py (fails on any inline icon that would paint black or with a literal colour, section 4)  align_check.py  recolor_png.py  template_assets.py (list/extract template_assets.dat)   (recolour the orange dot pattern / icon to another accent)
│  ├─ formula_model/  recalc_lo.py  xlsx_formula_check.py   (recalculate with LibreOffice; check the workbook opens in desktop Excel without repair)
│  └─ presentation/  studio.py  tool_icons.py  embed_pptx.py  test_pitch.py   (Tool presentation, section 13b: run the engine with the tool's accent and icons, embed, check)
├─ presentation/  engine/ (scripts, iag_template.dat, icons.dat with 150 Lucide + 20 iag-* icons, logos: the generator, self-contained)  requirements.txt
└─ references/  presentation/  README.md (how the deck is made)  narrative.md  spec_schema.md
```
The 26 numbered header images of section 4 (`IAG_NN_*`) and the extra logos live in `assets/template/template_assets.dat` (a skill with hundreds of loose files, or with .zip/.pptx files inside, cannot be uploaded: the packs are plain `IAGP1` `.dat` files read by `presentation/engine/scripts/iagpack.py`): `python scripts/template_assets.py list` shows them, `get N out_dir` extracts one (`get-all out_dir` all). Show `galeria_imagenes_cabecera.png` to the user; compress the chosen image before embedding it.

## 0. Before you start (always)

1. **Ask which header image to use** (section 4) or whether to use none. Never pick one yourself. Show the numbered gallery.
1b. **Ask which accent colour to use** (section 2b): orange (default, the IAG Transform look), slate, steel or peach. Show the four swatches with their gradients. If the user does not choose, orange; never choose another one yourself. One accent per tool.
2. **Classify the tool** and decide, then say it to the user in one line:
   - Views: **several tabs** (tab row plus a sub-menu of sections per tab) or **one view** (the section chips are the dock row, no sub-menu).
   - Audience and language of the **presentation** (section 13b): default external clients, language of the interface; ask only if the user hinted otherwise.
   - Buttons: **Accent is included by default** (the user can ask for it to be left out, v3r: never ask, never remove it on your own; if the user says they do not want it, build the tool without it); Tool presentation and Guide always; Export model only if the tool has an Excel of inputs (it also writes every output as formulas, section 13); Export PPT only if results can be exported. With both decks, Tool presentation and Export PPT are **one PowerPoint button with a menu** (section 5, button bar).
   - Base data: does the user edit data that has a base (Excel, defaults)? If yes, sections get the Reset to base button (section 7). If not, there is none.
3. **Create or refactor?** A new tool starts from the kit (section 14). An existing tool is **refactored without changing what it does** (section 0b).
4. **Ask before removing any existing element** (image, button, section, a colour that carries meaning, a text). Restyling is additive.
5. Always deliver a **new file** (`<tool>_v13.html`, or `_proposal` when in doubt). Never overwrite the previous version.
6. Answer in the language of the user's latest message; apps and decks stay in English unless asked otherwise.

## 0b. Refactoring an existing tool: preserve what it does

The task is visual unless the user says otherwise. Behaviour is not yours to change.

1. **Inspect before touching** (read, do not edit): the HTML structure, every `<style>` and `<script>`, external dependencies (CDN libraries, fonts, APIs, embedded workbooks), `localStorage`/`sessionStorage`/IndexedDB keys, `fetch`/XHR calls, import and export paths, and the ids, `data-*` attributes and classes that JavaScript reads or writes.
2. **Write the inventory** (a short list, shown to the user): the features that must survive (calculations and their outputs, filters, forms and validations, imports, exports, persistence, charts and their interactions, keyboard shortcuts). It is the checklist of the final test.
3. **Capture the baseline** with Playwright before any change: screenshots of every view at 390, 768 and 1440 px, the text of the main results for a fixed set of inputs, the stored state after an edit and a reload, and the downloaded files. Keep it for the comparison.
4. **Plan, then implement**: say in a few lines which layers change (theme layer, header and dock markup, responsive rules) and which do not. Ask before anything beyond the visual layer: changing a formula, a data structure, a storage key, an API call or a user flow.
5. **Do not change logic**: no edits to calculations, data, storage, APIs or flows that were not asked for. Keep every id, `data-*` attribute, class and event listener the scripts rely on; if markup must move, move the node instead of re-creating it with `innerHTML` (listeners and state are lost). A bug found on the way is **reported, not silently fixed**, unless the user approves it.
6. **No removal, no simulation**: never delete a feature to simplify the layout and never replace a real one with a mock (a fake export, hard-coded numbers, a button that only shows a toast). A feature that cannot be adapted (a wide table on a phone) is adapted with scroll, stacking or a drawer, not dropped.
7. **Verify every touched element still works** (section 14 test) and say what was **not** tested. A claim of "works" needs a test behind it.

## 1. Tokens

Every value below is a CSS variable on `:root`; components use the variables, never raw values, so a tool can be re-skinned in one place and nothing is left undefined.

```css
:root{
  /* palette (IAG Transform template) */
  --ink:#233038; --ink-dark:#233038; --ink-soft:#415057; --muted:#819095; --line:#E6E9EA; --line-strong:#C1D1D3;
  --accent:#F15D22; --accent-ink:#C2400C; --accent-wash:#FEEDE4; --peach:#F9A477; --peach-light:#FDD9C4;   /* accent tokens: block per accent, section 2b */
  --teal:#E0F2F3; --stripe:#F3F6F6; --page:#F3F6F6; --nav-bg:#F3F6F6; --panel:#FFFFFF; --panel-alt:#F3F6F6;
  --accent-grad:linear-gradient(135deg,#F99357 0%,#F15D22 55%,#D95507 100%);
  --slate-grad:linear-gradient(120deg,#233038,#415057);
  /* categorical series, always in this order */
  --c1:#415057; --c2:#F15D22; --c3:#C1D1D3; --c4:#F9A477; --c5:#819095; --c6:#233038; --c7:#FDD9C4;
  /* semantic colours: fixed meaning, never recoloured */
  --pos:#2F9E5B; --pos-bg:#E3F5EA; --pos-ink:#1C7A45;
  --neg:#D64545; --neg-bg:#FDECEC; --neg-ink:#B42F2F;
  --mid:#E6A700; --mid-bg:#FFF2B8; --mid-ink:#7A5B00;
  /* type: one family, one scale */
  --font:"Inter",Arial,Helvetica,sans-serif;
  --fs-display:30px; --fs-h1:34px; --fs-h2:18px; --fs-h3:14px; --fs-h4:11px; --fs-body:13.5px; --fs-small:12px;
  /* shape, elevation, motion */
  --r-card:22px; --r-ctl:10px; --r-pill:999px;
  --shadow-card:0 1px 2px rgba(35,48,56,.04),0 12px 32px -18px rgba(35,48,56,.22);
  --shadow-pop:0 20px 44px -14px rgba(35,48,56,.5);
  --ring:0 0 0 3px rgba(var(--accent-rgb),.22); --t:.16s ease;
  /* controls */
  --ctl-h:34px; --ctl-h-sm:30px; --ctl-bg:#F3F6F6; --ctl-bd-h:#D6DDE0; --ctl-off:#F3F6F6;
  /* layout (heights measured in JS) */
  --gutter:28px; --hdr-h:254px; --dock-h:64px; --subnav-h:0px; --gap:22px;
}
```
**Another reference identity:** when the user supplies a different brand or an existing look, replace the token values (palette, `--font`, radii, shadows) and keep the structure, the components, the semantic colours (section 2) and every rule that is not about brand. Ask for the reference (file, colours, font) instead of inventing styles; mixed values that bypass the tokens are not allowed.
Selection is always `--accent-grad` with `--on-accent` text (white, or dark ink on the two light accents). **Gradients stay inside the palette**: the accent's own (`--accent-grad`) and slate (`--slate-grad`); none that leave it.

## 2. Palette and semantic colour

### The only colours allowed: slide 12 of the IAG Transform template ("Brand colour palette")
Every colour of a tool, its charts, its Excel, its deck and its PPT export comes from this palette, plus **red, green and yellow, and only to indicate** (below). No other hue is allowed: no blue, purple, pink, teal-green or brown, and no hex "close to" the palette. If a colour is needed that is not in the lists, take the nearest palette colour or one of its tints. The list is in `scripts/palette.py` (names, hex, tints) and `scripts/check_palette.py <file>` fails on any colour outside it (section 14, test).

| Group | Colours |
|---|---|
| **Theme colours** (10) | `#FFFFFF` white · `#233038` Asphalt (text 2, ink) · `#E0F2F3` Light blue (background 2) · `#1D1D1B` Asphalt Plus 1 · `#F15D22` Transform Orange (accent 1) · `#F9A477` Peach (accent 2) · `#FDD9C4` Light peach (accent 3) · `#415057` Slate (accent 4) · `#819095` Steel (accent 5) · `#C1D1D3` Grey-blue (accent 6) |
| **Tints** (5 per theme colour, as PowerPoint computes them: 20/40/60 % lighter and 25/50 % darker for mid colours; 10/25/50/75/90 % for the very dark and very light ones; white 5/15/25/35/50 % darker) | e.g. orange `#FCDFD3 #F9BEA7 #F79E7A #C2400C #812B08` · peach `#FEEDE4 #FDDBC9 #FBC8AD #F5691F #B04208` · Asphalt `#E5EBEF #BFCED7 #7E9CAE #4B6778 #334652` · Slate `#D6DDE0 #ADBBC2 #8499A3 #313C41 #20282C` · Steel `#E6E9EA #CDD3D5 #B3BCBF #5F6D71 #40484B` · Grey-blue `#F3F6F6 #E6EDED #DAE3E5 #86A5A9 #547276` · Light blue `#BEE4E6 #8CCFD2 #41A3A8 #215154 #0D2122` (all 60 in `palette.py`) |
| **Custom colours** (10) | `#1D1D1B` AsphaltPlus1 · `#233038` Asphalt · `#425057` AsphaltMinus1 · `#819095` AsphaltMinus2 · `#C1D1D4` AsphaltMinus3 · `#E0F1F3` LightBlue · `#EB5C1E` Orange · `#EE7432` OrangeMinus1 · `#F5A478` OrangeMinus2 · `#FCD8C4` OrangeMinus3 |
| **Indicating only** | red, green, yellow of the semantic table below, and the green → red scale of a heat dot. Never as decoration, as a series or as an accent. |

Roles, all from the palette:

| Role | Hex |
|---|---|
| Ink / dark slate (titles, dark cards, table headers) | `#233038` (darker `#1D1D1B`, lighter `#415057`) |
| Orange accent (active tab bar, icon badges, key figure, focus ring) | `#F15D22`, ink `#C2400C`, wash `#FEEDE4` |
| Peach / light peach | `#F9A477` / `#FDD9C4` |
| Greys | `#415057` `#819095` `#C1D1D3` |
| Light teal (fills, group rows) / stripe | `#E0F2F3` / `#F3F6F6` |
| Page / navigation bars | `#F3F6F6` (opaque) |
| Shadows | `rgba(35,48,56,α)` (Asphalt) |

- **Categorical series** (cost categories, packages, any chart or legend) always in this order (orange accent; other accents swap slot 2, section 2b): `--c1…--c7` = `#415057 #F15D22 #C1D1D3 #F9A477 #819095 #233038 #FDD9C4`. Each category keeps its colour everywhere (chart, legend, table swatch, slide). Negative or offsetting items (sales, credits) take the lightest tone. **More than 7 series:** use the next palette tints (`#4B6778 #41A3A8 #C2400C #8CCFD2 #F79E7A`) and group the tail as "Other" in `#C1D1D3`. Never a colour from outside the palette to get more series.
- **Entity colours** (scenarios, suppliers as selectable things) are small dots in selector pills only; never squares in tables or next to category legends (an orange entity and an orange category get confused). Dots: `#233038 #F15D22 #819095 #F9A477 #415057 #C1D1D3 #C2400C #B3BCBF #FDD9C4 #5F6D71`.
- **Colours that come from the data** (a colour column in the Excel, RAG settings, user-chosen group colours) are data and are shown as given; the **defaults** the tool proposes for them, and any colour the tool invents (charts, groups, badges), are palette colours.
- **OPCO logos** (British Airways, Iberia, Iberia Express, Vueling, Aer Lingus, LEVEL, IAG Cargo, IAG Loyalty, IAG): wherever an OPCO (airline of the group) appears as an item (selector, chip, table row, legend, slide), show **its logo from the template** (slides 15-16, vector SVG, transparent) with the name as `alt`/`title`; an OPCO without a logo in the template is shown by its name. The logos keep their own brand colours (they are logos, not tool colours). Use the colour version on light backgrounds and the white version on dark ones (never recolour). The kit has `Kit.opcoTag(name)` (colour version, inline) and both versions as files in `assets/template/opco_logos/` (`<key>.svg`, `<key>_white.svg`; keys `ba ib ibx vy ei lv cargo loyalty iag`). **The logo is matched by the OPCO name**, ignoring case, spaces and signs, with the usual names, IATA and ICAO codes: BA / BAW / British Airways, IB / IBE / Iberia, IBX / IBS / I2 / Iberia Express, VY / VLG / Vueling, EI / EIN / Aer Lingus, LV / Level, IAG Cargo / Cargo, IAG Loyalty / Loyalty, IAG; so an OPCO added later (e.g. "BA") gets its logo with no code change. The same alias table in `kit.js`, `ppt-kit.js` and the tool. The tool's own CSS: `.opco-tag{display:inline-flex}` `.opco-logo{height:16px;width:auto}`, and a white pill behind the logo on an accent-coloured chip.

## 2b. Accent colour (any colour of the IAG palette, chosen per tool)

The accent is the one colour that says "selected / interactive / key figure". It is chosen **per tool** and can be **any colour of the palette of section 2**: a theme colour, one of its tints or a custom colour (not just the four classic ones). Orange (`#F15D22`) is the default and the identity of the family. **Only the accent changes**: ink, page, greys, semantic colours, the logo (orange mark of the brand), type and layout stay.

**Choosing:** show the user the palette (`python scripts/palette.py sheet out.png` draws every colour with its name and hex, as slide 12) and ask for one colour by name or hex; if the user does not choose, orange. Never pick one yourself. The four classic names stay as shortcuts: `orange` `#F15D22`, `slate` `#415057`, `steel` `#819095`, `peach` `#F9A477`; any other colour is given as hex (`#41A3A8`) or by its palette name (`light-blue`, `asphalt`, `grey-blue`, `orange-minus1`…).

**Setting it:** `<html data-accent="orange|slate|steel|peach|#RRGGBB">` (no attribute = orange) and `Kit.setAccent(value)` at runtime (`Kit.accentTokens(value)` returns the tokens without applying them, for charts and the PPT). `kit.css` has the four classic blocks; for any other colour `Kit.setAccent` derives **every token from the colour** with the rule below, so a new accent needs no new CSS; a `data-accent="#RRGGBB"` in the HTML is applied on load. Components only read the tokens, so none names a colour.

The four classic blocks of `kit.css` are hand-tuned (below). **Any other colour** is derived by `Kit.setAccent` from the colour's *ramp*: its theme colour plus the 5 tints, light to dark, so every derived colour is itself a palette colour.

| Token | Rule for any colour c (ramp = family of c, light → dark) | orange | slate | steel | peach | e.g. `#41A3A8` |
|---|---|---|---|---|---|---|
| `--accent` / `--accent-rgb` | c | `#F15D22` | `#415057` | `#819095` | `#F9A477` | `#41A3A8` |
| `--accent-ink` (text on white, ≥ 4.5:1) | c, else the next darker ramp colours until 4.5:1 | `#C2400C` | `#233038` | `#415057` | `#C2400C` | `#215154` |
| `--accent-icon` (icons, badges, ≥ 3:1) | c, else the next darker until 3:1 | `#F15D22` | `#415057` | `#5F6D71` | `#EE7432` | `#215154` |
| `--accent-wash` | 3 steps lighter on the ramp | `#FEEDE4` | `#E5EBEF` | `#F3F6F6` | `#FEEDE4` | `#E0F2F3` |
| `--accent-soft` | 2 steps lighter | `#F9A477` | `#C1D1D3` | `#C1D1D3` | `#FDD9C4` | `#BEE4E6` |
| `--accent-grad` | 135°: 1 step lighter → c → 1 step darker (the lightest colour: wash → c → darker) | `#F99357 → #F15D22 → #D95507` | `#5F6D71 → #415057 → #313C41` | `#B3BCBF → #8499A3 → #8499A3` | `#F9BEA7 → #F9A477 → #F99357` | `#8CCFD2 → #41A3A8 → #215154` |
| `--on-accent` (text/icon on the accent) | white if white gives ≥ 4.5:1 on c (the brand orange keeps white at 3.3:1); else `#233038` (≥ 3.3:1 or the colour is refused) | white | white | `#233038` | `#233038` | `#233038` |
| `--tick` | the colour of `--on-accent` | white | white | `#233038` | `#233038` | `#233038` |

Rules:
- **Contrast decides the text colour.** Selection (active chip, segmented option, primary button, checked box) uses `--accent-grad` with `--on-accent`. Accent coloured *text* on white always uses `--accent-ink`, never `--accent`. Icons next to text use `--accent-icon`. `Kit.setAccent` computes the contrast (WCAG ratio) and returns the numbers (`contrast.onAccent`, `.ink`, `.icon`); a colour that is not in the palette, or whose text colour on it or ink on white cannot reach the minimum (white, the lightest tints), is refused with a message and nothing changes.
- **Series swap.** `--c1…--c7` keep their order and each category its colour, but the accent must not be confused with a category: the accent takes slot 2 and orange goes to the slot the accent was in (slate: `c1 = #F15D22`, `c2 = #415057`; steel: `c2 = #819095`, `c5 = #F15D22`; peach: `c2 = #F9A477`, `c4 = #F15D22`). An accent that is not one of the seven series colours takes slot 2 and orange goes to slot 7. Chart, legend, table swatch and slide use the same swapped values.
- **Fixed whatever the accent:** green/red/yellow (indicating only), the logo, the OPCO logos, the confidentiality label, text colours, the plane (white).
- Everything accent-coloured reads the tokens: active tab and chip (scroll-spy), icon badges, key figures, focus ring (`--ring`), selected rows, switches and sliders, the info/reset buttons on hover, the dot pattern of a header without image (a mask painted with `--accent-grad`, never a fixed-colour image), charts, header buttons' icons and hover, the Guide markers and tour card, toasts, and the Export PPT (`pxSetAccent(value)` accepts the same values and derives `accInk` / `accDark` and the series).
- A tool never mixes accents. **Accent selector in the tool (default, v3q/v3r)**: every tool has it by default, as the first button of the bar (it is not removed when the user has chosen a colour: the chosen accent is only the one it opens with). **It is left out only when the user explicitly asks** ("without the accent button", "remove the Accent button"): then the tool keeps its chosen accent through `data-accent`, nothing else changes, the Guide has no entry for it and the bar closes the gap. Never leave it out on your own initiative. It is a header button **Accent** (palette icon, label) that opens a popover with the whole palette of slide 12 as swatches (a row per theme colour with its 5 tints, plus the custom colours; the swatches of a row sit in a wrapping list `.acc-list`, so the 10 custom colours go on two lines **inside** the popover, never past its edge; labels 106px so "Transform Orange" fits); a swatch the contrast rule refuses is disabled with the reason in its tooltip; the choice is kept in `localStorage` and applied before first paint; a "Back to orange" button. Never four swatches. `Kit.setAccent` (kit tools) or `assets/code/accent-selector.js` (existing tools: `applyAccent(value)` sets the CSS variables and a global `ACC` with `main ink dim rgb on hex inkHex dimHex darkHex`).
- **Everything follows the accent, in the tool and in what it exports.** CSS reads the variables (never a literal orange hex or `rgba(241,93,34,…)`); a rule that paints a background with the accent also sets `color: var(--on-accent)` (white or dark by contrast); JS-drawn SVG/charts read `ACC` at draw time and the tool re-renders on `accentchange`; the Excel (title and header fills, summary tab) reads `ACC.inkHex` / `ACC.hex` / `ACC.dimHex` when exporting (a header fill carrying white text takes the ink, never a light accent); the PPT (section 13) uses `ACC.inkHex` for accent text on white, `ACC.darkHex` on the dark cover and repaints the cover dot pattern. What does **not** change with the accent: category and scenario series colours (the same in the tool, the Excel and the PPT), semantic colours, logos.
- Test each accent used (section 14, 7b): the four classic ones, plus two others (a dark tint and a light tint) when the kit changes.

### Semantic colour (fixed, never recoloured; red, green and yellow are for indicating only)
The same meaning has the same colour in the tool, its charts and the PPT.

| Meaning | Text | Chip background / ink |
|---|---|---|
| **Green** (`pos`) = improvement, saving, discount, compliant, covered, positive data | `#2F9E5B` | `#E3F5EA` / `#1C7A45` |
| **Red** (`neg`) = extra or higher cost, worsening, non-compliant, missing cover, error, negative data | `#D64545` | `#FDECEC` / `#B42F2F` |
| **Amber** (`mid`) = intermediate, partial, warning, "review" | `#E6A700` | `#FFF2B8` / `#7A5B00` |
| Neutral (`flat`, `neutral`) = no change, stable, unknown | `#819095` | `#F3F6F6` / `#415057` |

- One naming everywhere (CSS classes, JS, PPT): **`pos` / `neg` / `mid` / `flat`**. `pos` means better than the reference, whatever the sign (a lower cost is `pos`).
- Deltas always carry a sign (`+1,22`, `−0,30`), optionally a signed %.
- Colour is never the only signal: badges carry a dot and text, deltas a sign, errors a message and an icon.
- A label that names a colour ("Green", "Red", "Yellow" ranks) is shown in that colour.
- **Colours that come from the data are data** (a colour column in the Excel, RAG settings, user-chosen group colours): show them as given, never override them in code. If the user wants them in the palette, change the workbook.
- Orange is the brand accent (selection, emphasis; replaced by the chosen accent, section 2b), **not** a meaning: never use it for "worse".
- Any palette remapping script must exclude the semantic colours.

## 3. Type: one family, one scale

**Inter** for the whole tool, embedded as base64 WOFF2 (latin subset, variable weight 400–800, ~48 KB, from the `/* latin */` block of `https://fonts.googleapis.com/css2?family=Inter:wght@400..800`), Arial as fallback. No other family, **monospace included**: part numbers, codes and ids use Inter with `font-variant-numeric:tabular-nums` (`.code`). Slides keep **Arial** (PptxGenJS cannot embed fonts).

| Token | Use | Size / weight / line-height / tracking |
|---|---|---|
| `--fs-display` | Big figure of a KPI card | 30px / 800 / 1.1 / −0.02em |
| `h1` | Tool name in the header | 34px / 800 / 1.1 / −0.025em |
| `h2` | Section (card) title | 18px / 800 / 1.25 / −0.01em, no uppercase |
| `h3` | Block title inside a section | 14px / 700 / 1.35 |
| `h4` | Labels, table headers, header subtitle, form labels, confidentiality label | 11px / 800 / 1.3 / 0.08em, UPPERCASE |
| body | Text, table cells, inputs | 13.5px / 400 / 1.5 |
| small | Notes, captions, section subtitles | 12px / 500 / 1.45 |

Use the tokens everywhere, invent no other sizes. Numbers in tables and KPIs: `tabular-nums`. Charts use the same scale (SVG text 12px, titles 14px), drawn at 1:1 (section 8.4).

## 4. Images and icons (IAG Transform template only)

### Header image
Only images of the IAG Transform template (`IAG Transform.pptx`, `ppt/media/`). Ask the user which (or none). Numbered gallery:

| # | media file | # | media file | # | media file |
|---|---|---|---|---|---|
| 1 | image11.jpeg (aircraft, sunset) | 10 | image10.png (orange shapes) | 19 | image128.jpeg (aircraft + chart overlay) |
| 2 | image12.jpeg (aircraft over mountains) | 11 | image110.jpeg (engine fan) | 20 | image133.jpeg (laptop mock-up, not recommended) |
| 3 | image13.jpeg (window, wing) | 12 | image111.jpeg (window) | 21 | image134.jpeg (tablet mock-up, not recommended) |
| 4 | image14.jpeg (window, clouds) | 13 | image115.jpeg (aircraft at gate) | 22 | image140.jpeg (window, wing) |
| 5 | image15.jpeg (aircraft, sunrise) | 14 | image116.jpeg (phone, calendar) | 23 | image141.jpeg (aircraft at stand) |
| 6 | image129.jpeg (window, blue wing) | 15 | image119.jpeg (engine) | 24 | image142.jpeg (engine front) |
| 7 | image130.jpeg (aircraft, golden clouds) | 16 | image120.jpeg (landing gear) | 25 | image144.jpeg (AI hand) |
| 8 | image152.jpeg (handshake) | 17 | image126.jpeg (passenger at window) | 26 | image146.jpeg (aircraft from below) |
| 9 | image8.png (orange circles) | 18 | image127.jpeg (aircraft front) | | |

Never an image with an outdated IAG logo or an airline livery as the main subject (image143 was excluded). The `presentation/engine/assets/iag_template.dat` of this skill only has #1–5, 9 and 10; for the rest ask for `IAG Transform.pptx`. Compress the photo to ~100 KB JPEG (1280 px wide) and embed it as a data URI.

### Recipe with an image
The header shows the photo **as is (v3r)**: **no veil, no gradient and no translucent layer of any kind over the header photo, and no `text-shadow`, glow or outline on any header text** (`fixed` attachment). The **page background is the same photo** under a light veil, so header and page read as one piece (the veil belongs to the page, never to the header). Cards are white and borderless with a soft shadow.
```css
:root{--hdr-img:url("data:image/jpeg;base64,…");
  --hdr-x:center;                                  /* horizontal framing (phone: --hdr-x-m, default 22%) */
  --hdr-y:100%;                                    /* vertical framing: with --hdr-x the only crop controls */
  --hdr-size:max(140vw, calc(140vh * 1.315)) auto; /* 1.315 = width/height of the photo */
  --veil:rgba(243,246,246,.80);}                   /* page background only: .85–.88 very contrasted photo, .75 soft one */
.app-hdr.has-img{background:var(--hdr-img) var(--hdr-x) var(--hdr-y) / var(--hdr-size) no-repeat fixed;}
body.has-img::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
  background:linear-gradient(var(--veil),var(--veil)),var(--hdr-img) var(--hdr-x) var(--hdr-y) / var(--hdr-size) no-repeat;}
```
**Text colour on the photo depends on the zone behind it:** dark grey `#233038` over light zones (sky, white fuselage) and white over dark zones (kit: `--hdr-fg`, ink by default on a photo; add `.fg-light` to the header for white; the slate header is white). Look at the photo behind the title block and choose; check every header text for contrast. **If it does not read well, move the framing (`--hdr-x`, `--hdr-y`, i.e. `background-position`), never add a layer, a gradient or a shadow.** On a phone shift the framing so the busiest part of the photo is not behind the text (e.g. `background-position: 22% <y>`; the kit sets `--hdr-x: var(--hdr-x-m, 22%)` at ≤ 640px, override `--hdr-x-m` per photo). The fixed strip (below) keeps its own dark scrim: it is a separate bar, not the header photo. Safari on iOS ignores `fixed`; accepted.

### Without an image
Only when the user chooses none: header `--slate-grad` with the template's orange dot pattern (`assets/template/dot_pattern_orange.png`, from `image4.png` of the template) at the right, `clamp(200px,26vw,380px)` wide; page background `#F3F6F6`. Same header height and structure.

### Icons
**Every inline icon carries `data-icon="<name>"`** (`iag-<name>` for the 20 template icons, the Lucide name otherwise; e.g. `data-icon="iag-chart-column"`). It costs nothing in the tool and lets the presentation (13b) reuse exactly the icons the tool shows for its tabs, sections and buttons (`scripts/presentation/tool_icons.py` reads them).
Only template icons, inline SVG with `currentColor`: the template has 20 (viewBox 0 0 68 68, filled; media `image70`–`image89`): clock, calendar-check, send, message-square-text, box, flag, map, earth, plane, house, smile, frown, bell, megaphone, glasses, shield-check, chart-column, file, settings, zap. Take every `<path d>`, drop the `<style>` and clip path, write `<svg viewBox="0 0 68 68" fill="currentColor">…</svg>`.
For everything the template lacks (download, info, chevron, help, presentation, spreadsheet, filter, search, tag, database, sliders, trending-up/down, rotate-ccw, x, alert, inbox, loader…), use **Lucide** (`lucide-static`, stroke 2, round caps). No other sets, no emoji as icons.
**Never leave an icon without its paint (v3r).** An inline SVG with no `fill` falls back to the browser default, **black**: on the white-on-accent badge of a section it shows as a black blob instead of a white icon (it happened with *Filters*, a Lucide icon written without `fill="none"`). So every icon is written with its complete contract, the two kinds never mixed:
- **Lucide (stroke)**: `<svg class="ic ic-l" data-icon="filter" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">…</svg>` (always `fill="none"`, never `fill="currentColor"`).
- **Template (filled)**: `<svg class="ic" data-icon="iag-chart-column" viewBox="0 0 68 68" fill="currentColor" aria-hidden="true">…</svg>`.
The colour always comes from `currentColor` (the badge sets `color: var(--on-accent)`), never a literal. `kit.css` also carries a safety net (any `svg.ic` with `viewBox="0 0 24 24"` or a non-`iag-` `data-icon` is stroke/`fill:none`, any with `viewBox="0 0 68 68"` or an `iag-` one is filled), but it does not replace writing the icon correctly: **run `python scripts/icon_check.py <tool.html>` before delivering** (it fails on any icon without `fill`/`stroke` or with a literal colour) and look at the badge of every section. The same concept has the same icon everywhere (tab, chip, section badge). Icons carry `aria-hidden="true"`; an icon-only button has an `aria-label`.

Logo: official *IAG Transform* logo only (dark on light bars, white on dark or on a photo): `assets/img/iag-transform-logo-{dark,white}.{svg,png}`, or `logos/image32.svg` / `image33.svg` from `template_assets.dat` (`scripts/template_assets.py get-all`).

## 5. Page structure (identical in every tool)

```
┌ header (fixed height, photo or slate) ───────────────────────────────────────────────┐
│ INTERNAL USE ONLY │ NOT FOR ONWARD DISTRIBUTION     [Accent][Guide][Excel model ▾][PowerPoint ▾]  │
│ Tool name (h1)                                         (nothing between label and h1) │
│ AREA | FUNCTION   (subtitle, h4 token, ink)                                           │
│ Source: <file> (modified dd/mm/yyyy hh:mm) · sheet <sheet> · N contracts  (source line) │
├ navigation dock (sticky, opaque) ─────────────────────────────────────────────────────┤
│ IAG Transform logo │ (icon) Tab 1 (icon) Tab 2 …   — or, in a one-view tool, the section chips │
│ (icon) Section A (icon) Section B …   ← sub-menu of the selected tab (tabbed tools only) │
└───────────────────────────────────────────────────────────────────────────────────────┘
  section cards: icon badge · h2 · (i) · (↺) · subtitle ………………… collapse
```

### Header
- **Fixed height 254px in every tool, with or without image** (`box-sizing:border-box`; content from 72px; the lower part is where the dock overlaps). Crop images with `--hdr-y` only.
- Left: confidentiality label `INTERNAL USE ONLY │ NOT FOR ONWARD DISTRIBUTION` (h4 token, colour by photo zone, see "Recipe with an image") at the top; then the optional mark and the tool name (h1). **No eyebrow (v3r): between the confidentiality label and the h1 there is nothing.**
- **Subtitle (v3r, every tool):** directly under the h1, left-aligned with it, the **area and the function separated by `|`**, e.g. `INVENTORY & COMPONENTS | PROCUREMENT`. When the same tool has variants, the **subarea goes in the middle**: `INVENTORY & COMPONENTS | MRO | PROCUREMENT`. Style of the **h4 token**: 11px, weight 800, letter-spacing .08em, UPPERCASE, colour ink `#233038` (white when the zone behind is dark, `.fg-light`). **Never repeat the area** (not "Inventory & Components" and "I&C" at the same time, nor in the subtitle and anywhere else of the header). Kit class `.hdr-sub`.
- **Source line (v3r, every tool):** under the subtitle, **on its own line**: `Source: <file> (modified dd/mm/yyyy hh:mm) · sheet <sheet> · N contracts` (what the tool loaded; the counts are those of the tool, `contracts` here is the thing it lists). Discreet: **10.5px, weight 500, grey `#819095`, the names (file, sheet) in weight 600**; wraps under itself when long, never next to the buttons or above the title. **If JavaScript writes it (e.g. `#srcInfo`), keep that element and its logic and change only its style** (kit class `.src-line`, `.meta` is kept as an alias for existing tools). It replaces the old meta line: scope, version and other context that is not the data origin go in the Guide or in the sections, not in the header.
- **No shadows on header text (v3r):** no `text-shadow`, glow or outline on the h1, the subtitle, the source line, the confidentiality label or the pinned strip title.
- Right: only the button bar, at the top (it moves to the header strip while scrolling, see below). Below 980px the header may grow, buttons go first, and they show only their icon (label in `aria-label` and `title`).

### Button bar (top-right, fixed order)
0. **Load Model** (only when the tool has a **data model to load**: an Excel or file it reads its numbers from, e.g. a *Load data* section that reads an inputs workbook; v2y). It is the **first** button, `data-act="load-model"`, label **Load Model**, Lucide `upload` icon, `aria-haspopup="menu"`. It opens a small menu (`.lm-menu`, role `menu`, markup supplied by the tool, closed with Esc, on outside click or on scroll, arrow keys move between items) with a status line (where the current data comes from) and three items, each of which **proxies a control the tool already has** (`data-lm-click="#id"`), so results and downloads do not change:
   - **Reload the same Excel** → the tool's refresh control (re-reads the remembered file without the picker where the browser allows it, Chrome/Edge File System Access; otherwise it opens the picker).
   - **Choose another Excel…** → the control that forgets the remembered file and opens the picker (`data-lm-else` = the plain refresh control when nothing is remembered yet).
   - **Change where the HTML is saved…** → the control that forgets the file the tool writes its own HTML to (a browser cannot move a file: *changing the location* means forgetting the remembered target so the next save asks where to write it). Disabled with the reason in `title` (`data-lm-why`) until a target exists (`data-lm-needs="#selector"`: shown only when that element is visible, controlled by `style.display`/`hidden`).
   **When the tool has the Load Model button it has no separate *Load data* section (v2z)**: the button replaces it, so no section, chip, sub-menu entry or tour step is generated for loading data. The load/refresh controls stay in the DOM inside the menu's hidden host (`.lm-host`, they carry the tool's ids and logic), and the **status** ("Data loaded from …", errors, warnings, where the HTML is written) lives **inside the menu**, which stays open after an action (`data-lm-keep`) so it is seen; the Guide has an entry for the button (*Getting started*). The button uses the **upload** icon (`data-icon="upload"`) that the *Load data* section used. `kit.js` already contains the behaviour (`.lm-menu`, `data-lm-*`); a tool without a data model has neither the button nor the menu. Never a fake loader: if the tool does not read a file, there is no Load Model button.
   **Load Model reads and keeps only the input sheets (v3n).** The Excel the tool exports carries the formula model (Outputs, Summary, Settings, the model sheets, `Calc_*`: in a real model hundreds of thousands of formulas and over 10 MB). Before parsing the file chosen with Load Model, and before embedding it in the HTML it saves, the tool **drops those sheets** from the zip (`slimInputsWorkbook(buf)`, `assets/code/xlsx-slim.js`: remove their `<sheet>` tags, the defined names that are local to them or point at them, their rels, sheet XML and Content_Types overrides, and `calcChain`; write the zip back; on any error return the original buffer). Otherwise every opening of the saved HTML parses all the sheets of the model (in practice the HTML more than doubled and took ~2.5 times as long to open), so the tool "gets slower" after the first load of an exported Excel. The list of sheets to drop is the one the export writes (keep it next to the export code) plus any name starting with `Calc_`; an input workbook that was never exported is left as it is. **Export model is not affected**: it writes the model and output sheets again, with live formulas, on every export (test: export from an HTML saved after a load; every model sheet has its formulas and the Summary check is 0).
   **An Excel chosen with Load Model is applied as soon as it is read (v3b)**: no summary of what was found, no Apply/Cancel step (a confirmation panel pushes its button off screen on a phone). The menu only shows a short status ("Data loaded from …", where the HTML was saved, a one-line warning for what was left unchanged) and, on an unreadable workbook, a single short error line.
1. **Tool presentation** (always): downloads the commercial deck of the tool, **embedded in this same HTML file** (section 13b), so it works offline from a single file. `data-act="presentation"` on the button; `Kit.presentation()` decodes the embedded .pptx on click. While no deck is embedded the button is disabled with "Presentation not generated yet" in `title`.
2. **Guide** (always): opens the tool's guide (section 8.7). A tool without one gets it created, never a placeholder.
3. **Export model** (only with an Excel of inputs). With Load Model both go inside the **Excel model ▾** menu (v3k/v3l, below), which is then not the first button but the one before PowerPoint.
4. **Export PPT** (only when results can be exported): the most representative charts and tables.

**One Excel model button when the tool has both Load Model and Export model (v3k, v3l).** They are not two buttons: they are **one** header button **Excel model** (Lucide `file-spreadsheet` icon, label, chevron `ic-chev`; `data-act="load-model"`, `aria-haspopup="menu"`). **Bar order with it (v3l): `[Accent][Guide][Excel model ▾][PowerPoint ▾]`** (the Guide button is inserted after the hidden Tool presentation button, so the Excel model button goes after that one in the markup). Its menu (`.lm-menu`) shows **only two options**, each with icon, bold name and one grey line:
   - **Load model** (upload icon; "Reload the Excel, choose another one or change where the HTML is saved"; chevron on the right) is not an action: it **opens, under it, its options** (`data-lm-sub="#loadModelSub"`, `aria-expanded`, `aria-controls`; the group `.lm-sub#loadModelSub`, `role="group"`, indented with a thin left line): the status lines, **Reload the same Excel**, **Choose another Excel…**, **Change where the HTML is saved…** and the note on what applying an Excel writes. A second click closes it; every time the menu opens it starts closed, so the menu shows just the two options.
   - **Export model** (file-spreadsheet icon; "Download the Excel model with every input as it is in the tool now, and the outputs as formulas"; `class="lm-rich" data-lm-click="#exportModelBtn" data-lm-close`): closes the menu after the click although the menu keeps itself open for load actions (`data-lm-keep`), and is disabled while the original button is busy ("Preparing the Excel…").
   The menu grows down when Load model opens and scrolls inside itself if it does not fit (`max-height` from the button to the bottom of the window). Arrow keys move through the visible items only. Only a real click outside closes it (`e.isTrusted`): the download link the tool clicks after a load must not hide the status. The original Export model button stays in the DOM, hidden with `.xm-src`, with its own logic (`kit.js`/`kit.css` carry the behaviour and styles). The Guide has two entries on `#loadModelBtn`: *Excel model › Load model* and *Excel model › Export model*; every text that said "use Export model" / "Load Model → …" says "Excel model › Export model" / "Excel model → …". A tool with only one of the two keeps that single button (Load Model or Export model) as before.

**One PowerPoint button when the tool has both decks (v3f).** Tool presentation and Export PPT are not two buttons side by side: they are **one** header button **PowerPoint** (Lucide `presentation` icon, label, a small chevron `ic-chev`; `data-act="ppt-menu"`, `aria-haspopup="menu"`, `aria-expanded`) in the place of Export PPT, so the bar reads `[Load Model][Accent][Guide][Export model][PowerPoint ▾]`. It opens a menu (`.ppt-menu#pptMenu`, role `menu`; **its own class, never `.lm-menu`**, because the Load Model code takes the first `.lm-menu` of the page and would close it) with two items, each with icon, bold name and one grey line: **Results deck** (what Export PPT exports) and **Tool presentation** (the deck that explains the tool, inside the HTML). Each item **proxies the original button** (`data-pm-click="#id"`): both originals stay in the DOM, hidden with `.ppt-src`, with their ids and logic, so downloads do not change; an item is disabled while its button is (e.g. "Presentation not generated yet"), with that title as the reason. The menu aligns to the right edge of the button, also in the header strip; closes with Esc, outside click, scroll or after choosing; arrow keys move between items. The Guide entries of both decks point to `#pptMenuBtn` ("PowerPoint › Results deck", "PowerPoint › Tool presentation"). `kit.js` and `kit.css` already contain it. A tool with only the Tool presentation keeps it as a plain button.

Absent buttons leave no gap and the rest keep their order (this includes **Accent**, which is present by default and absent only when the user asked to remove it, section 2b). Same component in every tool (`.hdr-btn`: 38px high, pill, white, ink text 13px/700, orange 16px Lucide icon on the left, hover lifts 1px and turns the text `#C2400C`, focus ring orange, disabled greyed by colour with a reason in `title`). Icons: upload (Load Model), presentation (Tool presentation, PowerPoint), circle-help, file-spreadsheet, file-chart-column (Results deck item). With five buttons the strip and the narrow header show icons only (labels in `aria-label`/`title`).

### Header strip (title and buttons never disappear; scroll-linked)
The header scrolls away, but **the tool name and the button bar remain part of it**. They do not pop in: they **stay put while the rest of the header scrolls away around them**, then settle into a fixed strip exactly where the dock begins. Nothing jumps and nothing fades in late.
- **Mechanics.** The strip is a fixed bar (`--strip-h`: 56px, 60px on touch) at the top of the window. A scroll progress `--p = clamp(scrollY / end)` is set on `:root`; `end` is the scroll distance at which the header's bottom edge (plus the dock's top margin) reaches the strip's height, i.e. **the moment the header meets the dock** (measured in JS, in document coordinates, at load and on resize). The title and the button bar are positioned (`transform`) **linearly between their place in the header at scroll 0 and their place in the strip**, by `--p`: the header, image, subtitle, source line and the rest scroll away at the normal speed while the title and buttons move at a fraction of it, so they seem to hold still and glide into the strip, arriving exactly when the header ends and the dock begins. Title size eases from `--fs-h1` to `--strip-title-fs` (18px; 14px at ≤ 640px) with `scale`, its max width shrinks so it never touches the buttons, and the buttons slide to the right edge.
- **The strip background is the header continuing:** `::before` fades in with `opacity: var(--p)`: with an image it uses **the same photo** (same `--hdr-img`, position, `fixed` attachment) under a 50% dark scrim; without an image, the slate gradient; soft shadow. At `--p = 1` it covers exactly the strip height, and the dock sits right below it (`top: var(--strip-h)`).
- **Subtitle, source line and confidentiality label** fade out in the first third of the progress (`opacity: max(0, 1 − 3·p)`) so they do not overlap the moving title. The logo is in the dock and is not repeated.
- **The same `.hdr-actions` node moves** from the header into the strip and back (never cloned: handlers stay attached; Guide opens from the strip). A same-size invisible placeholder (`.is-slot`) stays in the header so nothing reflows. The title is a lightweight clone for the strip (the original `h1` is `visibility:hidden` while pinned) so the document outline does not change. Buttons are the same component; **icon only below 1100px** when pinned (label in `title` and `aria-label`), 44px on touch screens. The header keeps its fixed 254px and its image, untouched.
- **Cost:** one `scroll` listener (passive) that writes `--p` and two transforms inside `requestAnimationFrame`; no layout reads while scrolling (geometry is measured on load, resize and tab/section height changes). The `fixed` background is the only paint-heavy part; keep the image under 400 KB.
- **`prefers-reduced-motion: reduce`:** no interpolation: the strip simply appears when the header has scrolled past (`--p` snaps to 0 or 1), no transforms.
- Phone (390px): strip 60px + dock 56px + sub-menu ≈ 160px of sticky area (about 19% of the screen). If a tool has many sections, the sub-menu chips scroll sideways in one row; do not add rows.
- Checks: frames at scroll 0, 1, 40, 80, 120, 160, 200 and 400 at 390, 768 and 1440: title and buttons never overlap anything, never jump between frames (positions change monotonically), `scrollWidth ≤ innerWidth`, the Guide button works while pinned and after returning to 0.

### Navigation dock (always visible)
Logo, tabs and sub-menu stay on screen while scrolling, opaque, with nothing scrolling over them. Above the dock, the **header strip** (above) keeps the tool name and the button bar on screen; the dock itself stays `logo · tabs` and does not take the title or the buttons.
- **Tabbed tool:** `.nav-dock` (sticky, top 0) holds logo · separator · tabs (**text only, no icon and no pill**: active = bold dark-slate text with a thin 3px accent bar under it, hover = a short stroke of that bar; sections keep their icon cards). Below it, one `.subnav-bar` per tab (sticky at `top:var(--dock-h)`) lists that tab's sections as chips (icon + short name). Every tab has a sub-menu, even with a single section.
- **One-view tool:** no tabs; the section chips sit in the dock row after the logo. No sub-menu bar.
- **Solid stack, floating pill that never changes shape.** Strip, dock and sub-menu are solid: no `rgba` backgrounds, no `backdrop-filter`/blur, no opacity on the bars. The dock and the sub-menu are one **floating pill** inset by the gutter (rounded top on the dock, rounded bottom on the lowest bar, `--pill-r:20px`) and **it keeps exactly that shape in every state, also once stuck** (`html.is-stuck`): it never widens to the full window, its corners never go square and there is no band behind it. **Header band behind the pill (v2x):** once stuck, a fixed band (`html.is-stuck::before`, `z-index:50`, below the sub-menu 55 and the dock 60) keeps the header photo (the same photo and 50% scrim as the strip, or the slate colour without a photo) from the top of the window down to the **middle of the pill** (`height: strip + (dock + sub-menu)/2`), **across the whole window, left and right alike** (`left:0; right:0; width:auto`: a `width` left over from an older `html::before` rule, e.g. the pill width of a corner filler, beats `right:0` and the band stops short on the right, so the photo reaches the middle of the menu on the left only; v3m), so the dark band with the tool name sits behind the upper half of the pill and the page background behind the lower half, as in the reference screenshot; the sections slide behind the pill below that. There are **no corner fillers and no clipping (v2w)**: the pill is just a rounded, shadowed card floating over the page, and the sections slide behind it exactly as they are (not cut, not re-rounded) until the pill covers them. Do not paint the corners with a colour (a filler never matches a scrolling photo or a classic scrollbar and shows as a grey or dark spike), do not clip or round the sections under the bar and do not leave `html::before/::after` fillers. Only a soft shadow under the lowest bar is allowed (`0 14px 18px -16px rgba(35,48,56,.38)`, on the sub-menu, or on the dock when there is none). The strip's own background becomes opaque quickly (`opacity: min(1, 4·--p)`, the same photo under the 50% scrim or the slate gradient) and is fully opaque when pinned. Sticky heights are measured with `Math.ceil` (`--dock-h`, `--subnav-h`) so there is never a sub-pixel gap between bars, and the strip's `--p` reaches 1 one pixel before the dock sticks. The cards, the dock and the sub-menu share one inset (`--gutter`), also on phones.
- **Many tabs or many sections: one row, scrolled sideways.** `.tabs` and `.subnav` never wrap or stack a second row, at any width: `flex-wrap:nowrap; overflow-x:auto`, no visible scrollbar (`scrollbar-width:none`), items `flex:none`. The edge that has more content fades out (`data-more="l|r|lr"` set by the kit on scroll/resize, drawn with a `mask-image` on the scroller; if the scroller owns the bar colour, with sticky fade strips of that colour instead), and the active tab or chip is scrolled into view (smooth, 36–40px margin) when it changes by click, keyboard or scroll-spy. The bar keeps its height (no layout jump) and the page never scrolls sideways because of it. **It must be usable without touch (v2y):** a mouse wheel over the bar scrolls it sideways (the vertical wheel is converted while the bar has room in that direction; at the ends the page scrolls again), a mouse can **drag** the bar (a drag of more than 5px scrolls and does not click the item under the pointer; cursor `grab`/`grabbing`), touch and trackpads scroll natively, and the keyboard reaches every item with Tab (the focused item is scrolled into view). Test it in a narrow desktop window (262, 390, 768 px) with the real mouse wheel and drag, not only with touch emulation: the wheel and the drag must change `scrollLeft` of both bars, and nothing may be visible outside the pill.
  - **Fades on a bar that paints its own background and padding (v3a)**: if the bar is a rounded pill with `padding`, never use a mask (it would fade the pill's background too) nor sticky `::before/::after` that start inside the padding (the first `padding-left` pixels of chips would show unfaded, with a square block against the rounded corner). Make the sticky fades cover the padding as well: `::before{left:-<padding-left>; width:<padding-left>+34px; margin-right:-<width>}` with the bar colour solid over the padding part and fading over 34px, and stay inside the bar box (no negative top/bottom margins that poke out of the rounded corners). The Load Model menu is placed under its button with `getBoundingClientRect()` (clamped to the viewport) and closes on scroll; `sync()` must not call `querySelector('')` when the tool has no `data-lm-info`.
- Sticky offsets stack: strip (`--strip-h`: 56px, 60px on touch screens) → dock (`top:var(--strip-h)`) → sub-menu (`top:calc(var(--strip-h) + var(--dock-h))`). `scroll-margin-top` and the scroll-spy line include `--strip-h`.
- Chips scroll to their section (opening it if collapsed). The sub-menu stays outside the scrolling content and is the first thing after the dock, so styles scoped to a tab do not get lost.
- Measure the dock and sub-menu in JS (`--dock-h`, `--subnav-h`) and use them for every other sticky bar and `scroll-margin-top`.

**Scroll-spy (always):** the chip of the section on screen is highlighted (accent gradient, `--on-accent` text, `aria-current="true"`), on scroll, on a chip click (immediately, then held ~900 ms while the page scrolls) and on a tab change. The current section is the last whose top has passed `--dock-h + --subnav-h + 40px`; the last section is chosen at the bottom **only if the page can scroll** (`scrollY>0`), otherwise a short page highlights the last chip at load. Re-evaluate when the page height changes (`ResizeObserver` on `body`); throttle with `requestAnimationFrame`, listen with `{passive:true}`.

### Signature animation (every tool)
A small plane (the template's `plane` icon, white, ~40px, drop shadow) flies across the header, does **one loop** and leaves, trailing a fine dotted line that fades. It repeats while the tool is open. It is the common identity of all tools.
- **When**: the first flight 350 ms after load, then **one flight every ~9 s** (2.8 s flight + a 6 s pause, `PLANE_GAP`; keep the period between 8 and 10 s so it reads as a signature, not as a distraction). Flights never overlap. **It pauses** while the browser tab is hidden (`document.hidden`) and while the header is scrolled out of view (re-checked every 1.5 s), and resumes on its own; it does not react to tab changes or clicks.
- **Where**: inside the header, **behind the title, subtitle, source line and buttons** (z-index 0, `pointer-events:none`, clipped by the header) so it never hides content, never changes the fixed 254px height or the image, and stays in the visible band above the dock (y < 208). The loop sits right of the title block (66% of the width; 45% on phones, smaller).
- **How**: an SVG overlay (`.plane-lane`) built by `Kit.plane()`: a path made of a lead-in, one loop (prolate trochoid `x = x0 + kθ + R·sinθ`, `y = y0 − R(1−cosθ)`, `k < R`) and a lead-out; the plane's heading follows the path (`atan2` of consecutive points; the icon points up-right, so +45°), eased in-out, fading in and out; the overlay removes itself at the end. Plain JS and SVG, no libraries.
- **Respect**: no animation at all under `prefers-reduced-motion: reduce` (it is never scheduled) or in print; it has `aria-hidden="true"`; it only uses the timers and `requestAnimationFrame` of the page, which also stop in background tabs.
- It is the only decorative animation of the tool: do not add others of the same kind.

## 6. Sections

Every section is a white card (radius 22px, soft shadow, padding 22–26px, 22px between cards): **icon badge** (42px, accent gradient, white template icon), **h2 title**, **info button** `(i)`, **Reset to base** `(↺)` when it applies (section 7), a one-line **subtitle**, optional tools (filters, selectors) at the right of the title row, and a **collapse button** (round 30px, chevron rotates, top-right) with 44px reserved on the right of the title row so it never covers a control. The info tooltip explains what the section contains and how to use it (reuse the Guide text; never invent behaviour). A section that opens again fires `resize` so charts re-measure. Collapsed state is optional to persist.

KPI cards may open any view that has headline figures (section 8.1). Detail views start with their own title and a short explanation. Do not repeat KPI cards inside every section.

## 7. Controls and Reset to base

### One look and feel per control type
Every control of the same type looks and behaves the same in every tool. Five states: **normal · hover · selected · focus (orange ring) · disabled**. Disabled is always dimmed **by colour** (grey fill, grey text, `cursor:not-allowed`), never by opacity (it would fade tooltips), with the reason in `title` or the tooltip. Restyle the tool's classes to these components; no second style for the same type.

| Type | Use | Reference |
|---|---|---|
| **Field** | select, text, number, date, search, textarea, custom dropdowns | 34px (30px in table cells), radius 10, bg `#F3F6F6`, 1px transparent border, 13px/600 (500 in cells); select with `appearance:none` + grey chevron; hover white + `#D6DDE0`; focus white + orange border + ring; numbers right-aligned |
| **Chip** | filters, multi-choice options | min-height 30, pill, bg `#F3F6F6`, 12.5px/700; hover white + orange border; selected (`:has(input:checked)`, `.active`) accent gradient, white text; optional count |
| **Segmented** | one choice among 2–5 (unit, metric, horizon) | track `#F3F6F6`, pill, padding 3; options 28px; active accent gradient |
| **Checkbox** | yes/no in lists and tables | 16px, radius 5, border 1.5px `#C1D1D3`; checked orange + white tick |
| **Switch** | on/off setting with a label | track 34×20, knob 16px; on = orange; label box radius 12, `#F3F6F6`, hover orange border |
| **Range** | sliders | `accent-color:#F15D22` |
| **Button** | actions inside sections | `.btn` 34px pill: `btn-primary` accent gradient, `btn-ghost` grey, `btn-danger` red (only to destroy data) |
| **Badge / marker** | status, codes, edited values | pill 11px/800, semantic colours; a code is an accent gradient; an **edited value** keeps its marker (orange border + `#FEEDE4`) above any field style; an **invalid value** is red border + `#FDECEC` with a message |

Selectors match inputs **with and without a `type` attribute** (`input:not([type])` is a text input). Scope the rules to panels, drawers and modals with enough specificity to beat the tool's own (see Pitfalls).

### Forms and validation
Labels are h4 above the field in a grid with `align-items:end`; every box is 34px high; a two-line label must not push its box down. Units next to labels. Validate on blur (not on every key): the field turns invalid and a one-line message appears under it, positioned absolutely so the grid does not jump; say how to fix it with an example (`Enter an amount, e.g. 1.132.200,00`). An invalid field never blocks the others; actions that need it are disabled with the reason. Required fields are marked in the label, not with colour alone. Native date inputs show the browser's locale format; dates in outputs use `01 Jan 2028`.

### Reset to base (twin of the info button)
Whenever the user can change data that has a base (the Excel it was loaded from, the defaults of the model, default filters), **every section with editable base data has one reset button that looks like the info button `(i)`** and sits **right after it in the title** (`Title (i) (↺)`): 16px circle, grey `#F3F6F6`, hover orange fill with white icon and scale 1.08, the same dark tooltip card below. Lucide `rotate-ccw` 10px, stroke 2.6. The words "Reset to base" start the tooltip: **"Reset to base · <what is reloaded>"**. Never another icon, size or text, never a reset elsewhere in the section, never two in one section. Tools without base data have none.
- **Confirm before discarding**, saying what is lost and kept ("Reload every supplier's prices from the Excel? Your price edits are discarded.").
- Resets only that section; afterwards the section shows the base values and the button is disabled.
- **Disabled when the section has no changes** (tooltip: "Reset to base · Nothing to reset: this section is as in the base data."), so the tool tracks edits per section (override keys by section, or edited-value markers). In the kit: `Kit.resets[key] = {what, confirm, isDirty(), reset()}`.
- Inside a `<summary>`, stop the click from toggling the section. A global "Reload base data" action, if the tool has one, lives in its data section with its own confirmation and does not replace the per-section buttons. The word **sample** is not used: it is always "base".
- If JS builds the section heads, style the buttons at once but place them only after the head exists.

## 8. Components

### 8.1 KPI cards
`.kpi-row` (auto-fit grid, min 200px): label (h4), big value (`--fs-display`, tabular) with a small unit, and a foot line with a delta (`pos/neg/mid/flat`, signed, with what it is compared against) or a badge. The first card may be `lead` (slate gradient, white text). One decimal convention per card row. No decorative icons; an optional sparkline (84×28) uses `--c2`.

### 8.2 Deltas and badges
`.delta` = coloured sign + number (`+1,22`, `−0,30`, `+5,3 %`); `.badge` = dot + text on a semantic chip background. The same status in two places is the same badge. A table never uses colour alone: the sign or text stays.

### 8.3 Tables
Header `--ink` with white h4 text; zebra `#F3F6F6`; group rows `#E0F2F3`; total row white with a 2px ink top border; hover `#FEEDE4`; numbers right-aligned, tabular, `–` in grey for blank or zero cost cells; first column sticky on horizontal scroll; two-row headers sticky and aligned (row one `top:0`, row two `top:32px`, cells `vertical-align:bottom`); sortable columns show ▴/▾ and `aria-sort`. A table sits in `.tbl-wrap` with a 1px border and radius 14. **Tables over ~15 rows get `--tbl-max:60vh`** so the header sticks inside the table (a header cannot stick to the page under the dock otherwise). Default sort of event/ledger tables is chronological, with a switch to the source order and the original `#`. **A table never leaves its card, at any viewport**: every `<table>` lives in a `.tbl-wrap` (`max-width:100%`, `overflow:auto`) inside the section, and every grid/flex ancestor has `min-width:0` (otherwise the table's min-content width stretches the card). For an existing tool, wrap the tables it already renders by **moving the same node into the wrapper** (`Kit.wrapTables()`, re-run by a `MutationObserver` because tools re-render tables), skip tables the tool already scrolls, and give wrappers of more than 15 rows `--tbl-max:70vh` so the header stays sticky inside. Long unbroken words wrap (`overflow-wrap:break-word`) in text, never in tables. Tables of few columns that are read per row may become stacked cards at ≤640 (every column kept). Editable cells use the field component at 30px.

### 8.4 Charts
Draw charts **at 1:1**: build the SVG from the container's measured width and redraw on `resize` and when a section opens. Do not rely on a `viewBox` scaled to the container (text would grow and shrink with it). Series use `--c1…--c7` in order; one hue per category across all charts. Light grid `#E5EBEF`, axis `#C1D1D3`, labels 12px `--ink-soft`, rounded bar tops (radius 6), the value of the lead series labelled directly, a legend (`.legend`) with swatches under the chart, and a white tooltip card with shadow. Savings/costs in a delta chart use semantic colours; a category chart never does. A chart has a text alternative (`<title>`/`aria-label` with the main message), and the data is also available as a table or the export. Explain flat or counter-intuitive results next to the chart.

### 8.5 States: loading, empty, error
Every list, table, chart and import has all three, never a blank area:
- **Loading**: skeleton rows (`.skel`) with the final layout; a spinner only on buttons; toast "Preparing…" for long exports.
- **Empty**: `.state` card with a Lucide icon, a title, one line that says why it is empty and a primary action when there is one ("No savings initiatives — Add initiative").
- **Error**: `.state.error` (red wash) with what failed, in plain words, and a Retry/Back action. Never a raw exception text.

### 8.6 Overlays and toasts
- **Modal / drawer** (`.overlay` > `.modal`): used for wide forms and confirmations that need more than a sentence. Title row with a close `×` (`.icon-btn`), Esc and a click outside close it, focus moves in and returns to the trigger, background scroll is blocked. A one-line destructive confirmation may use the browser `confirm()`; anything longer uses a modal.
- The **Guide** is not a modal: it has its own non-blocking drawer (section 8.7).
- **Toast** (`.toast`, bottom right, ~3 s, `aria-live="polite"`): result of an action ("Back to the base data", "Model saved · 12 inputs differ"). Errors stay until closed. Never use `alert()`.
- **Tooltip** (`.tip`): short, up to 320px, opens on hover and on keyboard focus; near the right edge of the page use `.tip-end`.

### 8.7 Guide (same structure in every tool, content written for each tool)
The Guide button opens the same guide everywhere. **The structure, order, format and behaviour are fixed; the content is derived from the tool in hand** (its tabs, sections, controls, buttons and concepts), never copied from another tool.

**Parts** (always these, in this order):
1. **Drawer** from the right (440px; full width on phones; slate-gradient head with "Guide" and one intro line; **search** field; primary button **▶ Tour of this tab**; switch **Show markers on the page**; then the list). Non-modal: the page stays visible and usable. Close with ✕ or Esc.
2. **List** grouped by headings in uppercase: **Getting started** first, then one group per tab in tab order (a one-view tool has one group named after the tool's view). Each entry: a numbered dark circle (numbering restarts per group), a bold title and a one-line summary. Searching filters title, summary and text; no match → "Nothing matches "…"".
3. **Tour card** (a floating card, not the drawer): title, step counter `n / N`, ✕, body, footer `☰ All entries · ← Back · Next →` (`Done` on the last step). It sits under a small element, or docked on the right beside a big one (table, chart) so the element stays visible; on phones it is a bottom sheet. Next/Back may switch tab, open a collapsed section, scroll the element under the sticky bars and **outline it** (3px orange, light dim around).
4. **Numbered markers** (accent gradient circles, 26px) at the top-left of each element of the active tab, same numbers as the list; a marker opens that step. They follow scroll, resize and re-rendered pages.

**Entries** (`GUIDE_ITEMS`: `{id, tab, sel, up?, title, short, html}`; `sel` is a CSS selector of the element it explains, `up` the ancestor to outline):
- **Getting started**: *The tabs* (what each is for, one bullet per tab), the **load / base data** and **Export model** entries when the tool has them (where the numbers come from, what is remembered, what a reset does), **Export PPT**, **Tool presentation**, and a note that every section has an **i** with its own text.
- **Per tab, in page order, top to bottom**: one entry per section; one per control group that is not obvious (filters, scenario selectors, switches); one for each table or chart explaining how to read it (columns, units, colours: green = better, red = worse, amber = intermediate); one for anything editable ("edits live only in this browser; Reset to base returns the section to the base data"). Concepts a user must know (a metric, an acronym of the client) get their own entry, using the client's exact terms.
- **Format of `html`**: short paragraphs and bullet lists, UI names in **bold** exactly as written on screen, at most one `<div class="gc-tip">` per entry, 40–120 words, English, present tense, no screenshots. **Never invent behaviour**: every sentence is checked against the code or by using the control.
- The **(i) tooltip of a section is the entry's `short` text** (`<span class="info-ic" data-guide="id">`): one text, two places, never two versions.

**Creating the guide for a tool that has none** (or completing an incomplete one):
1. Inventory from the DOM and the code: tabs, sections (`.sec`), header buttons, controls, tables, charts, resets, imports/exports, persistence. A script that lists them helps; the list is the checklist.
2. Draft one entry per item in the order above, deriving each text from the labels on screen, the tooltips the tool already has and what the code does. Ask the user for what cannot be derived (client terminology, business meaning of a metric) instead of guessing.
3. Add the config: `Kit.guide.init({tabs:{general:'Getting started', <view>:'<Tab name>', …}, items:[…]})` and `data-act="guide"` on the Guide button. In an existing tool the drawer, card, markers and tour are built with the kit's classes (`.guide-drawer`, `.guide-card`, `.guide-mark`, `.guide-hl`); if the tool already has its own guide, **keep its entries and restyle** it to this structure rather than rewriting the text.
4. Test (section 14): every `sel` resolves and is visible after its tab opens; every section and every header button has an entry; tour from first to last; Esc order (card first, then drawer); search; markers; no entry without an element, no element without an entry.

## 9. Responsive, accessibility, print

- **Three viewports are always checked: 390, 768 and 1440 px** (phone, tablet, desktop); 1920 as well for dashboards. In each one: no horizontal page scroll (`scrollWidth ≤ innerWidth`), nothing cut off, text readable, every function reachable.
- **Breakpoints**: ≤1280 gutters shrink and two-column grids stack; ≤980 the header grows and button labels collapse to icons (44px targets), the dock hides the logo; ≤640 type and gutters shrink, KPI cards go two per row, forms one column, modals become bottom sheets and drawers full width, toasts span the width.
- **Navigation**: tabs and chips scroll sideways inside their bar (one row at every width, no wrapping, no scrollbar, fading edge where there is more); the dock and sub-menu stay sticky but compact (56px dock, smaller chips) so they do not eat a phone screen.
- **Tables**: scroll inside `.tbl-wrap` with a sticky first column; a table with a few columns that must be read per row may become stacked cards at ≤640, keeping every column. Never shrink the text below the scale.
- **Charts**: redrawn at the container width on `resize` and on orientation change; labels thin out instead of overlapping; legends wrap; tooltips are opened by tap and closed by tapping elsewhere.
- **Touch** (`pointer:coarse`): targets ≥ 44px (44px controls, 40px chips and segmented options; 16px circles such as info and reset keep their look with a 24×44 hit area and 10px between neighbours); no information or action that exists only on hover (tooltips open on tap and on keyboard focus); no two hit areas overlap.
- **iOS Safari / Chrome Android**: inputs at **16px** or Safari zooms the page on focus; `100dvh`/`dvh` with a `vh` fallback instead of `100vh`; `env(safe-area-inset-*)` for fixed bottom elements; `background-attachment:fixed` is ignored on iOS (accepted); `:has()`, `dvh` and `inset` need iOS ≥ 16 / Chrome ≥ 105 (older browsers lose only the polish); native date and select pickers are kept; `viewport-fit=cover` only if safe-area is handled.
- **Keyboard and screen readers**: every control reachable in a logical order and visible on focus (orange ring), tabs with `role="tab"`/`aria-selected`, collapse with `aria-expanded`, tooltips on focus, Esc closes overlays, focus returns to the trigger, icon buttons have `aria-label`.
- **Contrast**: body text ≥ 4.5:1 on its background; header text on the photo takes the colour that reads over the zone behind it (dark or white) and, if it does not read, the framing is moved: no shadow, veil or layer (section 5); colour is never the only signal (section 2).
- **Motion**: transitions 150–200 ms, hover lift 1–2px; `prefers-reduced-motion` removes them.
- **Print** (`@media print`): hides dock, buttons, collapse, info and reset buttons; shows every view and every collapsed section; no photo, dark text; cards without shadow and unbroken across pages; table headers not sticky.
- **Dark mode**: light only, unless every chart and inline colour has been checked in dark. No manual theme toggle.

## 10. Modern finish and quality criteria

Gradients inside the palette, layered soft shadows, rounded corners (cards 18–22, controls 10–14, buttons and chips pill), elevation, hover lift and focus micro-interactions, generous spacing, clear hierarchy. Identity comes from the image, the icons and the semantic colour, not from decoration.

### Criteria (check on screenshots of every view, top and scrolled; one at 390px)
1. Header height 254px, the photo crop shows its subject **with nothing over it (no veil, gradient or translucent layer; no text-shadow on any header text)**; no eyebrow; under the h1, left-aligned, the subtitle (`AREA | FUNCTION`, h4 token, ink, area never repeated) and, on its own line, the source line (10.5px/500 grey `#819095`, names 600); every header text readable over the zone of the photo behind it (dark on light zones, white on dark ones), solved by moving the framing, also at 390px.
2. Buttons in the right order, identical format, icon left, readable on the image; the tool name and the buttons glide into the header strip as the page scrolls (no jump, no late pop-in; nothing else is repeated there), still work (open the Guide while scrolled) and return to the header at the top; strip + dock + sub-menu never cover content (anchors land below them).
3. Dock (logo + tabs + sub-menu) and strip visible at every scroll position, **solid, the pill keeps its rounded shape in every state and nothing shows through, above, between or in its corners once stuck**; with 12 tabs and 9 sections each bar stays one row, scrolls sideways with a fade on the edge that has more and keeps the active item in view at 390/768/1440; the highlighted chip matches the section on screen at top, middle and bottom of every view, after a chip click and at load of a short page.
4. Every section has icon, info and collapse; collapse never covers a control; every tabbed view has a sub-menu; **the Guide has the fixed structure of 8.7, an entry for every section and header button, and its selectors resolve.**
5. Every control of a type looks the same, with all five states; nothing keeps a native look (also inputs without `type`).
6. Every section with editable base data has exactly one reset, identical to the info button and next to it; the tooltip starts "Reset to base"; it confirms and is disabled when there is nothing to reset. Tools without base data have none.
7. Only Inter in the page (also inside SVG charts and codes); sizes match the scale.
8. Green/red/amber only with their meaning; data colours untouched; nothing in the accent colour that means "worse". **The accent is the one chosen by the user and appears only through the tokens** (no leftover `#F15D22` outside the brand logo and the series swap): switch `data-accent` on the finished tool and check every view, the chart legend and the PPT.
9. Contrast ≥ 4.5:1 with every accent (text on the accent gradient uses `--on-accent`); header text readable over its zone of the photo without shadow or veil (move the framing); colour is never the only signal.
10. Loading, empty and error states exist for every list, table, chart and import.
11. Forms and tables aligned (alignment check `scripts/align_check.py` = 0 misaligned rows), invalid fields do not move the grid; at **390, 768 and 1440px** no horizontal scroll, **every table inside its card** (`table-wrapper.right ≤ card.right`), nothing cut off, touch targets ≥ 44px (or 24×44 with spacing), inputs at 16px on touch, modals usable.
12. Charts drawn at 1:1, series colours in order, legend present.
13. No information or function lost compared with the previous version: every item of the inventory (section 0b) still works.
14. Same numbers as the previous version for the same inputs, and the same stored state, imports and exports (compare the baseline).

15. **Tool presentation** embedded, up to date, downloads offline, uses the tool's accent and icons (13b).

Before calling a tool finished, put before/after screenshots side by side, go through the list and say what was checked.

## 11. Numbers, dates and labels

### Input cells (money): European format, extra decimals hidden, not rounded
| Stored | Shown |
|---|---|
| 968152.86624 | `968.152,86` |
| 1132200 | `1.132.200,00` |
| 0.999 | `0,99` (hidden, not rounded) |
| `N/A`, free text | unchanged |

```js
function fmtMoney(v){ if(v==null||v==='') return ''; if(typeof v!=='number'||!isFinite(v)) return String(v);
  const neg=v<0; const s=Math.abs(v).toFixed(8); let [i,d]=s.split('.'); d=d.slice(0,2);
  i=i.replace(/\B(?=(\d{3})+(?!\d))/g,'.'); return (neg&&(+i.replace(/\./g,'')>0||+d>0)?'-':'')+i+','+d; }
const fmtOut=s=>String(s).replace(/^-/,'−');                      // displayed results and deltas: true minus
const rawNum=v=>v==null?'':(typeof v==='number'?String(v).replace('.',','):String(v));
function parseNumTxt(t){ t=String(t).trim().replace(/\s/g,'').replace(/^[−–]/,'-'); if(t==='') return null; let u=t;
  if(u.includes(',')) u=u.replace(/\./g,'').replace(',','.'); else if(/^-?\d{1,3}(\.\d{3})+$/.test(u)) u=u.replace(/\./g,'');
  const n=Number(u); return isFinite(n)?n:t; }
```
- **Inputs** keep an ASCII `-` (parseable and editable); **displayed results** use `−` (true minus) via `fmtOut`. The parser accepts both.
- Money inputs are `type="text" inputmode="decimal"` with `data-t="money"` and `data-raw` (full precision). Focus → show `data-raw` and select; blur → `fmtMoney`. Parse in a **capture-phase** `change` listener and give the tool's own handler the plain number, so calculations use the full value. A `MutationObserver` formats inputs rendered later.
- Mark only amounts of money (rates, prices, totals, baselines); counts, years, days and percentages stay plain.
- Outputs keep the project's existing style (`€51.52m`, `1,990k`) unless the user asks; ask once if outputs should also go European. En dash `–` for blank or zero cost cells (grey). Slides: millions with two decimals, unit in the subtitle (`EUR m`).
- Dates `01 Jan 2028`; Excel serial = day number + 25569.
- Use the client's terminology exactly; a rename is applied everywhere at once (UI, tables, legends, slides, tooltips, guide). Counts that only matter when positive are shown only when > 0.

## 12. UI conventions

1. **No dead controls**: every control changes something visible, or is disabled with a reason (a filter pill shows its count).
2. **Alignment is measured**, not eyeballed (section 14 test).
3. Selection is shown, not implied (active tab, pill, current scenario).
4. Persist user state in `localStorage` (always inside try/catch), normalise restored keys, and offer Reset to base (section 7).
5. Respect the layout limits of the source workbook (slots for scenarios, items, suppliers) because Export model writes back into them; the formula model adds spare slots and checks them (section 13).
6. Text short and operational, units next to labels.
7. Explain flat or counter-intuitive results where they appear.

## 13. Exports

### Export model (button **Export model**)
Requirement: *the same Excel model the tool was built from, with the current inputs and the changes done in the tool*.
1. If the tool already has a writer for its own inputs workbook that keeps the original layout (and a change log), reuse it.
2. Otherwise embed the original workbook (`MODEL_B64`) and the state parsed from it (`BASE_STATE`, before any sample data). Write `inputCells(state) → Map('Sheet|row,col' → value)` with exactly the positions the parser reads; `edits = diff(inputCells(S), inputCells(BASE_STATE))` (clears deleted items too); inject with JSZip into the sheet XML (`assets/code/xlsx-inject.js`: style kept, new cells copy the left/upper style, numbers as `<v>`, text as `inlineStr`, `spans` removed, shared-formula masters never overwritten and reported as `skipped`). Everything else survives (formulas, formats, validations, comments, charts). `fullCalcOnLoad="1"`, remove `calcChain.xml` and its references. Dates as serials. Formulas the app relies on that are missing are added with `{f:'…'}` and disclosed. Extra info goes in an appended sheet, never hand-written drawing/VML.
3. UI: toast "Preparing the model…", save `<model>_updated.xlsx`, toast how many inputs differ and any skipped cells.
4. Verify on a modified state: recalculate with LibreOffice (0 errors), read result cells with openpyxl and compare with the app to the euro, formulas still present, opens without repair.

### Export model with the outputs as formulas (Outputs, Summary, Guide and the model sheets)
Requirement: *the Excel that Export model writes is also the model's output, and a person can follow it*. Every result of the tool (the default view of each results tab: totals, NPV, per year, per category, per scenario) is rebuilt with **plain Excel formulas over the input sheets of the same workbook**, laid out **like the scenario workbooks people already use**, so another tool or a person can read the outputs, follow each figure back to its rate and factor, change any input (a rate, a factor, a date, a name) and get the recalculated results without the HTML. It applies to every tool whose results are computed from an inputs workbook; skip it only if the user declines or the tool computes nothing (say so). Helpers: `assets/code/formula-model-kit.js`; checks: `scripts/formula_model/`. A tool that exports by injecting into its original workbook (path 2 above) adds these sheets the same way: load the workbook it produced with ExcelJS and append them, or write them as sheet XML with one plain `<f>` per cell.

1. **Layout of the workbook: readable, not a calc engine (v3g).** The input sheets stay exactly as the tool writes them (it must still load the file back, and Load Model must ignore the new sheets: check that none of the new names matches a pattern its parser reads, e.g. one sheet per entity named `<Name>_<suffix>`). After the change log come:
   - **Outputs**: first a **Checks** block ("OK" or what to fix), then the result tables. Each table has one title row and **one header row**, the keys in the first columns (scenario #, name, status, owners, category), one row per scenario (or scenario × category), values as plain numbers with a number format, units in the title, no merged cells inside the tables. Keep the positions stable (other tools read them) and list them in Contents. Add a long table (scenario × category × year) as well as the wide ones.
   - **Guide**: one row per tab and per column or block of it ("Tab | Column / block | What it is"), written from the tool in hand. Deliver the same guide in the user's language as a document.
   - **Summary** (accent tab): **one column per scenario** (plus a few free columns for scenarios added later). Rows: the scenario's settings (which entity or option it takes for each part), the value of each category, the NPV, the cost per year, and a **check against the tool**: the totals the tool showed at export (computed in the page with the engine's own sum functions over the default view, with the UI filters reset and restored in `finally`) next to the model's, with `Difference = ROUND(model − tool, 2)`. 0 = same result; after an edit, the effect of the edit. Outputs adds a check line "Same cost as the tool at export".
   - **The model sheets**, one per step, with **descriptive names** in calculation order (generic order: Settings, the periods, the entities and their drivers per period, the value per item, one sheet per extra component of the result, Scenarios, Scenario_cost). Each one: title in row 1, the formula in plain words in row 2, headers from row 4 (or a short header block for period columns), frozen panes, filters on long tables.
     - **One row per thing with named columns**: one row per item × period, per rate (supplier × cost type × product × type), per part, per scenario × category. Keys are **names, not index numbers** (Supplier, Product, Type, OPCO as text; a `#` column only as a helper next to the name).
     - **No copy sheets: read every input where it is used.** A sheet that only links input cells (a rates list, a drivers-per-type list, a factors grid) is not a step: drop it and read the input cell in the sheet that uses it. The cost sheet (one row per item and period) shows the drivers of each row (usage, age, volume…) and, per supplier × cost type × product, the rate straight from the offer cell (`CHOOSE(type #, …)` for the type's column or the default rule), **the escalation factor as its own column**, only the factors that apply to that row (each looked up by formula in the offer's table at the row's driver value) and the cost = product of the visible columns. Look-ups that need a row choice (e.g. the assumptions row of the item's type and OPCO) go as a helper column on the entity sheet. No text reference where a value is needed, never a value the engine computed. Blocks only for the products with a rate at export, with a check if a rate appears later.
     - **Links to inputs in green** (`1C7A45`, semantic link colour) so the reader sees what comes from an input sheet; computed cells in the default ink.
     - Periods: a **Quarters** (or Months/Years) sheet with one row per period (index, year, label, first/last day, days, share under contract, NPV factor); sheets with periods as columns repeat a small header block (Q #, label, year, share, NPV factor) linked to it.
     - Scenario flags: one column per scenario on each cost sheet (1 = the scenario takes the row), so Scenario_cost is a plain `SUMPRODUCT(flag, column)`.
     - **A view the user asks for** goes in as one more model sheet, specific to that tool, not a rule for all.
   - Tab colours: model sheets grey `819095`; Summary, Outputs and the final cost sheet in the accent (`ACC.inkHex`). Contents and Template_Info describe Outputs, Summary, Guide and the model sheets, and what the formulas leave out (state that only lives in the browser).
2. **Sized to the data, with checks.** The tables are built for the entities in the workbook at export (suppliers, products, types, OPCOs, items, parts, contract periods), with direct links to the input cells (no INDIRECT: the model is not volatile and recalculates fast). Names are links, so renaming a supplier or a product in its input cell flows through. Scenarios get a few free rows (+5) because they are typed in the assumptions sheet. Outputs **checks** every overflow and says "export again from the tool": more rows in an input table than read, more columns than read, types / OPCOs / scenarios beyond the ones read, dates outside the periods of the model, an option that needs rows that were not written (e.g. items an option adds when that option was off at export). Only when the user needs to add entities in the Excel without the tool, use the older slot layout (spare slots + `K.mirror` INDIRECT copies of the per-entity sheets) and say it is harder to read.
3. **Same calculation as the tool.** Port the engine function by function into model sheets: same order of operations, same rounding, same defaults when an input is missing (from the tool's state, written into Settings with "not in the assumptions sheet: value of the tool at export"), same text rules (yes/no, percentages typed as 13, 13% or 0.13, dates as serials or ISO text: `K.yesNo`, `K.pctOf`, `K.dateOf`), same lookup rules in factor tables (exact key, else the open bracket ">N", else 1; keys ascending; approximate MATCH below the first key = the first row). **Every switch that changes the totals goes into the workbook, also the ones the tool keeps only in the browser (v3m)** (a toggle kept in localStorage): the export writes it as a row of the assumptions sheet with its current value, Settings reads it (fallback: the value at export) and the model sheets apply it with a formula. **The tool is the reference**: when the Excel and the tool differ, fix the Excel (the formula model), never the tool's calculation. **A per-entity on/off with a default per entity (v3n)** (e.g. whether one component of the cost applies to each supplier, off by default for some of them) is an input like any other: a switch in the tool where the entity's terms are edited (chip toggles, one per entity, stored as an input override so Reset to base and the change log see it), a Yes/No column (list validation) in the entity's input table of the workbook, read back by Load Model (Yes/No/1/0, the default when the cell is empty), a column in the model sheet that the cost formula multiplies by, and the default rule written once and used in the tool, the export and the reader. Never list such a switch under "not included": the Summary check compares with what the tool shows, so a switch left out makes the Excel and the screen differ.
4. **Desktop Excel compatibility** (stricter than LibreOffice: a file LibreOffice computes to the cent can still open with "Repair" and lose every formula):
   - **No shared formulas.** ExcelJS `fillFormula()` / `shareType:'shared'` writes `<f t="shared">`, which desktop Excel removed from 35 sheets ("Registros quitados: Fórmula compartida") although LibreOffice computed them. Write **a plain formula in every cell**: one formula for the top-left cell of a block, moved per cell by a reference translator (`K.FILL`: skips strings and sheet names, shifts the parts without `$`, also `L:L` ranges).
   - Array (CSE) formulas only for the mirrors (one `<f t="array" ref>` on the top-left cell is valid).
   - Excel 2010 functions only: INDEX, MATCH, SUMIFS, COUNTIFS, SUMPRODUCT, IFERROR, OFFSET, CHOOSE, text and date functions (INDIRECT only in the slot layout). No LET, LAMBDA, XLOOKUP, FILTER, dynamic arrays, MAXIFS/MINIFS/IFS/SWITCH/CONCAT/TEXTJOIN/IFNA (they need `_xlfn.` and a newer Excel). Largest value under a condition: `SUMPRODUCT(MAX(cond*value))`; never `SUMPRODUCT(IF(…))` (needs CSE in Excel); `N(+range)` is not an array; to test that a row of differences is all 0 use `COUNTIF(range,">=1")+COUNTIF(range,"<=-1")=0` (works with "" cells).
   - Sheet names as Excel writes them: bare when a plain identifier (`Settings!A1`), quoted otherwise (`'Input Data'!A1`, quotes doubled) (`K.q`).
   - Every formula under 8,192 characters and 64 nesting levels; array constants with `,` between columns (`{"RM","PA"}`).
   - Frozen panes only with a split above 0 (`{state:'frozen', ySplit:0}` is an invalid view: "Registros reparados: Vista").
   - `wb.calcProperties.fullCalcOnLoad = true`; no cached values needed.
5. **Size.** Plain formulas cost text. Keep the total in tens of MB of formula text and the file around 10 MB (a real cost model: ~670,000 formulas, 12 MB, export ≈ 16–25 s in the browser):
   - One row per thing keeps each formula short; repeat a lookup result in a helper column instead of nesting it.
   - Put per-row constants in columns (the row of the rate, the escalation row, the type # and OPCO #) and per-period values in the header block (year #, share).
   - Use `SUMIFS` over the long tables (e.g. cost per OPCO and period from the item rows) instead of one SUMPRODUCT per cell when you can.
   - Size grids from the data (not 64 periods when the data has 41).

   Measure with `K.stats()` (formula text per sheet), the file size and the export time in the browser (≤ ~20 s).
6. **Verify (all mandatory; report the numbers):**
   a. Reference numbers from the tool: with Playwright, load the HTML and read the engine's results (per scenario × category: total, NPV, per year) into JSON.
   b. Build the Excel exactly as the button does (call the export function in the page). Recalculate it with LibreOffice headless (`scripts/formula_model/recalc_lo.py in.xlsx out.xlsx`), read it with openpyxl (`data_only=True`) and compare every figure: max |diff| < 0.01. The Summary check must show Difference 0 in every scenario.
   c. Variants: script edits in the exported Excel, then recalculate it, load the same file into the tool and compare: same numbers. Cover these:
      - rates, factors, the drivers (volumes, usage), escalation and the discount rate;
      - an entity renamed in all its places;
      - a new entity with its sheets and a scenario;
      - an item added that takes a spare slot (e.g. an OPCO);
      - an incomplete scenario.
   d. Reload: the exported file loaded back into the tool gives the same results as before export.
   e. Structure: `scripts/formula_model/xlsx_formula_check.py exported.xlsx recalculated.xlsx --check-sheets Summary,Settings,…`. It must show 0 problems:
      - no `t="shared"`;
      - no formula over 8,192 characters;
      - every formula tokenises with balanced parentheses;
      - no newer-Excel functions;
      - no frozen pane without a split;
      - no error values in Outputs, Summary or the model sheets (pass them with `--check-sheets`; Calc_\* are always checked).
   f. Say what was not verified: opening and recalculation time in desktop Excel (Windows/Mac), unless the user tried it.

### Downloads when the tool is opened inside a preview (every download, v3p)
A document library (SharePoint, OneDrive, Teams, Outlook) can show an HTML file **inside a sandboxed preview frame**: the scripts run, so the tool looks fine, but the browser **blocks every download silently** (no file, no error on screen) unless the frame allows downloads, which the tool cannot change. A file picker (`showSaveFilePicker`) is refused there too. So:
- **Detect it once at start:** the page is inside another page (`window.self !== window.top`, or reading `window.top` throws) or it has an opaque origin outside `file:` (`window.origin === 'null'`).
- **Explain it on every download attempt** in that case: one notice (role `alert`, closable, above the content) that says the file may not have been saved, why (a preview that blocks downloads) and what to do (download the HTML from the library, or open it from a synced folder, and use the tool from there), with the file name. Hook it in one place, not per button: wrap `HTMLAnchorElement.prototype.click` for anchors with `download` (it also covers libraries that save with their own anchor, e.g. PptxGenJS `writeFile`) and listen for real clicks on `a[download]` (`assets/code/preview-download-guard.js`).
- **Never claim success there:** skip the "exported" toast when the notice is shown.
- Opened on its own (from disk or in its own tab) nothing changes: no notice, same downloads.
- Do not try to work around the block (new windows inherit the sandbox; data URLs and pickers are blocked too); the fix is to open the tool outside the preview.

### Export PPT (button **Export PPT**)
**Palette alignment (all downloads).** Every colour of the PPT and the Excel comes from the palette of section 2, and the colours of series, scenarios and categories are **the same constants the tool uses** (never a second list in the export code). Also fix what the libraries bring: the PptxGenJS default theme is the Office one (blue/orange/grey/yellow): replace its `clrScheme` values (`dk2 lt2 accent1…6 hlink folHlink`) with palette colours; its default chart line/grid colour `888888` becomes a palette grey (`819095`); ExcelJS default fills likewise. Run `python scripts/check_palette.py deck.pptx workbook.xlsx` on a real export: only colours that come from the loaded workbook (data) may remain, and say so. **OPCO logos in the deck:** wherever OPCOs are shown (a "Scope by OPCO" slide with a row per scenario, assumptions by OPCO…), draw the template logos as PNG (rasterise the SVG on a canvas at 4–5×; `pptOpcoPngs`, `pptOpcoRow` in `assets/code/ppt-kit.js`); an OPCO with no logo is written by name; show the slide only when there is more than one OPCO or a scenario filters by OPCO.
The results deck in the IAG Transform slide format with native charts and tables (PptxGenJS 4.0.1 from `https://cdn.jsdelivr.net/npm/pptxgenjs@4.0.1/dist/pptxgen.bundle.js`, `pptx.write({outputType:'blob'})`). Kit: `assets/code/ppt-kit.js` (`createDeck`, `content`, `table`, `stackedWithRows`); images as PNG data URIs `{logoNeg, logoPos, icon, pattern}`.
- **Accent:** call `pxSetAccent(document.documentElement.dataset.accent||'orange')` before `createDeck`. `PX.orange` then means "the accent"; `PX.accInk` is the accent as text on white, `PX.accDark` as text on the dark cover, and `PX_SERIES` has the series swap of section 2b. Recolour the cover's dot pattern PNG with `scripts/recolor_png.py <in> <out> <accent>` (keeps alpha and lightness) and pass it as `ASSETS.pattern`; the orange brand icon stays orange.
- 16:9 (10 × 5.625 in), **Arial**, palette of section 2. Cover: dark slate, dot pattern right, white logo, title 32pt bold white, subtitle 16pt bold in the accent, date, one grey line. Content: white, orange icon top-right, title `Section │ Title` 20pt bold `#233038`, one headline sentence from the data (11pt, `PX.accInk`), source line 6.5pt grey at y 5.08, footer "IAG Transform" in `PX.accInk` left, confidentiality centre, slide number right.
- **Semantic colours as in the tool**: worse than the reference `D64545`, better `2F9E5B`, partial `E6A700`; legends say "red = more expensive, green = cheaper" (or the equivalent for the metric).
- Tables: header `#233038` white bold, zebra `#F3F6F6`, group rows `#E0F2F3`, 7–7.5pt, numbers right-aligned, width ≤ 9.1 in, ≤ 12–14 rows per slide (paginate "(1/2)"). Never mutate a shared options object (`Object.assign({}, R, …)` per cell).
- **Storyline**: cover · executive summary (the headline figures and the main comparison) · one slide per major section in the tool's order (chart + table) · assumptions · appendix. A cost model adds cost breakdown and yearly view; an RFP comparator adds offers, compliance and ranking. Keep the order of the tool.
- Verify: export a rich state, `soffice --headless --convert-to pdf`, `pdftoppm -r 80 -png`, look at every slide (widths, wrapped headers, legend over axis, text over lines). Say what was not verified (PowerPoint desktop, CDN).

## 13b. Tool presentation (deck embedded in the HTML)

The **Tool presentation** button downloads a `.pptx` that sells and explains the tool. The deck is generated **once, when the tool is built or changes**, and embedded in the HTML. The engine that makes it **travels inside this skill** (`presentation/engine`), so no other skill is needed. **The rules of the deck itself (audience, structure, slide kinds, spec, design, validation) are in `references/presentation/README.md`, `narrative.md` and `spec_schema.md`: read them before writing the spec and do not restate them here.** This section only fixes what is specific to tools of this skill.

**What this skill adds**
- **Same identity.** The deck takes the **tool's accent** (`data-accent`, section 2b) for gradients, chips, section strips and tinted icons, and the **tool's own icons** (`data-icon`, section 4) for the cover tiles, tab columns, flow steps and section chips. Semantic green/red/amber stay as in the tool, the logo as in the template, nothing leaves the palette.
- **`scripts/presentation/studio.py`** runs the engine (`analyze`, `capture`, `build`, `check`) with those two things applied, with the installed browser (`$IAG_BROWSER` to point to one) and with screenshots recompressed. Install once: `python3 presentation/engine/scripts/setup.py` (isolated `.venv`; use its Python afterwards), or `pip install -r presentation/requirements.txt`.
- **`scripts/presentation/tool_icons.py`** lists tabs, sections and buttons with icon and accent, and the icon names the deck cannot draw. `presentation/engine/assets/icons.dat` holds the 150 Lucide icons plus the 20 template icons `iag-*` as white PNGs (recoloured on the fly; the generator unpacks the zip once into the temp folder by itself); the list of names is `INDEX.txt` inside the zip.
- **`scripts/presentation/embed_pptx.py`** embeds, checks and strips the deck.

**When.** Last step of "New tool" and of every restyle, after the tool is final and tested (the Guide, tabs and sections must be final: the deck describes them). A tool whose tabs, sections, features or labels later change is **stale** until the deck is regenerated (below).

**Steps** (follow `references/presentation/README.md` for 1–5; the work folder `work/` is never inside the delivered file):
1. `embed_pptx.py strip tool.html work/tool_clean.html` (the page without a previous deck).
2. `studio.py analyze` → analysis and 1440×900 screenshots of the tool's real state; look at them; `studio.py capture` for demonstrative states with the tool's own sample data, never invented numbers.
3. `tool_icons.py`, then write `work/deck.json` (language of the tool's interface, English by default; the tool's icon names; `evidence` per slide).
4. `studio.py build` (accent read from the HTML) → `studio.py check`, and **look at every slide**; check at least the one-slide pitch (first slide), the cover, a gradient card and a chip for accent and icons; run `scripts/presentation/test_pitch.py` after changing the engine.
5. `embed_pptx.py embed tool.html work/Tool.pptx tool_vNN.html [--name "Tool - presentation.pptx"]`.
6. Test the download (section 14, step 7a); report deck size and what the deck omits.

**How it is embedded.** One element before the first `<script>` of the body: `script#toolPptx` (`type="application/octet-stream"`, `data-name` = download file name, `data-sha` = fingerprint of the tool without the deck) holding the **base64** of the .pptx. Never parsed or decoded until the click; `Kit.presentation()` builds a `Blob` and downloads it; with no element the button is disabled. No network, no library. (A tool without the kit gets the same ~15 lines of `kit.js` as an add-on.)

**Size.** The HTML grows by 1.33 × the deck. Budget: **deck ≤ 6 MB** (file ≤ ~8 MB more than without it); the 16 MB page limit still applies. The deck always opens with a **one-slide sales pitch** (`pitch`: hook, the problems of the Why, what the tool proposes, three results; before the cover) and the number of slides is **not fixed** (typical 13–17, `references/presentation/README.md`); the limit is the size. To stay under: one capture per slide, `focus` crops instead of full pages, JPEG screenshots (done by `studio.py`), no full-size photos; if over budget, drop the least valuable captures or merge slides, do not split the deck.

**Regenerate.** `embed_pptx.py check tool.html` exits 1 when the tool changed after its deck was made (the fingerprint covers the whole page). Regenerate when a tab, section, control or button is added, removed or renamed; the accent or header image changes; the Guide text changes meaningfully. Not needed for fixes that do not alter what the tool does. Deliver the HTML with a deck whose check says "up to date", or say it is stale and why.

**Not in the deck:** the user's data, internal URLs, anything not visible in the tool; no savings or time figures without a source in the file.

**Known limits.** The light accents (steel, peach) cannot carry white text at 4.5:1, so the deck's filled surfaces use the deeper tone of the same family (steel `#5f6d71`, peach `#EE7432`); the peach deck reads close to orange. The preview is approximate: PowerPoint desktop was not used to verify the layout.

## 14. Build, test, deliver

### New tool
Start from the kit. Markup contract (no ids required):
```html
<body class="has-img">                                   <!-- or no class + .no-img on the header -->
<header class="app-hdr has-img"><div class="conf-label">INTERNAL USE ONLY │ NOT FOR ONWARD DISTRIBUTION</div>
  <div class="hdr-actions"><button class="hdr-btn">…icon…<span>Tool presentation</span></button>…</div>
  <div class="brand"><div><h1>Tool name</h1><div class="hdr-sub">Area | Function</div><div class="src-line" id="srcInfo">Source: <b>file.xlsx</b> (modified dd/mm/yyyy hh:mm) · sheet <b>Sheet</b> · N contracts</div></div></div></header>
<div class="nav-dock"><div class="nav-dock-in"><img class="dock-logo"><span class="dock-sep"></span>
  <div class="tabs"><button class="tab-btn" data-view="a"><span>Tab A</span></button>…</div></div></div>   <!-- one-view tool: <nav class="subnav"> with the chips here -->
<nav class="subnav-bar" data-for="a"><div class="subnav"><a class="sn-chip" href="#s1"><span class="sn-ic">…icon…</span>Section 1</a>…</div></nav>
<main class="app-main"><div class="view" data-view="a">
  <section class="sec" id="s1"><div class="sec-head"><span class="sec-badge">…icon…</span>
    <div class="sec-title"><h2>Title<span class="info-ic" data-tip="What this contains"></span><button class="reset-btn" data-reset="s1"></button></h2><p class="sec-sub">…</p></div>
    <div class="sec-tools">…filters…</div></div><div class="sec-body">…</div></section>
</div></main>
```
`kit/kit.js` adds the collapse buttons, tab switching, sub-menu, scroll-spy, tooltips, reset wiring (`Kit.resets`), toasts (`Kit.toast`), modals (`Kit.open/close`) and the money helpers; the tool keeps its own logic and calls `Kit.refresh()` after it changes data.

### Existing tool (restyle)
Add **one theme layer** (`<style id="…-theme">` after all other styles) plus one small behaviour add-on in an IIFE (a top-level `const` in an added script shares the global scope). Map the tool's classes onto the components by selector lists (`:is(.its-card, .its-panel)`) instead of renaming markup; change markup only where the structure requires it (header, button bar, dock). Keep the tool's ids and data attributes: its logic depends on them. Where it is scoped by tab ids, reuse the same id list to win specificity.

### Test (Playwright, network blocked; serve SheetJS, ExcelJS, JSZip, PptxGenJS from local files, PptxGenJS as `window.PptxGenJS`)
For a refactor, run every step on the **old and the new file** and compare; for a new tool, on the new file.
1. Clear `localStorage`, load, click every tab, collect `pageerror` and failed requests (0 expected).
2. The same edit in old and new gives identical results text (the baseline of section 0b); the same stored state after reload.
3. Every control of the inventory does something (hash the DOM/SVG before and after): buttons, filters, forms (valid and invalid input), calculations, imports, exports.
4. Persistence: edit, reload, state restored; Reset to base discards only its section.
5. Alignment of `label.f` rows → 0 misaligned; fonts check (computed `font-family` of every element, also SVG text) → only Inter.
6. Scroll-spy at several scroll positions of every view; reset buttons: disabled → enabled after an edit → confirm → base values → disabled.
7. Export model and Export PPT downloads, verified as in section 13 (for Export model also the formula model: same numbers as the tool to the cent after a LibreOffice recalculation, variants, reload and `xlsx_formula_check.py` with 0 problems). **Guide**: open from the button (also from the header strip while scrolled), search, an entry from the list, Back/Next across tabs, Esc order, markers, every entry's selector resolving, at 390 (bottom sheet), 768 and 1440.
7f. **PowerPoint menu and accent popover:** at 1440 (also docked in the strip) and 390: the PowerPoint button opens its menu inside the viewport, aligned to the button; each item downloads the same file its original button did; Esc / outside click / scroll close it; the Load Model menu still opens and closes (no shared class). Open the Accent popover: 0 swatches outside its box (also with all 10 custom colours).
7g. **Excel model menu (v3l):** at 1440 (also docked in the strip) and on a phone (iPhone 13): the bar reads Accent, Guide, Excel model, PowerPoint, with no separate Load Model / Export model; the menu opens inside the viewport showing only **Load model** and **Export model**; clicking Load model opens its options under it (reload, another Excel, HTML target, status) and a second click closes them; the menu opens collapsed again next time; Export model downloads the workbook and closes the menu; loading a file through the menu applies it and the status stays visible in the open menu (also after the tool downloads the new HTML); long file names wrap inside the menu on the phone; no console errors.
7h. **Header band and switches (v3m):** docked (scrolled) at 1280, 1440 and 1920 the photo band reaches the middle of the menu on **both** sides (sample a pixel 5px from the left and from the right edge at the height of the menu's middle: same dark band; below it, the page background). Formula model: turn on every switch of the tool that changes the totals (also browser-only ones), change a rate, export, recalculate: Summary difference 0; load that Excel back: the tool reads it without errors.
7i. **Speed and per-entity switches (v3n):** time the opening of the HTML with nothing loaded and after Load Model with the tool's own exported Excel (Playwright, until the first view is drawn): the second must not be more than ~1 s slower, and the HTML it saves must not grow by the size of the model sheets (check that the embedded workbook has only input sheets). Per-entity switches: default state as specified; turn one on and one off in the tool, export, recalculate: Summary difference 0; change the Yes/No column in the Excel, recalculate, load it: tool = Excel.
7k. **Icons and header (v3r):** `python scripts/icon_check.py <tool.html>` → 0 problems; in the browser, for every `.sec-badge svg`, `.sn-ic svg` and `.hdr-btn svg` the computed `fill`/`stroke` is the badge's text colour (white on the accent, `--on-accent`) or `none`, never `rgb(0, 0, 0)`; screenshot the badge of every section and look at it. Header: no `.eyebrow`; computed `text-shadow` is `none` on the h1, the subtitle, the source line, the confidentiality label and the strip title; no element with a translucent background or a gradient over the header photo; the subtitle is 11px/800/.08em uppercase ink (white with `.fg-light`) and the source line 10.5px/500 `#819095` with its names in 600; at 390, 768 and 1440 every header text reads over its zone of the photo (screenshot), and when it does not the framing (`--hdr-x`, `--hdr-y`, `--hdr-x-m`) is what changes.
7j. **Downloads in a preview frame (v3p):** serve the HTML over http and open it (1) on its own, (2) in an iframe with `sandbox="allow-scripts allow-same-origin allow-popups allow-forms allow-modals"` (no `allow-downloads`) and (3) the same with `allow-downloads`. Click every download (Export model, PowerPoint items, save HTML): (1) files download and no notice; (2) no file and the notice names the file, no "exported" toast; (3) files download and the notice is shown (it says *may*). No console errors.
7a. **Tool presentation:** `embed_pptx.py check` says up to date; click **Tool presentation** at 1440 and at 390 (touch) with the network blocked: the file downloads with the expected name, its bytes equal the deck, it opens (python-pptx and a PDF render), shows the tool's accent and icons; without an embedded deck the button is disabled; no `pageerror`.
7e. **Palette and OPCO logos:** `python scripts/check_palette.py <tool.html> <exported deck.pptx> <exported workbook.xlsx>` → 0 colours outside the palette (data URIs, embedded libraries and colours that come from the data are skipped); pick two accents in the selector (one dark, one light) and export the deck and the workbook with each: palette check passes, text on the accent is legible (scan the elements whose background is the accent: contrast ≥ 3:1) and the deck's accent text and cover pattern follow it; with OPCOs in the tool, the OPCO slide of the deck shows 1 logo per OPCO (`python-pptx`: picture count), and every OPCO shows its template logo (`img.opco-logo` count > 0, `alt` = name) in selector, chips and table rows, legible on its background.
7c. **Solid stack (leak test):** at 390, 768 and 1440, with and without header image, at scroll positions in and after the transition (0, 40, 90, 120, 200, 333, 700, 1200 px; add `padding-bottom` to short pages), paint every section, card and table magenta by injected CSS (do not paint the page background: the gutters beside the pill legitimately show it) and assert that, in every `html.is-stuck` state, **no magenta pixel appears in the rows from the top of the window to the bottom of the lowest sticky bar** (`range(0, bottom)`; screenshot + pixel scan). The four small corner gaps of the pill legitimately show the scrolling content (v2w): assert only that nothing shows **inside** the pill's rounded rectangle. Run it **with classic scrollbars** (Playwright: `chromium.launch({ignoreDefaultArgs:['--hide-scrollbars']})`; the headless default hides them and hides this class of bug), check that the pill's left/right edge equals the card inset (±1px) and save zoomed (2x) screenshots of the left and right edges and the four corners of the pill at 390, 768, 1100 and 1440 (stuck and during the transition) and look at them: no ghost piece, step, grey or dark spike beside the pill (the sections pass behind it as they are). Also compare a stuck frame with a frame before `is-stuck`: the pill has the same width, inset and rounded corners (all four corner pixels of the pill are page background, not bar colour).
7d. **Many tabs and sections:** a mock with 12 tabs and a tab with 9 sections: at 390, 768 and 1440 each bar is one row (all items share the same `top`), `scrollWidth > clientWidth` where it overflows, `data-more` appears on the right edge and the left one after scrolling, clicking the last tab or chip scrolls it fully into view, no page overflow, no console errors.
7b. **Accent:** build the tool with each of the four classic accents (`data-accent`) and two other palette colours (a dark tint, a light tint; hex through `Kit.setAccent`), screenshot a tabbed view, scrolled view with the pinned strip, a chart and the Guide; assert the tokens, `on-accent` text contrast ≥ 4.5:1, no page errors, and the exported PPT (cover, a content slide, a chart legend) per accent.
8. **Responsive:** at 390 (touch, `isMobile`), 768 (touch) and 1440, for every view: `scrollWidth ≤ innerWidth`, each table's wrapper inside its section's box (also tables rendered after load), the header strip forms progressively on scroll (frames at 0/1/40/80/120/160/200/400, no jumps) with the buttons working, the plane runs once without errors, screenshot top and scrolled, interactive elements smaller than 44×44 listed, input font-size ≥ 16 on touch, a tap on an info tooltip and on a modal trigger works, tables and charts fit. Also Tab through the page: every control shows a focus ring and a modal traps and returns focus. Use the WebKit engine if installed; if not, say that Safari was not tested.
9. Click by `data-*` attributes; `get_by_text` may hit descriptive text.

Published pages: scripts only from cdnjs.cloudflare.com, cdn.jsdelivr.net/npm, unpkg.com, code.jquery.com; exact versions; everything else inline. Max 16 MB; the HTML grows by ~1.35 × the embedded workbook. To port an Excel model read **input cells only**, re-implement the calculation and match the workbook's cached results to the euro for every scenario, then with modified inputs.

**Report** (short): what changed and what was kept on purpose; the inventory with the result of each item (works / not tested); what was tested, with numbers; what could not be tested (Safari iOS, real devices, PowerPoint desktop) and **the risks left** (browsers without `:has()`, bugs found and not fixed, anything the user must check); before/after screenshots at the three viewports.

## Pitfalls seen in practice
- **Colour outside the palette.** "Nearly the same" blue, teal-green, purple or brown, or a hex invented for a chart: not allowed. Only slide 12 colours plus red/green/yellow to indicate. Run `check_palette.py`.
- **Accent limited to four.** The accent is any palette colour; derive every token with `Kit.setAccent` and check contrast, do not add one CSS block per colour.
- **A button restored with `textContent` loses its icon** after a click ("Building…" then the label). Save `innerHTML`, change only the label `<span>` and restore `innerHTML`; test the icon after the click.
- **Export code with its own colours.** Series, scenario or accent colours typed again in the PPT/Excel code drift from the tool (a scenario was orange-first in the tool and slate-first in the PPT). Read the tool's constants; and `'FFxxxxxx'` / `'xxxxxx'` quoted hexes are colours too (check_palette sees them).
- **A literal orange in CSS, SVG or export code** stays orange when the user picks another accent. Use the variables / `ACC`.
- **A download that works from disk fails from a document library.** The library showed the HTML in a sandboxed preview: scripts ran, downloads were dropped without any message, and the tool even said "exported". Detect the preview and explain what to do (section 13, downloads in a preview).
- **OPCO as plain text.** Where an OPCO appears, use its template logo (`Kit.opcoTag`); on a checked orange chip put the logo on a white pill.

- **A black icon on a section badge.** A Lucide icon (filter, search…) written as `<svg class="ic" viewBox="0 0 24 24">` with no `fill="none"` and no `ic-l` takes the SVG default paint, black, instead of the badge's white. Write every icon with its full contract (section 4), keep the kit's safety net and run `icon_check.py`; look at every badge.
- **Fixing a header text that does not read with a shadow, a veil or a gradient.** Not allowed (v3r): change the text colour for the zone (ink / `.fg-light`) or move the framing (`--hdr-x`, `--hdr-y`); on a phone `--hdr-x-m`. Ink text left on a dark photo (or white on a light one) is the typical miss: check the screenshot.
- Remapping every hex to the palette turned "Green" chips grey and savings into plain text: exclude semantic colours.
- Removing a tool's photo made it generic and older: keep imagery unless it shows an outdated logo.
- `:is(#id) .x` rules beat `html body .tab-panel .x` (an id outranks any number of classes): override them with the same id list or sticky bars keep `top:0` and hide behind the dock.
- Restyling native controls: the tool's id-scoped rules and `!important` markers win; scope the component rules with the same id list and keep the edited-value rule last. `:not(.switch input)` needs a modern browser.
- A selector list with `input[type=text]` misses inputs **without a `type`** (they render with the old native look): include `input:not([type])`.
- `[hidden]` loses against a component rule with `display:inline-flex`: add `.reset-btn[hidden]{display:none !important}` (same for any hideable component).
- A disabled button with `opacity` also fades its tooltip: dim by colour.
- Scroll-spy evaluated only while loading highlights the wrong chip (collapsed sections are short): re-evaluate on load and on every height change; and never pick "last section at the bottom" on a page that cannot scroll.
- A chart in a scaled `viewBox` has giant text on wide screens: draw it at the container's width.
- An error message under a field inside an `align-items:end` grid pushes the field up: position the message absolutely.
- A table header cannot stick under the dock to the page when the table is inside a scrolling wrap: give long tables a max height instead.
- The same status named `better/worse` in CSS and `pos/neg` in JS leaves badges uncoloured: one naming (`pos/neg/mid/flat`).
- Copying another tool's guide text into a new tool: the structure is copied, the content is written from the tool in hand.
- A guide entry whose element is in a collapsed section or another tab shows nothing: open the section and switch the tab before measuring and highlighting.
- A tag-like text (`</script>`) inside inline JS, even in a comment, ends the script early and silently kills the tool: never write HTML tags in comments of inline scripts.
- Embedding the deck before the kit script is parsed matters: put it before the first `<script>` of the body, or the button is disabled at load.
- Photographing the tool *with* its embedded deck makes captures and sizes recursive: analyse the stripped page.
- A deck written before the tool was final describes sections that no longer exist: regenerate after the last change and run `check`.
- Corner fillers (strips painted with the page background) were dropped in v2v/v2w: they mismatch a scrolling photo and a classic scrollbar and look like grey or dark spikes. Do not replace them with a clip of the sections either; the visual test must still run with scrollbars visible.
- A translucent or blurred nav bar, or unfilled corner wedges once stuck, lets the content show while scrolling. Do not fix it by widening the pill to the full window, do not square the pill's corners and do not paint the corners with a colour: keep the rounded pill and let the sections slide behind it untouched.
- Letting `.tabs`/`.subnav` wrap hides the next row under or over the content: keep one row and scroll sideways with edge fades; a mask on a scroller that also owns the bar colour would make the bar itself see-through, use sticky fade strips instead.
- Cloning the buttons into the strip loses their handlers: move the same node (`append`) and move it back (leave an invisible same-size slot in the header).
- A strip that slides in at a threshold looks like a jump; link it to the scroll (`--p`) instead. While the page scrolls, never read layout (`getBoundingClientRect`) in the scroll handler: measure on load/resize.
- Mobile: `.hdr-actions` stretches to the full width of its flex parent, so its measured right edge is wrong: measure the union of the buttons' rectangles.
- Naming the accent colour (`#F15D22`, "orange") inside a component instead of the token makes the other accents impossible: even gradients, rings (`rgba(var(--accent-rgb),…)`), checkbox ticks and the header dot pattern (use a mask with `--accent-grad`) read tokens.
- White text on the steel or peach gradient is below 4.5:1: `--on-accent` is dark there. Accent-coloured text on white uses `--accent-ink`.
- Keeping orange as a chart series while the accent is also a series colour: swap slots (section 2b) so the accent is never confused with a category.
- Putting the title and buttons inside the dock (v2h) made it too crowded and was not what was asked: they belong to the header and are shown by the strip.
- A section scrolled to by an anchor ends up under the strip: `scroll-margin-top` must include `--strip-h`.
- A table wider than its card pushes the card out of the page: see section 8.3 (every table in a scroll wrapper, `min-width:0` on grid/flex ancestors).
- Re-creating a node with `innerHTML` to restyle it drops its listeners and state: move or wrap the node.
- Two neighbouring tiny buttons with enlarged hit areas overlap and the wrong one fires (info and reset): keep 10px between them on touch.
- Tooltips that open only on hover do not exist on a phone: open them on tap.
- ExcelJS shared formulas (`fillFormula`) open fine in LibreOffice and match to the cent, but desktop Excel removes them all on opening ("Repair"): write a plain formula per cell (`K.FILL`) and run `xlsx_formula_check.py` before delivering.
- A frozen pane with `ySplit: 0` and no `xSplit` is an invalid view that Excel repairs: freeze only with a split.
- `A>0+B>0` is `A>(0+B)>0`: parenthesise each comparison in formulas built by string concatenation.
- An overflow check of a list ("more items than slots") fired when the list exactly filled its slots: flag it only when the last slot is used and the next source row is not blank.
- Writing formulas out made one model's workbook 198 MB of formula text: helper columns, whole-column INDEX references and grids sized from the data brought it to ~100 MB (6.9 MB file, ~15 s export).
- Never write a file while still reading it; back up before scripted edits. Sandbox shells may not expand `{a,b}`. Tool output shows JSON-escaped quotes; the files contain plain text.

## Diferencias respecto a la versión anterior

| Tema | Versión 1 | Versión 2 (esta) |
|---|---|---|
| Alcance | Apps de analítica de compras con el modelo de una herramienta concreta | Cualquier herramienta de IAG de un solo archivo: dashboards, comparadores, simuladores, formularios, modelos de Excel; se decide al empezar si tiene pestañas o una sola vista y qué botones, y si hay datos base |
| Objetivo visual | Formato de la diapositiva IAG Transform, plano | Herramientas modernas, atractivas e impactantes, no como una diapositiva; paleta IAG con degradados, sombras, tarjetas con elevación, microinteracciones |
| Imágenes | Prohibida la foto de avión; siempre cabecera slate con puntos | Imagen de cabecera solo del template de IAG, elegida por el usuario (la skill pregunta, nunca decide); la misma imagen con velo es el fondo; slate con puntos solo si no se elige ninguna |
| Altura de cabecera | Mínimo ~300px, variable | Fija e idéntica (254px), con y sin imagen; el recorte con la posición vertical |
| Textos de contexto | Sin posición definida | En una línea de metadatos justo debajo del título, alineada a la izquierda con él |
| Navegación | Pestañas subrayadas | Dock fijo siempre visible con logo, pestañas con icono y submenú (o chips de secciones en el dock si hay una sola vista); scroll-spy que resalta la sección visible |
| Secciones | Sin requisitos | Todas con icono, información, colapsar y, si hay datos base, reset |
| Volver a los datos base | Sin regla | Un botón por sección con el aspecto del de información y a su lado; «Reset to base · …»; confirma y se desactiva sin cambios; sin datos base no hay botón |
| Controles | Sin regla común | Un componente por tipo (campo, chip, segmentado, casilla, interruptor, rango, botón, insignia) con cinco estados; desactivado siempre atenuado por color; validación en línea que no mueve el formulario |
| Componentes nuevos | — | Tarjetas KPI, deltas e insignias, tablas, gráficos a escala 1:1, estados de carga/vacío/error, modales y paneles, toasts, tooltips |
| Tokens | Valores sueltos | Un bloque `:root` completo (paleta, series, semánticos, tipografía, forma, controles, layout) y un kit CSS/JS de referencia |
| Botones | Contorno blanco, nombres y orden libres | Barra fija arriba a la derecha: Tool presentation (o el botón PowerPoint), Guide, Export model (si hay Excel), Export PPT (si aplica); los ausentes no dejan hueco |
| Tipografía | Solo Arial, tamaños sueltos | Una familia (Inter embebida, también en gráficos y códigos, sin monoespaciada) con escala definida; Arial solo en el PPT |
| Iconos | Sin reglas | Solo del template de IAG; Lucide (mismo trazo) únicamente para lo que el template no cubre |
| Color semántico | Rojo solo funcional; «peor» en naranja | Verde = mejora, rojo = coste/empeoramiento, ámbar = intermedio, gris = neutro; nombres `pos/neg/mid/flat` en todo; nunca se recolorean; los colores del Excel se respetan; el color nunca es la única señal |
| Degradados y sombras | No | Sí, dentro de la paleta; radios 18–22px |
| Responsive, accesibilidad, impresión | Sin reglas | Escritorio primero (1280–1920), usable a 390px; teclado, foco, contraste, `aria`; estilos de impresión |
| Modo oscuro | Obligatorio y automático | Opcional, solo si todo se ha revisado en oscuro |
| Menos específica | Referencias a una herramienta concreta (PPT, clases, ids) | Contrato de marcado por atributos `data-*`; mapeo por selectores para herramientas existentes; guion del PPT adaptable |
| Forma de trabajar | Restyle completo | Aditivo: preguntar antes de quitar, capturas antes/después, 14 criterios de calidad numerados, pruebas de scroll-spy, reset, fuentes y 390px, siempre archivo nuevo |
| Refactorizar herramientas existentes | Restyle completo sin inventario | Sección 0b: inspeccionar antes de tocar, inventario de funciones, línea base con Playwright, plan, sin cambios de lógica ni datos no pedidos, sin eliminar ni simular, los fallos hallados se comunican y no se corrigen en silencio |
| Responsive y táctil | 1440 y 390 sin más | Siempre 390, 768 y 1440; objetivos táctiles de 44px, tooltips por toque, inputs a 16px (iOS), `dvh`, safe-area, modales como hoja inferior, tablas y gráficos adaptados, navegación por teclado |
| Validación | Lista de pruebas | Mismas pruebas sobre el archivo anterior y el nuevo, persistencia, teclado y tres viewports; informe con inventario, lo no probado y riesgos pendientes |
| Otra identidad visual | — | Se cambian los valores de los tokens y se conservan estructura, componentes y color semántico; se pide la referencia en vez de inventar estilos |
| Título y botones al hacer scroll | La cabecera desaparece al desplazarse | La franja ya no aparece de golpe: está ligada al scroll (`--p`); el resto de la cabecera se desplaza a su alrededor mientras el título y los botones avanzan más despacio, como si se quedasen fijos, y se asientan en la franja fija justo encima del dock sin saltos; fondo = la misma foto con velo o gradiente slate que aparece progresivamente; menos movimiento con `prefers-reduced-motion`. Antes (v2h–v2k): la franja se deslizaba al cruzar un umbral. Se muestra solo el nombre y los botones (los mismos nodos, iconos por debajo de 1100px); el dock sigue siendo logo y pestañas; la cabecera de 254px y la imagen no cambian |
| Tablas | Scroll interno sin garantía | Toda tabla dentro de un contenedor con scroll dentro de su tarjeta en cualquier viewport; `min-width:0` en ancestros; `Kit.wrapTables()` envuelve las tablas de herramientas existentes (también las pintadas después) moviendo el mismo nodo |
| Animación | — | Un avioncito del template hace una pirueta (un bucle) en el header de todas las herramientas, al cargar y luego cada ~9 s (2,8 s de vuelo + 6 s de pausa); detrás del contenido, sin alterar altura ni imagen; se pausa con la pestaña oculta o la cabecera fuera de pantalla; desactivada con `prefers-reduced-motion` e impresión |
| Guía de la herramienta | «Guide» sin definición | Estructura fija en todas (cajón lateral con buscador, recorrido de la pestaña, marcadores numerados, tarjeta paso a paso con resaltado) con el contenido derivado de cada herramienta; si no existe se crea siguiendo el procedimiento del apartado 8.7, si existe se conserva y se adapta; el texto de la (i) de cada sección es el de la guía |
| Botón Accent (v3r) | Opcional («cuando el proyecto lo quiere») y luego obligatorio (v3q) | Incluido por defecto en toda herramienta; solo se omite si el usuario lo pide expresamente (nunca por iniciativa propia) |
| Cabecera (v3r) | Eyebrow encima del título; línea meta con todo el contexto; texto blanco con `text-shadow` y a veces un degradado oscuro sobre la foto | Sin eyebrow (entre la etiqueta de confidencialidad y el h1 no va nada); subtítulo `ÁREA \| FUNCIÓN` (o `ÁREA \| SUBÁREA \| FUNCIÓN`) bajo el h1 con el token h4 en tinta, sin repetir el área; línea de origen `Source: <archivo> (modified …) · sheet … · N …` en 10,5 px/500 gris `#819095` con los nombres en 600 (se mantiene el elemento si lo escribe JS, p. ej. `#srcInfo`); sin `text-shadow` en ningún texto de la cabecera ni en el título de la franja; la foto tal cual, sin velo, degradado ni capa; color del texto según la zona de la foto (tinta sobre zonas claras, blanco con `.fg-light` sobre oscuras) y, si no se lee, se mueve el encuadre (`--hdr-x`, `--hdr-y`; en móvil `--hdr-x-m`, 22 % por defecto) |
| Iconos sin relleno (v3r) | Un icono Lucide escrito sin `fill="none"` se pintaba en negro (p. ej. el de la sección Filters sobre la insignia de acento) | Contrato completo por tipo de icono (Lucide: `fill="none"` + `stroke="currentColor"`; template: `fill="currentColor"`), red de seguridad en `kit.css` y `scripts/icon_check.py` en las pruebas (paso 7k) |
| Se mantiene igual | — | Formato numérico europeo (decimales ocultos, no redondeados), etiqueta de confidencialidad, alineación de formularios y tablas, paleta IAG Transform, Export model y Export PPT |
| Acento elegible en la herramienta y colores alineados | Acento fijo por herramienta; PPT y Excel con colores propios | Botón **Accent** con toda la paleta (popover de muestras, contraste, se recuerda); el acento llega a pantalla, gráficos, Excel y PPT exportados; PPT y Excel usan las mismas constantes de color que la herramienta y solo la paleta (tema de PowerPoint y líneas por defecto corregidos); logos de OPCO también en el PPT (diapositiva «Scope by OPCO»); `check_palette.py` sobre HTML, PPT y Excel |
| Botón PowerPoint, muestras de acento y logos por alias (v3f) | Tool presentation y Export PPT como dos botones; la fila de colores custom se salía del recuadro del selector; el logo de OPCO solo con algunos nombres | Un único botón **PowerPoint** con menú (Results deck / Tool presentation) que delega en los botones originales ocultos; las muestras de cada fila se ajustan en varias líneas dentro del recuadro; logos de OPCO también por códigos IATA/OACI (BAW, IBE, IBS, VLG, EIN) |
| Botón Excel model (v3k) | Load Model y Export model como dos botones | Un único botón **Excel model ▾** con menú: **Export model** arriba (cierra el menú al pulsarlo) y debajo el bloque **Load model** (estado, recargar, elegir otro Excel, dónde se guarda el HTML); el botón original de exportar queda oculto con `.xm-src` y su lógica intacta |
| Menú Excel model y orden de la barra (v3l) | El menú mostraba Export model y debajo todo el bloque de Load model; la barra empezaba por Excel model | El menú solo muestra **Load model** y **Export model**; Load model despliega debajo sus opciones (recargar, otro Excel, dónde se guarda el HTML y el estado). Orden de la barra: **Acento, Guía, Excel model, PowerPoint** |
| Interruptores solo del navegador en el Excel (v3m) | Un interruptor que la herramienta guarda solo en el navegador quedaba fuera del Excel: con él activado la herramienta y el Excel no cuadraban | Todo interruptor que cambie los totales va a la hoja de supuestos y a Settings y se aplica con fórmula; la herramienta es la referencia: se corrige el Excel, no la herramienta |
| Franja de la cabecera al hacer scroll (v3m) | La imagen llegaba a mitad del menú solo por la izquierda | La franja ocupa todo el ancho (`left:0; right:0; width:auto`) y llega a mitad del menú por los dos lados |
| Herramienta lenta tras cargar el Excel exportado (v3n) | Al cargar el Excel exportado (con el modelo de fórmulas) la herramienta lo guardaba entero dentro del HTML, que más que doblaba su tamaño, y lo leía entero cada vez que se abría | Load model quita del Excel las hojas del modelo y deja solo las de entrada antes de leerlo y de guardarlo en el HTML; el Excel del usuario no se toca y Export model sigue escribiendo todas las hojas con fórmulas |
| Interruptor por entidad con valor por defecto (v3n) | No había forma de desactivar un componente del resultado para una entidad concreta | Interruptor por entidad en la herramienta, columna Sí/No en el Excel leída al cargar, aplicada con fórmula; el valor por defecto se define una sola vez |
| Skill genérica (v3o) | Las reglas citaban funciones de una herramienta concreta (tipos de coste, escenarios y opciones de un modelo de costes, nombres de hojas y de proveedores) | Las reglas hablan de entradas, entidades, elementos, periodos, escenarios e interruptores, y valen para cualquier herramienta; los ejemplos completos están en `examples/` |
| Descargas desde una vista previa (v3p) | Abierta desde una biblioteca de documentos (p. ej. SharePoint), la herramienta funcionaba pero no descargaba nada (Excel, PowerPoint) y no avisaba | La herramienta detecta que está dentro de una vista previa y, en cada descarga, avisa de que el fichero puede no haberse guardado y de qué hacer (descargar el HTML o abrirlo desde una carpeta sincronizada); no dice «exportado» si no lo sabe |
| Paleta estricta, acento libre y logos OPCO | Paleta IAG con otros tonos permitidos; acento entre cuatro | Solo los colores de la diapositiva 12 del template IAG Transform (más rojo, verde y amarillo solo para indicar); el acento puede ser **cualquier** color de la paleta (`Kit.setAccent` calcula todos los tokens con contraste); donde aparece una OPCO se muestra su logo del template (`Kit.opcoTag`); `check_palette.py` lo verifica; el botón Export model conserva su icono |
| Color de acento | Solo naranja | Se elige por herramienta entre cuatro acentos de la paleta (naranja por defecto, pizarra, acero, melocotón) o cualquier otro color de la paleta con `data-accent` en `<html>`; cada uno trae su degradado y sus tokens (`--accent`, `-ink`, `-icon`, `-wash`, `-soft`, `-grad`, `--on-accent`, `--tick`); texto oscuro sobre acero y melocotón por contraste; el acento ocupa la serie 2 y el naranja pasa al hueco que dejó; el color semántico, el logo y el avión no cambian; la skill pregunta el acento igual que la imagen; el PPT lo hereda (`pxSetAccent`, `recolor_png.py`) |
| Tool presentation | Botón sin definición (PPT hecha aparte) | La PPT va **incrustada en el propio HTML** y la skill es **autosuficiente**: el motor de generación (scripts, plantilla IAG, iconos, logos, reglas de narrativa y esquema) viaja dentro de la carpeta (`presentation/engine`, `references/presentation`), sin depender de otra skill; (base64 en `script#toolPptx`, descarga offline desde un solo archivo); se genera al terminar la herramienta, con capturas reales a 1440, los **iconos** (`data-icon`) y el **acento** de la herramienta dentro de la paleta; presupuesto de 6 MB; `embed_pptx.py check` avisa de que está desactualizada y se regenera cuando cambian pestañas, secciones, funciones, acento o imagen; el número de diapositivas no es fijo (típico 12–16, el límite real es el peso); las reglas de narrativa están en un único apartado de referencia |
| Dock y menú al hacer scroll | La barra se ensanchaba a todo el ancho al fijarse (banda detrás) o se volvía cuadrada; el contenido pasaba por detrás | La «nube» (píldora flotante con el margen de la página) mantiene su forma redondeada en todos los estados, también fija; solo se rellenan, con el mismo fondo de página que los huecos laterales, las cuatro cuñas fuera de las esquinas (dos franjas fijas `html::before/::after`); sin `rgba` ni blur, sombra suave inferior, alturas con `ceil`; las cuñas se colocan sobre la píldora medida (no sobre el margen de la ventana, que con barra de scroll clásica no coincide); prueba de fugas pintando el contenido de magenta y prueba visual con barras de scroll visibles (48 estados, 0 fugas, 0 desalineados; sin las cuñas, fugas) |
| Excel de Export model | Solo los inputs, con los cambios hechos en la herramienta | Además lleva **todos los outputs con fórmulas de Excel** para usarlos en otras herramientas: hoja **Outputs** (chequeos y tablas con una fila de cabecera y claves fijas), hoja **Guide** (cada pestaña y columna explicada; la misma guía en el idioma del usuario como documento) y hojas grises **Calc_\*** con el cálculo paso a paso. Se adapta a renombres y entidades nuevas por nombre (INDIRECT) con huecos libres y chequeos; recalcula al cambiar cualquier input. Fórmulas normales celda a celda (nunca fórmulas compartidas de ExcelJS, que Excel de escritorio elimina al abrir), solo funciones de Excel 2010, nombres de hoja como los escribe Excel, paneles válidos y tamaño medido. Verificado al céntimo con LibreOffice frente a la herramienta, con variantes, recarga y `xlsx_formula_check.py` (sección 13) |
| Modelo de fórmulas legible (v3g) | Outputs sobre hojas Calc_\* grises con índices numéricos, huecos libres e INDIRECT: difícil de seguir | Hojas con nombre por paso (Settings, periodos, entidades, coste por elemento con la tarifa de la oferta, la escalación y los factores que aplican a cada fila… Scenario_cost), una fila por cosa con columnas con nombre como los Excel de escenarios, tarifas y factores por fórmula enlazados a la celda de la oferta (enlaces en verde), hoja **Summary** con una columna por escenario y la comprobación contra la herramienta (diferencia 0), tablas al tamaño de los datos con checks de «exportar de nuevo». Una vista que pida el usuario va como una hoja más de esa herramienta |
| Muchas pestañas o secciones | Se apilaban en filas debajo | Una sola fila que se desplaza de lado, sin barra visible, con degradado en el borde que tiene más y la pestaña o sección activa siempre a la vista (probado con 12 pestañas y 9 secciones a 390, 768 y 1440) |
