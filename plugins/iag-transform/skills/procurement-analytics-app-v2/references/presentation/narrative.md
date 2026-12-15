# Narrativa y secciones (fuente única)

Público por defecto: **clientes externos**. Títulos = beneficio, sin jerga interna, límites en positivo.
Fuentes dentro del HTML (en orden de fiabilidad): ayudas/tooltips junto a encabezados, descripciones de sección, etiquetas de
botones/controles, `title`/`aria-label`, opciones de `select`, cabeceras de tabla, cadenas del script (límites, privacidad,
dependencias). Las capturas muestran lo que el usuario ve. Nada sin evidencia; anótala en `evidence`.

## Estructura del deck
**One slide → Portada → 3 secciones → Cierre.** Las secciones son siempre estas tres, en este orden:

| # | Sección (`section`) | Pregunta que responde | Diapositivas que contiene (tipos) |
|---|---|---|---|
| 1 | **Why it matters** | ¿Por qué me interesa? | `before_after` (reto → con la herramienta) · `tabs` «What you get» (3 beneficios con icono) |
| 2 | **What you can do** | ¿Qué consigo con ella? | 2–4 diapositivas de funcionalidad agrupadas por valor (`feature` con captura / `fullshot`) · `gallery` con el resto de vistas o resultados |
| 3 | **How it works** | ¿Cómo se usa y qué necesito? | `flow` (3–6 pasos, empieza por cargar los datos) · `ai` (si existe) · requisitos en positivo (`cards` style gradient (filled, flat colour)) |

- **One slide de venta** (`pitch`): es **siempre la primera diapositiva**, antes de la portada, y no pertenece a ninguna sección (hereda la de la portada). Una sola diapositiva de marketing que se entiende en 10 segundos: **gancho** (titular ≤ ~60 caracteres con la parte clave resaltada en `highlight`; p. ej. «El problema. La solución.») → **los problemas del «Why»** (3–4, los mismos retos que la diapositiva `before_after`, en palabras del cliente) → **lo que propone la herramienta** (titular + 3–4 puntos con icono propio de la herramienta, más una captura real si existe) → **3 resultados** en la franja inferior (los mismos verbos que las píldoras de la portada). Reglas: todo sale de la herramienta (anota en `evidence` de dónde); **ninguna cifra, ahorro ni plazo sin fuente**; sin jerga interna; frases cortas (título de fila ≤ ~40 caracteres, texto ≤ ~45). Mismo fondo oscuro de la portada y acento de la herramienta.
- **Portada** (`cover`) y **Cierre** (`closing` con `cta`) no pertenecen a ninguna sección.
- Cada sección empieza con una diapositiva `section` (`items:"auto"`, `number` 01/02/03). Las secciones llevan `section:"Nombre"` en
  ese separador; el resto del bloque lo hereda (etiqueta numerada arriba, franja lateral de color y secciones nativas de PowerPoint).
- **Resultados** (gráficos, tablas, exportaciones) van dentro de «What you can do», no en sección aparte. Solo en herramientas cuyo
  producto principal son entregables (≥4 diapositivas de resultados) se permite una 4.ª sección «Results».
- **Datos de entrada** (Excel, plantillas) van como primer paso del `flow` en «How it works».
- **La IA nunca es sección propia**: su diapositiva va siempre en «How it works», entre el `flow` y los requisitos.
- Mínimo 2 diapositivas de contenido por sección; si una tendría 1, fúndela con la vecina. Máximo 4 secciones.

## Qué se omite
Sin IA confirmada → sin diapositiva de IA. Sin problema demostrable → `cards` «Qué hace y para quién» en vez de `before_after`.
Herramienta de una sola pantalla → sin `flow`; basta una `feature`. Funcionalidades menores → `gallery`, no una diapositiva cada una.
Nunca diapositivas de «cifras» a partir de recuentos de interfaz (pestañas, unidades, opciones configurables).

## Reglas de contenido
- Beneficios solo si se derivan de una función visible; nunca cifras de ahorro/tiempo sin fuente.
- Diapositiva de IA: dónde se ejecuta, si los datos salen del equipo, qué requiere (descarga única, internet) y qué funciona sin IA.
  No afirmes «sin servidor» si hay llamadas externas (`analysis.json › dependencies`); matiza.
- Señales de IA: lee `static.ai_signals.hits`; distingue IA real (modelo, LLM, WebLLM, API) de palabras sueltas.
- El `cta` del cierre es texto genérico; `contact` solo si el usuario lo facilita.
