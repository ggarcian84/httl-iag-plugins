# Esquema del deck spec (`deck.json`)
```json
{"tool":"Nombre", "meta":{"title":"…","author":"IAG Transform"}, "slides":[ {"kind":"…", …} ]}
```
Campos comunes: `notes` (texto del orador), `evidence` (dónde lo dice el HTML). Imágenes: nombre dentro de `--screens` o ruta
absoluta. Iconos: ver `INDEX.txt` dentro de `assets/icons.dat` (p. ej. `chart-column`, `plane`, `lock`).

- **pitch** (el «one slide» de venta; SIEMPRE la primera diapositiva, antes de la portada): clave de primer nivel `"pitch"` del spec (o primera diapositiva `kind:"pitch"`): `eyebrow, title, highlight?, subtitle, problems_label?, problems[≤4]{icon,title,text?}, solution{label,headline,points[≤4]{icon,title,text?}}, image?+focus|crop, punch[≤3]{icon,label}`. `highlight` = parte del `title` que se resalta. Sin `pitch`, `build_deck.py` genera un borrador desde `before_after` + `cover` y avisa.
- **cover**: `eyebrow, title, subtitle, pills[≤3], tiles[≤4]{icon,label}, monogram | image(+crop)`
- **section**: `title, subtitle?, number?, items[≤5]{icon,title,text?}`
- **problem_solution**: `title, lead, problems[≤4]{title,icon,items[]}, solution{badge,headline,sub,points[≤4]{title,text,icon}}`
- **cards**: `title, lead, cards[≤9]{icon,title,text}, style?("gradient"), aside?{icon,badge,headline,text}`
- **feature**: `title, lead, image, focus[x,y,ancho]% | crop[x0,y0,x1,y1]%, callouts[{n,x,y}] (% de la zona visible),
  points[≤4]{title,text}, io{inputs,outputs,benefit}`; sin `image`: `io.inputs_list[], io.outputs_list[], badge, headline, points`
- **bands**: `title, lead, rows[≤4]{title,icon,text,image?,crop?}`
- **flow**: `title, lead, steps[≤6]{title,icon,text,input,output}, footer?{icon,text}`
- **tabs**: `title, lead, columns[≤5]{icon|(número), title, subtitle, bullets[≤6]}`
- **ai**: `title, lead, image? | chat[{role:"user|assistant",text}], cards[≤4]{tag,icon,title,text}`
- **closing**: `title, subtitle, points[≤4]{icon,title,text}`
- **before_after**: `title, lead, before{label,headline,points[≤5]}, after{label,headline,points[≤5]}`
- **kpis**: `title, lead, kpis[≤4]{value,label,text}, footer?{icon,text}` (solo cifras comprobables)
- **fullshot**: `title, lead, image, focus|crop, callouts?, points[≤3]{icon,title,text}`
- **gallery**: `title, lead, items[≤3]{image, focus|crop, icon, title, text}`
- **closing**: añade `cta{title,text,contact[]}`
- Etiqueta de sección: `section` en la primera diapositiva de cada bloque (se muestra sobre el título y crea las secciones de PowerPoint).
