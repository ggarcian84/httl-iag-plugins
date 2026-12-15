# Tool presentation: rules of the bundled engine

The engine (`presentation/engine/`) turns the HTML of a tool into an editable `.pptx` in the IAG Transform brochure style (flat navy and accent fills, cards, icon chips, windows with real screenshots; all native shapes, text and pictures). **The script does not decide the content: you read the analysis, write the narrative, and the engine lays it out consistently.** Never invent features, figures or benefits: every claim must be justifiable from the HTML (tooltips, headings, labels, code); write it in `evidence` on each slide.

Files in this folder: `narrative.md` (**the single definition of the deck structure**, in Spanish, as written for the engine), `spec_schema.md` (the `deck.json` fields of every slide kind), the complete example deck is in `examples/presentation/deck.json` at the skill root. SKILL.md section 13b says *when* and *how it is embedded*; this file says *how the deck is made*.

## Requirements (once)
`python3 presentation/engine/scripts/setup.py` creates an isolated `.venv` inside `presentation/engine`, installs `presentation/requirements.txt` (`python-pptx lxml Pillow numpy beautifulsoup4`, optional `playwright`), checks the browser and builds a test deck. **If `presentation/engine/.venv` exists, run every script with its Python.** Screenshots use the Chrome or Edge already installed (Playwright `channel`), or `$IAG_BROWSER` (path to a Chromium executable); with no browser the engine still works with native graphic elements. Windows, macOS and Linux; PowerPoint is not needed.

## Workflow (working folder `work/`; commands are the wrappers of `scripts/presentation/studio.py`)
0. **Audience and tone**: ask (or assume) who it is for. Default **external customers**: benefit language, no internal jargon, limits phrased positively. Executives → more value and real figures; users → more functional detail.
1. **Analyse**: `studio.py analyze work/tool_clean.html work/` → `work/analysis.json` (title, headings with their help, buttons, controls, tables, downloads/uploads, AI signals, external dependencies) and `work/screens/*.png` (one capture per tab, sub-tab and section). Read the JSON and look at the captures (`contact_sheet.py work/screens mosaic.png`). If the HTML is large or minified, do not read it whole: use `analysis.json` and grep.
2. **Demonstrative captures** (if the automatic ones are empty, collapsed or without data): write `work/plan.json` and run `studio.py capture work/tool_clean.html work/plan.json work/` (steps click/select/fill/open/shot by text or selector, see the docstring of `scripts/capture_plan.py`). Use viewport ≈ [1100,760] and `scale` 2 so text is legible; hide floating elements with `hide`; check each capture (data present? no overlays?).
3. **Narrative**: decide the slides (`narrative.md`). Language: that of the tool's interface unless the user asks otherwise. Short messages, benefits, no paragraphs.
4. **Spec**: write `work/deck.json` (`spec_schema.md`; full example in `examples/presentation/deck.json` at the skill root). **Write the `pitch` first** (top-level key): the hook, the Why problems and what the tool proposes, from the same evidence as the `before_after` slide; if you leave it out the builder drafts one from `before_after` + `cover` and warns you. Use the tool's own icon names (`iag-*`, from `tool_icons.py`).
5. **Build**: `studio.py build work/deck.json work/Tool.pptx work/tool_clean.html --screens work/screens` (prints overflow / call-out warnings; the accent comes from the HTML).
6. **Validate (mandatory)**: `studio.py check work/Tool.pptx work/prev` runs `check_deck.py` (overflow, out of bounds, small fonts, overlaps) and renders previews + a contact sheet: **look at the slides**. Fix the spec (shorten texts, adjust `focus`/`crop`, change kind) and repeat until there are no cuts, overlaps or empty slides. The preview is approximate; PowerPoint gives the final look.
7. Deliver the `.pptx` (here: embed it, SKILL.md 13b) and summarise: slides, what was left out and why, limitations (e.g. captures without data).

## Slide kinds (`kind`)
`pitch` (the one-slide sales pitch, always FIRST) · `cover` · `before_after` (challenge → with the tool) · `kpis` (exceptional, verifiable figures only) · `fullshot` (one large capture with 3 captions) · `gallery` (3 captures with captions) · `section` (separator) · `problem_solution` · `cards` (grid of cards: overview, features, considerations; `style:"gradient"`; `aside` side panel) · `feature` (one feature: real capture with call-outs + legend + Inputs/Outputs/Benefit strip; without capture: Inputs → what it does → Outputs columns) · `bands` (rows with a mini-capture) · `flow` (steps with IN/OUT) · `tabs` (gradient columns: tabs, modules) · `ai` (AI capabilities with the assistant capture or a simulated chat) · `closing`. Fields of each: `spec_schema.md`.

## Number of slides
The count is **not fixed**: the structure is (one-slide pitch → cover → 3 sections → closing; minimum 2 content slides per section, at most 4 sections) and the content decides the rest. Typical decks have **13–17 slides** (the one-slide pitch included) (`narrative.md` › what is omitted: no AI → no AI slide; single screen → no flow; minor features go to a `gallery`; never a "figures" slide from interface counts). The hard limit is the **size of the deck** (SKILL.md 13b), not the number of slides.

## Design rules (do not break them)
- Headers as in the reference: title 34 pt bold top-left, subtitle 14 pt slate, white→cream background; cover, closing and separators with the flat dark slate. Palette and Arial from `iag_theme.py`; the accent replaces the orange (`studio.py`).
- Titles ≤ ~45 characters, cards ≤ ~110, 3–4 points per legend. If a text does not fit, shorten it.
- One slide per relevant feature (purpose, inputs, outputs, benefit); do not repeat the same idea.
- Real captures whenever they exist; `focus:[x%,y%,width%]` to enlarge the useful zone (text ≥ ~9 pt on screen). Numbered call-outs only if you can place them precisely (% of the visible zone).
- Icons: names in `INDEX.txt` inside `presentation/engine/assets/icons.dat` (Lucide: white / accent / navy) plus the tool's template icons `iag-*`. IAG logos in `presentation/engine/assets/logos`.
- Speaker notes in `notes`; `evidence` is added as "Origin in the HTML".

## Contents of the engine
`presentation/engine/assets/iag_template.dat` (corporate template without slides: pattern, 58 layouts, theme) · `assets/icons.dat` (150 icons + 20 `iag-*`, unpacked at runtime) · `assets/logos` · `scripts/` (analyze_html, capture_plan, build_deck, iag_theme / iag_prims / iag_slides, check_deck, render_preview, contact_sheet, fetch_icons, setup). Only python-pptx, lxml, Pillow, numpy (and beautifulsoup4, playwright for the analysis); paths with `pathlib`.
