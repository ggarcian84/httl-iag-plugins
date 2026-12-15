# Changelog

## 2.4.1
- Botón **Help**: el correo del owner y la distribución se agrupan en un recuadro «Questions, feedback or suggestions?» dentro del diálogo.
- `SKILL.md` (paso 1c): al lanzar la skill se pregunta por el equipo, el correo del owner (solo el correo, sin nombre; es también la dirección para preguntas, comentarios y sugerencias) y la distribución. Si falta un dato, el diálogo muestra «To be confirmed».
- `kit.css`, `kit.js` y los 3 ejemplos actualizados.

## 2.4.0
- Nuevo botón **Help** (siempre el último de la barra de la cabecera, también en la franja fija al hacer scroll). Abre un diálogo con el equipo que desarrolla la herramienta, el correo para preguntas, comentarios y sugerencias, el owner, la distribución y un aviso de confidencialidad, todo en color plano. Los datos salen de un bloque JSON `#toolHelp` (`kit.js`, `kit.css`, ejemplos).
- `SKILL.md`: al lanzar la skill pregunta equipo, correo de contacto, owner y distribución (paso 1c); si falta un dato el diálogo muestra "To be confirmed".

## 2.3.0
- Sin degradados en los colores del tema: chips, iconos, botones, insignias, KPI destacada, cabecera sin foto y diapositivas en color plano; se quitan también los brillos de color (`kit.css`, `kit.js`, `accent-selector.js`, ejemplos, motor de presentaciones y `SKILL.md`). `--accent-grad` y `--slate-grad` conservan el nombre con un color plano.

## 2.2.0
- `SKILL.md`: descripción recortada a 915 caracteres (el límite al subir la skill es 1.024) y sin `: ` que pueda romper el YAML; mantiene las palabras que la activan (MRO supplier logos, Export model, Export PPT).

## 2.1.1
- Cabecera con foto: al hacer scroll ya no aparece una banda de imagen con borde y sombra sobre la cabecera. El título y los botones se deslizan directamente sobre la foto hasta quedar fijados arriba, sin degradado oscuro ni capa propia (`kit.css`, `kit.js`, `SKILL.md` y los 3 ejemplos).
- El título de la barra comprimida toma el color de texto de la cabecera (`--hdr-fg`; blanco con `.fg-light`).
- El subtítulo, la línea de origen y la etiqueta de confidencialidad se desvanecen antes (en el primer sexto del recorrido), para que no se crucen con el título.
- La banda que queda detrás de la píldora al fijarse respeta ahora el encuadre horizontal de la foto (`--hdr-x`).

## 2.1.0
- Nuevo pack de logos de proveedores MRO permitidos (~87, familias I&C, HM, Cabin, Logistic, C&E e IAG MRO): `assets/template/mro_logos.dat` y `scripts/mro_logos.py` (listar, comprobar nombres y generar solo los logos que usa cada herramienta).
- `kit.js`: `Kit.addMroLogos` y `Kit.mroTag(name)` (texto si el proveedor no está permitido). `kit.css`: estilos `.mro-tag`, `.mro-logo` y `.mro-wall`.
- `ppt-kit.js`: `pptMroLogos` y `pptMroRow` para llevar los logos a las presentaciones.
- `SKILL.md`: nueva regla de logos MRO (nunca un logo inventado o descargado de la web), actualizado el árbol de archivos y la tabla de diferencias.

## 2.0.0
- Primera publicación del plugin `iag-transform` con la skill `procurement-analytics-app-v2`.
