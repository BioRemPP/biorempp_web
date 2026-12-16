"""Render every panel SVG in ENTREGAVEIS/FIGURAS/SVG/paineis_individuais to a
600 dpi LZW TIFF, in ENTREGAVEIS/FIGURAS/TIFF/paineis_individuais, at the size
the panel occupies in its composed figure."""
import glob, io, os, re
import resvg_py
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "ENTREGAVEIS", "FIGURAS")
HERE = os.path.join(BASE, "SVG", "paineis_individuais")
DEST = os.path.join(BASE, "TIFF", "paineis_individuais")
os.makedirs(DEST, exist_ok=True)

for src in sorted(glob.glob(os.path.join(HERE, "*.svg"))):
    head = open(src, encoding="utf-8").read(400)
    mm_w = float(re.search(r'width="([\d.]+)mm"', head).group(1))
    target = round(mm_w / 25.4 * 600)
    vb_w = float(re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+)', head).group(1))
    dpi = target / (vb_w / 72.0)
    png = bytes(resvg_py.svg_to_bytes(svg_path=src, dpi=float(dpi)))
    im = Image.open(io.BytesIO(png)).convert("RGB")
    dst = os.path.join(DEST, os.path.basename(src)[:-4] + ".tif")
    im.save(dst, compression="tiff_lzw", dpi=(600, 600))
    print("%-18s %5d x %5d px   %6.1f mm" % (os.path.basename(dst), im.size[0], im.size[1], mm_w))
