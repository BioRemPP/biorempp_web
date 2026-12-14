"""One-off renumbering so the new Leite et al. reference follows NAR's
"sequential number in order of appearance" rule.

The new reference was appended as 84 but is first cited before the current
81-83, so: Leite -> 81, old 81 -> 82, old 82 -> 83, old 83 -> 84, and the
Leite entry is moved to the head of that group in the reference list.
Changed numbers are coloured red (marked copy). Run once.

Usage: uv run --no-project --with lxml tools/renumber_refs_P0_1.py IN.docx OUT.docx
"""
import re
import shutil
import sys
import tempfile
import zipfile

from lxml import etree

sys.path.insert(0, "tools")
from docx_redline import make_run, q  # noqa: E402

MAP = {"81": "82", "82": "83", "83": "84", "84": "81"}


def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def main():
    src, dst = sys.argv[1:3]
    with zipfile.ZipFile(src) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        paras = [p for p in root.iter(q("p"))]
        ref_start = next(i for i, p in enumerate(paras) if ptext(p).strip().startswith("1. Bala"))

        # 1. in-text citations, body only
        changed = 0
        for p in paras[:ref_start]:
            for run in list(p.findall(q("r"))):
                ts = run.findall(q("t"))
                if len(ts) != 1:
                    continue
                text = ts[0].text or ""
                if not re.search(r"\[8[1-4]\]", text):
                    continue
                parent, idx = run.getparent(), None
                idx = parent.index(run)
                pieces, pos = [], 0
                for m in re.finditer(r"\[(8[1-4])\]", text):
                    pieces.append((text[pos:m.start(1)], False))
                    pieces.append((MAP[m.group(1)], True))
                    pos = m.end(1)
                    changed += 1
                pieces.append((text[pos:], False))
                parent.remove(run)
                for off, (txt, red) in enumerate(x for x in pieces if x[0]):
                    parent.insert(idx + off, make_run(run, txt, red))
        print(f"in-text citations renumbered: {changed}")

        # 2. reference list labels
        entries = {}
        for p in paras[ref_start:]:
            m = re.match(r"(8[1-4])\.\s", ptext(p).strip())
            if m:
                entries[m.group(1)] = p
        assert set(entries) == set(MAP), f"found entries {sorted(entries)}"
        for old, p in entries.items():
            run = p.findall(q("r"))[0]
            ts = run.findall(q("t"))
            assert len(ts) == 1 and ts[0].text.startswith(old + "."), ts[0].text[:20]
            rest = ts[0].text[len(old):]
            parent = run.getparent()
            idx = parent.index(run)
            parent.remove(run)
            parent.insert(idx, make_run(run, MAP[old], True))
            parent.insert(idx + 1, make_run(run, rest, False))
            print(f"  reference {old} -> {MAP[old]}")

        # 3. move the Leite entry (now 81) to the head of the group
        leite, first = entries["84"], entries["81"]
        leite.getparent().remove(leite)
        first.getparent().insert(first.getparent().index(first), leite)
        print("  Leite entry moved before old reference 81")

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
