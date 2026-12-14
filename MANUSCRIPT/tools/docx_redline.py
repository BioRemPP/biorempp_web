"""Red-font (RGB 255,0,0) find/replace inside a .docx, NAR R2 convention.

Only the replacement text is coloured red; the rest of the run keeps its
original formatting. All other parts of the package are copied byte-for-byte.

Usage:
    uv run --with lxml tools/docx_redline.py IN.docx OUT.docx PATTERN REPL [PATTERN REPL ...]

PATTERN is a Python regex matched within a single <w:t>; group 1 (if present)
is the only part replaced and coloured red, the rest of the match is kept.
"""
import re
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def q(tag):
    return f"{{{W}}}{tag}"


def make_run(template_run, text, red):
    r = etree.Element(q("r"), nsmap=template_run.nsmap)
    for k, v in template_run.attrib.items():
        r.set(k, v)
    rpr = template_run.find(q("rPr"))
    rpr = deepcopy(rpr) if rpr is not None else None
    if red:
        if rpr is None:
            rpr = etree.Element(q("rPr"))
        for c in rpr.findall(q("color")):
            rpr.remove(c)
        color = etree.Element(q("color"))
        color.set(q("val"), "FF0000")
        # schema order: color comes after most toggles; appending is accepted by Word
        rpr.append(color)
    if rpr is not None:
        r.append(rpr)
    t = etree.SubElement(r, q("t"))
    t.text = text
    t.set(XML_SPACE, "preserve")
    return r


def redline(xml_bytes, rules):
    root = etree.fromstring(xml_bytes)
    hits = []
    for run in list(root.iter(q("r"))):
        ts = run.findall(q("t"))
        if len(ts) != 1:
            continue
        text = ts[0].text or ""
        pieces, pos, changed = [], 0, False
        matches = sorted(
            ((m, repl) for pat, repl in rules for m in re.finditer(pat, text)),
            key=lambda mr: mr[0].start(),
        )
        for m, pat_repl in matches:
            s, e = (m.start(1), m.end(1)) if m.groups() else (m.start(), m.end())
            if s < pos:
                continue
            pieces.append((text[pos:s], False))
            pieces.append((pat_repl, True))
            hits.append((m.group(0), text[max(0, s - 60): e + 40]))
            pos, changed = e, True
        if not changed:
            continue
        pieces.append((text[pos:], False))
        parent = run.getparent()
        idx = parent.index(run)
        parent.remove(run)
        for i, (txt, red) in enumerate(p for p in pieces if p[0]):
            parent.insert(idx + i, make_run(run, txt, red))
    out = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    return out, hits


def main():
    src, dst, *args = sys.argv[1:]
    rules = list(zip(args[0::2], args[1::2]))
    with zipfile.ZipFile(src) as zin:
        new_xml, hits = redline(zin.read("word/document.xml"), rules)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w") as zout:
            for item in zin.infolist():
                data = new_xml if item.filename == "word/document.xml" else zin.read(item)
                zout.writestr(item, data)
    shutil.move(tmp.name, dst)
    for h, ctx in hits:
        print(f"[{h}] ...{ctx}...")
    print(f"{len(hits)} replacement(s)")


if __name__ == "__main__":
    main()
