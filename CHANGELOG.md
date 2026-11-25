# Changelog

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
