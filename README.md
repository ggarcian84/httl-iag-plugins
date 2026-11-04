# HTTL IAG · Plugins de Claude

> **INTERNAL USE ONLY · NOT FOR ONWARD DISTRIBUTION**
> Repositorio del equipo HTTL (NTT DATA) para IAG.

Este repositorio es un **marketplace de Claude**: un catálogo del que Claude Code instala plugins y skills del equipo y los mantiene actualizados.

## Qué plugins hay

| Plugin | Qué hace | Cómo se usa |
|---|---|---|
| `iag-transform` | Estándar de herramientas de analítica IAG Transform: construir, renovar o extender herramientas HTML con el formato de la casa (identidad visual, cabecera, navegación, controles, exportación a Excel y PowerPoint). Incluye la skill `procurement-analytics-app-v2`. | Pídele a Claude que cree o restile una herramienta IAG Transform, o escribe `/iag-transform:procurement-analytics-app-v2`. |

Resumen ejecutivo de la skill: [docs/Resumen_skill_IAG_Transform.pdf](docs/Resumen_skill_IAG_Transform.pdf)

---

## Instalación (una sola vez por persona)

### Antes de empezar

Necesitas **Claude Code** instalado. Como el repositorio es público, no hacen falta cuenta de GitHub, token ni `gh`.

Si al añadir el marketplace da un error de SSH, ejecuta esto una vez en la Terminal, cierra y abre la Terminal, y repite el paso 1:

```bash
echo 'export CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1' >> ~/.zshrc
```

### Paso 1 · Añadir el marketplace

En Claude Code, escribe:

```
/plugin marketplace add ggarcian84/httl-iag-plugins
```

Debe responder: `Successfully added marketplace: httl-iag-plugins`.

### Paso 2 · Instalar el plugin

```
/plugin install iag-transform@httl-iag-plugins
```

### Paso 3 · Activar las actualizaciones automáticas (importante)

Por defecto vienen **desactivadas**. Sin este paso no recibirás las versiones nuevas por tu cuenta.

1. Escribe `/plugin`.
2. Entra en **Marketplaces**.
3. Selecciona `httl-iag-plugins`.
4. Pulsa **Enable auto-update**.

### Paso 4 · Comprobar que funciona

Escribe `/plugin` y revisa que `iag-transform` aparece como **enabled**. Después prueba, por ejemplo:

```
Crea una herramienta de analítica IAG Transform para comparar ofertas de proveedores
```

---

## Cómo me entero de una versión nueva

- **Con auto-update activado:** se actualiza sola al abrir Claude Code. Si hay cambios, los verás en la siguiente sesión.
- **Manualmente**, cuando quieras forzarlo:

  ```
  /plugin marketplace update httl-iag-plugins
  ```

- Los cambios de cada versión están en [CHANGELOG.md](CHANGELOG.md).

---

## Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| Error de SSH o de conexión al añadir el marketplace | Claude Code intenta SSH y no tienes clave | Define `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` (ver «Antes de empezar») |
| El plugin no se actualiza | Auto-update desactivado | Repite el Paso 3 o ejecuta `/plugin marketplace update httl-iag-plugins` |
| No aparece la skill | Plugin no instalado o desactivado | Revisa `/plugin` y ejecuta `/reload-plugins` |

---

## Para quien mantiene el repositorio

### Estructura

```
.claude-plugin/marketplace.json        catálogo: lista los plugins disponibles
plugins/iag-transform/
├─ .claude-plugin/plugin.json          nombre y versión del plugin
└─ skills/procurement-analytics-app-v2/  la skill
docs/                                  documentación (no se instala con el plugin)
CHANGELOG.md                           historial de versiones
```

### Publicar una versión nueva

1. Edita la skill en `plugins/iag-transform/skills/procurement-analytics-app-v2/`.
2. **Sube `version`** en `plugins/iag-transform/.claude-plugin/plugin.json` (por ejemplo, de `2.0.0` a `2.1.0`).
   Si no cambia el número, nadie recibe el cambio, aunque hagas push.
   No pongas `version` también en `marketplace.json`.
3. Anota el cambio en `CHANGELOG.md`.
4. Valida y sube:

   ```bash
   claude plugin validate .
   git add .
   git commit -m "iag-transform 2.1.0: descripción del cambio"
   git push
   ```

### Añadir otro plugin o skill

1. Crea `plugins/<nombre-del-plugin>/.claude-plugin/plugin.json` con `name`, `version` y `description`.
2. Coloca sus skills en `plugins/<nombre-del-plugin>/skills/<nombre-de-la-skill>/SKILL.md`.
3. Añade una entrada en la lista `plugins` de `.claude-plugin/marketplace.json`:

   ```json
   { "name": "<nombre-del-plugin>", "source": "./plugins/<nombre-del-plugin>", "description": "Qué hace" }
   ```
   El `name` debe coincidir con el de su `plugin.json`.
4. Valida, anota el cambio en `CHANGELOG.md` y haz commit y push.
