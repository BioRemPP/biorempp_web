"""Replace a stretch of text inside one paragraph, even when it spans runs.

Word splits a sentence across many runs, so a plain per-run find/replace cannot
touch it. This joins the paragraph's text, locates the target, then rebuilds
only the runs it overlaps: text outside the match keeps its original runs and
formatting, and the replacement goes in as a red (FF0000) run.

In `new`, text wrapped in _underscores_ becomes italic (species names), while
asterisks are left alone, since they mark significance thresholds.

Reads a JSON spec:
[{"anchor": "paragraph prefix", "old": "exact text to replace", "new": "..."}]

Usage: uv run --no-project --with lxml tools/docx_replace_text.py IN.docx OUT.docx spec.json
"""
import json
import re
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy

from lxml import etree

sys.path.insert(0, "tools")
from docx_redline import make_run, q  # noqa: E402


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def make_runs(template_run, text, red):
    """Expand `text` into runs, turning _underscored_ spans into italics."""
    if not red:
        return [make_run(template_run, text, False)]
    out = []
    for chunk in re.split(r"(_[^_]+_)", text):
        if not chunk:
            continue
        italic = chunk.startswith("_") and chunk.endswith("_") and len(chunk) > 2
        r = make_run(template_run, chunk[1:-1] if italic else chunk, True)
        rpr = r.find(q("rPr"))
        if rpr is None:
            rpr = etree.Element(q("rPr"))
            r.insert(0, rpr)
        for tag in ("i", "iCs"):
            for e in rpr.findall(q(tag)):
                rpr.remove(e)
        if italic:
            rpr.insert(0, etree.Element(q("i")))
        out.append(r)
    return out


def replace_in_paragraph(p, old, new):
    """Swap `old` for `new` inside paragraph `p`, colouring `new` red."""
    runs = [r for r in p.iter(q("r")) if len(r.findall(q("t"))) == 1]
    spans, pos = [], 0
    for r in runs:
        text = r.findall(q("t"))[0].text or ""
        spans.append((pos, pos + len(text), r, text))
        pos += len(text)
    joined = "".join(s[3] for s in spans)
    start = joined.find(old)
    if start < 0 or joined.find(old, start + 1) >= 0:
        raise SystemExit(f"target not found exactly once: {old[:60]!r}")
    end = start + len(old)

    touched = [s for s in spans if s[1] > start and s[0] < end]
    first, last = touched[0], touched[-1]
    parent = first[2].getparent()
    idx = parent.index(first[2])

    head = first[3][: start - first[0]]
    tail = last[3][end - last[0]:]
    for _, _, run, _ in touched:
        run.getparent().remove(run)
    pieces = [(head, False), (new, True), (tail, False)]
    off = 0
    for txt, red in (x for x in pieces if x[0]):
        for r in make_runs(first[2], txt, red):
            parent.insert(idx + off, r)
            off += 1


def main():
    src, dst, spec_path = sys.argv[1:4]
    spec = json.loads(open(spec_path, encoding="utf8").read())
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        for item in spec:
            hits = [p for p in root.iter(q("p")) if ptext(p).strip().startswith(item["anchor"])]
            if len(hits) != 1:
                raise SystemExit(f"anchor matched {len(hits)} paragraphs")
            replace_in_paragraph(hits[0], item["old"], item["new"])
            print(f"replaced in {item['anchor'][:40]!r}: {item['old'][:50]!r}")
        out = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
            for entry in zin.infolist():
                data = out if entry.filename == "word/document.xml" else zin.read(entry)
                zout.writestr(entry, data)
    shutil.move(tmp.name, dst)


if __name__ == "__main__":
    main()
