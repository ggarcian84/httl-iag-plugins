"""Descarga iconos Lucide (licencia ISC) y los rasteriza a PNG blanco/naranja con fondo transparente.
Solo se usa para (re)generar los PNG de iconos (después se empaquetan en assets/icons.dat, con INDEX.txt); la skill NO necesita red en ejecución normal."""
import io, os, subprocess, sys
import pymupdf
from PIL import Image

NAMES = """activity plane layout-grid chart-column check sliders-horizontal file-x file-spreadsheet file-text file-down file-up
house dollar-sign star calendar download log-in trending-up circle-dollar-sign percent box building-2 clock database shield-check
chart-line chart-no-axes-combined chart-pie chart-bar funnel message-square-text sparkles zap lock bot brain cpu
users user settings search layers workflow git-merge list-checks clipboard-check target gauge rocket lightbulb puzzle globe
mail bell upload refresh-cw repeat shuffle scale calculator table-2 table-properties wallet coins banknote receipt
wrench hammer truck package route map map-pin flag shield triangle-alert info circle-help book-open graduation-cap
eye eye-off pencil save share-2 link copy folder folder-open image presentation monitor smartphone laptop server cloud
wifi key fingerprint scan-search microscope flask-conical atom leaf recycle sun moon battery plug
arrow-right arrow-down move-right check-check circle-check x ban hourglass timer alarm-clock history
columns-3 rows-3 grip layout-dashboard panel-left square-stack blocks component network sigma pi variable
wand-sparkles message-circle messages-square languages type text-cursor-input mouse-pointer-click hand-coins piggy-bank handshake briefcase
award trophy medal thumbs-up heart badge-check crown flame""".split()

def render(svg: str, color: str, px=256):
    svg = svg.replace("currentColor", color)
    doc = pymupdf.open(stream=svg.encode(), filetype="svg")
    pg = doc[0]; z = px / max(pg.rect.width, pg.rect.height)
    pm = pg.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True)
    return Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGBA")

def main(out="assets/icons"):
    os.makedirs(out, exist_ok=True); ok = []
    for n in NAMES:
        try:
            url = f"https://cdn.jsdelivr.net/npm/lucide-static@0.468.0/icons/{n}.svg"
            svg = subprocess.run(["curl", "-sSf", "-m", "20", url], capture_output=True, check=True).stdout.decode()
        except Exception as e:
            print("skip", n, e); continue
        for tag, col in (("w", "#FFFFFF"),):  # los demás colores se generan al vuelo (iag_theme.icon_path)
            render(svg, col).save(f"{out}/{n}.{tag}.png", optimize=True)
        ok.append(n)
    open(f"{out}/INDEX.txt", "w").write("\n".join(ok))
    print(len(ok), "iconos")

if __name__ == "__main__":
    main(*sys.argv[1:])
