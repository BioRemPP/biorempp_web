"""Delete a run of consecutive paragraphs, from one prefix up to another.

Usage:
  uv run --no-project --with lxml tools/docx_drop_block.py IN.docx OUT.docx \
      "First paragraph prefix" "Stop-before paragraph prefix"

The paragraph matching the first prefix is removed, and so is everything up to
(but not including) the paragraph matching the stop prefix. Prints what it
removed so the deletion can be checked before publishing.
"""
import shutil
import sys
import tempfile
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def q(tag):
    return f"{{{W}}}{tag}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def main():
    src, dst, start_prefix, stop_prefix = sys.argv[1:5]
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        paras = [p for p in root.iter(q("p"))]
        starts = [i for i, p in enumerate(paras) if ptext(p).strip().startswith(start_prefix)]
        stops = [i for i, p in enumerate(paras) if ptext(p).strip().startswith(stop_prefix)]
        if len(starts) != 1:
            raise SystemExit(f"start prefix matched {len(starts)} paragraphs")
        stop = next((i for i in stops if i > starts[0]), None)
        if stop is None:
            raise SystemExit("stop prefix not found after start")
        for p in paras[starts[0]:stop]:
            print("removed:", ptext(p)[:80])
            p.getparent().remove(p)
        print(f"{stop - starts[0]} paragraph(s) removed")
        out = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
        tmp.close()
        with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = out if item.filename == "word/document.xml" else zin.read(item)
                zout.writestr(item, data)
    shutil.move(tmp.name, dst)


if __name__ == "__main__":
    main()
