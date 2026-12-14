"""Minimal SVG writer shared by the Figure 1 panel builders.

Text is measured against the real Arial outlines, so a builder can check that a
label fits its box instead of discovering the overflow in the rendered figure.
"""
import base64
import os
import re

from PIL import ImageFont

FONTS = {
    (False, False): "C:/Windows/Fonts/arial.ttf",
    (True, False): "C:/Windows/Fonts/arialbd.ttf",
    (False, True): "C:/Windows/Fonts/ariali.ttf",
    (True, True): "C:/Windows/Fonts/arialbi.ttf",
}
_cache = {}


def measure(text, size, bold=False, italic=False):
    key = (bold, italic)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTS[key], 100)
    return _cache[key].getlength(text) * size / 100.0


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class Canvas:
    """Collects SVG fragments in one coordinate system."""

    def __init__(self, width, height, background=None):
        self.w, self.h = float(width), float(height)
        self.parts = []
        if background:
            self.rect(0, 0, self.w, self.h, fill=background)

    # ---- primitives -----------------------------------------------------
    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1.0, rx=0, dash=None,
             opacity=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        if opacity is not None:
            extra += f' opacity="{opacity}"'
        self.parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=1.0):
        self.parts.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, stroke="#000", sw=1.0, dash=None, cap="butt"):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"{extra}/>')

    def path(self, d, fill="none", stroke="none", sw=1.0, cap="round", join="round"):
        self.parts.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{join}"/>')

    def poly(self, pts, fill="none", stroke="none", sw=1.0):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.parts.append(
            f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=12, bold=False, italic=False, fill="#000",
             anchor="start", opacity=None):
        style = ' font-weight="bold"' if bold else ' font-weight="normal"'
        style += ' font-style="italic"' if italic else ' font-style="normal"'
        if opacity is not None:
            style += f' opacity="{opacity}"'
        self.parts.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" fill="{fill}" text-anchor="{anchor}"{style}>'
            f'{esc(s)}</text>')

    def vtext(self, x, y, s, size=12, bold=False, fill="#000", anchor="middle"):
        style = ' font-weight="bold"' if bold else ' font-weight="normal"'
        self.parts.append(
            f'<text x="{x:.2f}" y="{y:.2f}" transform="rotate(-90 {x:.2f} {y:.2f})" '
            f'font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{style}>{esc(s)}</text>')

    def group(self, fragment):
        self.parts.append(fragment)

    # ---- embedding ------------------------------------------------------
    def image(self, path, x, y, w, h):
        """Embed a raster as a data URI, so the SVG is self-contained."""
        ext = os.path.splitext(path)[1].lstrip(".").lower()
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
        data = base64.b64encode(open(path, "rb").read()).decode("ascii")
        self.parts.append(
            f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="xMidYMid meet" href="data:{mime};base64,{data}"/>')

    def nested_svg(self, svg_text, x, y, w, h, prefix, font_family=None):
        """Place another SVG document as a nested <svg>, with its ids namespaced.

        Ids are document-global in SVG, so two source files can collide on a
        clip-path or filter id. Every id is rewritten with `prefix`, together
        with the url(#...) and href="#..." references that point at it.
        """
        body = re.sub(r"<\?xml[^>]*\?>", "", svg_text)
        body = re.sub(r"<!DOCTYPE[^>]*>", "", body, flags=re.S)
        body = body.strip()

        ids = set(re.findall(r'\bid="([^"]+)"', body))
        for i in sorted(ids, key=len, reverse=True):
            new = f"{prefix}{i}"
            body = body.replace(f'id="{i}"', f'id="{new}"')
            # References come in several spellings, and Plotly writes the
            # quoted form url('#id') inside style attributes; missing one
            # leaves a dangling reference that renders as blank fill.
            body = re.sub(r"url\((['\"]?)#" + re.escape(i) + r"\1\)",
                          lambda m: f"url({m.group(1)}#{new}{m.group(1)})", body)
            body = re.sub(r'((?:xlink:)?href=")#' + re.escape(i) + r'"',
                          lambda m: f'{m.group(1)}#{new}"', body)

        m = re.match(r"<svg\b([^>]*)>", body, flags=re.S)
        attrs = m.group(1)
        inner = body[m.end():]
        inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)

        vb = re.search(r'viewBox="([^"]+)"', attrs)
        if vb:
            view = f' viewBox="{vb.group(1)}"'
        else:
            ws = re.search(r'\bwidth="([\d.]+)', attrs)
            hs = re.search(r'\bheight="([\d.]+)', attrs)
            view = f' viewBox="0 0 {ws.group(1)} {hs.group(1)}"'
        ff = f' font-family="{font_family}"' if font_family else ""
        self.parts.append(
            f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"{view} '
            f'preserveAspectRatio="xMidYMid meet"{ff}>{inner}</svg>')

    # ---- output ---------------------------------------------------------
    def render(self, mm_w=None, mm_h=None):
        size = (f'width="{mm_w}mm" height="{mm_h}mm"'
                if mm_w else f'width="{self.w:g}" height="{self.h:g}"')
        return ('<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" '
                f'{size} viewBox="0 0 {self.w:g} {self.h:g}">\n'
                + "\n".join(self.parts) + "\n</svg>\n")

    def save(self, path, mm_w=None, mm_h=None):
        open(path, "w", encoding="utf8").write(self.render(mm_w, mm_h))
        return path


def fit_check(items, label="layout"):
    """items: (name, width, limit). Raises on the first overflow."""
    bad = [(n, w, l) for n, w, l in items if w > l]
    if bad:
        msg = "; ".join(f"{n!r}: {w:.1f} > {l:.1f}" for n, w, l in bad)
        raise SystemExit(f"{label} overflow -> {msg}")
