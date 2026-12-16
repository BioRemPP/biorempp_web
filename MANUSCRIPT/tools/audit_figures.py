"""NAR compliance audit for the files in ENTREGAVEIS/FIGURAS.

For every vector master it walks the tree, carrying the cumulative scale
through nested <svg> viewBox mappings and transform= attributes, so the
reported type size is the size the reader sees at the delivered width.
For every raster it reports the pixel grid, the resolution, the compression
and the colour mode.
"""
import glob, math, os, re, sys
from lxml import etree
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

SVG = "http://www.w3.org/2000/svg"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "ENTREGAVEIS", "FIGURAS")

MM_PER_PT = 25.4 / 72.0
MIN_PT = 6.0          # NAR: no lettering below ~6 pt at final size
MAX_MM = 180.0        # NAR: full page width


def mm(value):
    m = re.match(r"([\d.]+)\s*(mm|pt|px|in)?$", (value or "").strip())
    if not m:
        return None
    v, unit = float(m.group(1)), (m.group(2) or "px")
    return {"mm": v, "pt": v * MM_PER_PT, "px": v * MM_PER_PT, "in": v * 25.4}[unit]


def tr_scale(attr):
    """Uniform scale carried by a transform attribute."""
    s = 1.0
    for fn, args in re.findall(r"(scale|matrix)\(([^)]*)\)", attr or ""):
        n = [float(v) for v in re.split(r"[,\s]+", args.strip()) if v]
        if fn == "scale":
            s *= math.sqrt(abs(n[0] * (n[1] if len(n) > 1 else n[0])))
        else:
            s *= math.sqrt(abs(n[0] * n[3] - n[1] * n[2])) if len(n) >= 4 else 1.0
    return s


def font_sizes(path):
    """Every rendered font size in the file, in points at the delivered width."""
    root = etree.parse(path).getroot()
    vb = [float(v) for v in root.get("viewBox").split()]
    out = []

    def walk(el, scale, size):
        if isinstance(el.tag, str):
            tag = etree.QName(el).localname
            if tag == "svg" and el is not root:
                try:
                    vb2 = [float(v) for v in el.get("viewBox").split()]
                    scale *= float(el.get("width")) / vb2[2]
                except (TypeError, ValueError, AttributeError, ZeroDivisionError):
                    pass
            scale *= tr_scale(el.get("transform"))
            raw = el.get("font-size")
            if raw is None:
                m = re.search(r"font-size:\s*([\d.]+)", el.get("style") or "")
                raw = m.group(1) if m else None
            if raw is not None:
                m = re.match(r"([\d.]+)", str(raw))
                if m:
                    size = float(m.group(1))
            if tag in ("text", "tspan") and size and (el.text or "").strip():
                out.append((size * scale, (el.text or "").strip()[:28]))
        for kid in el:
            walk(kid, scale, size)

    walk(root, mm(root.get("width")) / vb[2] / MM_PER_PT, None)
    return out


def report():
    rows = []
    for path in sorted(glob.glob(os.path.join(DIR, "SVG", "*.svg"))) + \
                sorted(glob.glob(os.path.join(DIR, "SVG", "paineis_individuais", "*.svg"))):
        root = etree.parse(path).getroot()
        w = mm(root.get("width")); h = mm(root.get("height"))
        fams = set(re.findall(r"font-family[=:]\s*['\"]?([^;'\"]+)", open(path, encoding="utf-8").read()))
        sizes = font_sizes(path)
        lo = min(sizes)[0] if sizes else None
        rows.append((os.path.relpath(path, DIR), "%.1f x %.1f" % (w, h),
                     "outlined" if not sizes else "%.1f pt" % lo,
                     ", ".join(sorted(f.strip() for f in fams)) or "outlined",
                     ("" if w <= MAX_MM + .5 else "WIDTH ") +
                     ("" if not sizes or lo >= MIN_PT else "TYPE")))
    print("%-42s %-14s %-10s %-34s %s" % ("vector master", "mm", "min type", "fonts", "flag"))
    for r in rows:
        print("%-42s %-14s %-10s %-34s %s" % r)

    print()
    print("%-42s %-14s %-9s %-10s %s" % ("raster", "px", "dpi", "mm", "compression"))
    for path in sorted(glob.glob(os.path.join(DIR, "TIFF", "*.tif"))) + \
                sorted(glob.glob(os.path.join(DIR, "TIFF", "paineis_individuais", "*.tif"))):
        im = Image.open(path)
        d = im.info.get("dpi", (0, 0))
        print("%-42s %-14s %-9s %-10s %s %s" % (
            os.path.relpath(path, DIR), "%d x %d" % im.size, "%.0f" % d[0],
            "%.1f x %.1f" % (im.size[0] / d[0] * 25.4, im.size[1] / d[1] * 25.4),
            im.info.get("compression"), im.mode))


if __name__ == "__main__":
    report()
