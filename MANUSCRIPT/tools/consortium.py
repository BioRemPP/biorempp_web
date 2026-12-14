"""The consortium colour code, shared by every figure.

Single source of truth on purpose: these constants used to be copied into each
make_figure*.py, and the copies drifted - one of them labelled the polyaromatic
consortium "Aromatic", which is also the name of a compound class in figures 1
and 3, so the same word meant two different things in one figure.

Consortium membership follows the three annotation files in
``MANUSCRIPT/ISOLATES_GENOMES/``: ``aliphatic_consortium.txt``,
``polyaromatic_consortium.txt`` and ``negative_control_consortium.txt``.
"""

import re

SAMPLES = {"BD2", "BD54", "BD117", "BD120", "BD127", "BD147", "BD161", "E7"}

CONSORTIUM = {
    "BD127": "aliphatic", "E7": "aliphatic",
    "BD120": "polyaromatic", "BD54": "polyaromatic",
    "BD117": "both",
    "BD2": "control", "BD161": "control", "BD147": "control",
}

GROUP_COLOUR = {
    "aliphatic": "#1F6FB2",
    "polyaromatic": "#C8461E",
    "both": "#7A4FA3",
    "control": "#5B6670",
}

LEGEND = [
    ("aliphatic", "Aliphatic consortium"),
    ("polyaromatic", "Polyaromatic consortium"),
    ("both", "Both consortia (BD117)"),
    ("control", "Non-degrading control"),
]

LEGEND_FS, SWATCH = 6.5, 6.0

# `style="` but not `font-style="` / `white-space="`
_HAS_STYLE = re.compile(r'(?<![\w-])style="')


def colour_samples(txt):
    """Tint every <text> whose content is exactly an isolate name, and bold it.

    Handles both spellings: the CSS `style="fill: rgb(...)"` that Plotly writes
    and the plain `fill="..."` attribute used by the panels drawn here.
    """
    def one(m):
        open_tag, body = m.group(1), m.group(2)
        name = re.sub(r"<[^>]+>", "", body).strip()
        if name not in SAMPLES:
            return m.group(0)
        colour = GROUP_COLOUR[CONSORTIUM[name]]
        if _HAS_STYLE.search(open_tag):
            tag = re.sub(r'fill: *rgb\([^)]*\)', 'fill: ' + colour, open_tag)
            if tag == open_tag:
                tag = _HAS_STYLE.sub('style="fill: %s;' % colour, open_tag)
            tag = _HAS_STYLE.sub('style="font-weight: bold;', tag)
        else:
            tag = re.sub(r'(?<![\w-])fill="[^"]*"', 'fill="%s"' % colour,
                         open_tag)
            if 'fill="%s"' % colour not in tag:
                tag += ' fill="%s"' % colour
            if "font-weight=" in tag:
                tag = re.sub(r'font-weight="[^"]*"', 'font-weight="bold"', tag)
            else:
                tag += ' font-weight="bold"'
        return "<text%s>%s</text>" % (tag, body)
    return re.sub(r"<text\b([^>]*)>(.*?)</text>", one, txt, flags=re.S)


def samples_in(txt):
    """Isolate names that appear as a whole label somewhere in an SVG."""
    found = set()
    for body in re.findall(r"<text\b[^>]*>(.*?)</text>", txt, re.S):
        s = re.sub(r"<[^>]+>", "", body).strip()
        if s in SAMPLES:
            found.add(s)
    return found


def legend_rows(measure, width, fs=LEGEND_FS, gap=18.0, pad=6.0):
    """Pack the key into as few rows as fit in `width`; never splits an entry."""
    rows, row, used = [], [], 0.0
    for key, lab in LEGEND:
        w = SWATCH + pad + measure(lab, fs, bold=True)
        step = w + (gap if row else 0.0)
        if row and used + step > width:
            rows.append(row)
            row, used = [], 0.0
            step = w
        row.append((key, lab, w))
        used += step
    if row:
        rows.append(row)
    return rows


def legend_height(measure, width, fs=LEGEND_FS, gap=18.0, pad=6.0,
                  line=None):
    line = line or fs * 1.9
    return len(legend_rows(measure, width, fs, gap, pad)) * line


def draw_legend(c, cy, measure, x0=None, width=None, fs=LEGEND_FS,
                gap=18.0, pad=6.0, line=None):
    """Draw the key centred on `cy` inside [x0, x0+width].

    `cy` is the centre of the whole block, so a key that wraps onto two rows
    stays centred on the same point as a one-row key.
    """
    if x0 is None:
        x0, width = 0.0, c.w
    line = line or fs * 1.9
    rows = legend_rows(measure, width, fs, gap, pad)
    y = cy - (len(rows) - 1) * line / 2.0
    for row in rows:
        span = sum(w for _k, _l, w in row) + gap * (len(row) - 1)
        x = x0 + (width - span) / 2.0
        for key, lab, w in row:
            c.rect(x, y - SWATCH / 2, SWATCH, SWATCH,
                   fill=GROUP_COLOUR[key], rx=1.5)
            c.text(x + SWATCH + pad, y + fs * 0.35, lab, fs, bold=True,
                   fill=GROUP_COLOUR[key])
            x += w + gap
        y += line
    return len(rows) * line
