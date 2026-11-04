#!/usr/bin/env python3
"""Asistente de instalación (solo librería estándar). Crea un entorno aislado `.venv` dentro de la skill, instala las
dependencias, comprueba que todo funciona y genera una presentación de prueba. No toca el Python del sistema."""
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
REQUIRED = ["python-pptx", "lxml", "Pillow", "numpy", "beautifulsoup4"]
OPTIONAL = ["playwright"]  # capturas reales de la interfaz


def say(msg=""):
    print(msg, flush=True)


def run(args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True)


def pip(pkgs):
    r = run([PY, "-m", "pip", "install", "--disable-pip-version-check", "-q", *pkgs])
    return r.returncode == 0, (r.stderr or r.stdout).strip().splitlines()[-1:] 


def find_browser():
    cands = []
    if sys.platform == "win32":
        import os
        for base in filter(None, (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA"))):
            cands += [Path(base, "Google/Chrome/Application/chrome.exe"), Path(base, "Microsoft/Edge/Application/msedge.exe")]
    elif sys.platform == "darwin":
        cands = [Path("/Applications/Google Chrome.app"), Path("/Applications/Microsoft Edge.app")]
    else:
        cands = [Path("/usr/bin/google-chrome"), Path("/usr/bin/chromium"), Path("/usr/bin/microsoft-edge")]
    return next((c for c in cands if c.exists()), None)


def main():
    say("=== IAG Tool Presentation Studio · instalación ===\n")
    if sys.version_info < (3, 9):
        say(f"✗ Se necesita Python 3.9 o superior (tienes {sys.version.split()[0]}). Instala una versión reciente desde python.org o pide a IT que la instale.")
        return 1
    say(f"✓ Python {sys.version.split()[0]}")
    if not PY.exists():
        say("… creando entorno aislado (.venv)")
        try:
            venv.EnvBuilder(with_pip=True).create(VENV)
        except Exception as e:
            say(f"✗ No se pudo crear el entorno: {e}")
            return 1
    say("… instalando librerías (puede tardar un par de minutos)")
    ok, tail = pip(REQUIRED)
    if not ok:
        say(f"✗ Falló la instalación de librerías: {tail}\n  Comprueba la conexión a internet / el proxy corporativo y vuelve a ejecutar.")
        return 1
    say("✓ Librerías base instaladas")
    ok, _ = pip(OPTIONAL)
    br = find_browser()
    if ok and br:
        say(f"✓ Capturas de la interfaz disponibles (navegador: {br.name})")
    else:
        say("! Sin capturas automáticas de la interfaz (falta Chrome/Edge o Playwright). La skill funciona igualmente con elementos gráficos.")
    say("… comprobando con una presentación de prueba")
    out = ROOT / ".test_deck.pptx"
    r = run([PY, ROOT / "scripts/build_deck.py", ROOT.parent.parent / "examples/presentation/deck.json", out])
    if r.returncode != 0 or not out.exists():
        say("✗ La prueba falló:\n" + (r.stderr or r.stdout)[-600:])
        return 1
    out.unlink()
    say("✓ Prueba correcta\n")
    say("Listo. Ya puedes usar la skill en Claude: dale el HTML de una herramienta y pídele la presentación.")
    say(f"(Python de la skill: {PY})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
