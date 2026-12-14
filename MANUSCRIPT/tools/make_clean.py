"""Generate the NAR clean copy from the marked copy.

Two jobs:
  1. turn every red (FF0000) run colour into automatic;
  2. drop the revision comments, which exist only to brief the supervisor and
     must not travel to the journal: the comment ranges and references come out
     of the document body, and word/comments.xml, its relationship and its
     content-type override come out of the package.

Usage: python tools/make_clean.py manuscript/R2_marked.docx manuscript/R2_clean.docx
Only standard library; touches document, headers, footers, footnotes, endnotes.
"""
import re
import sys
import zipfile

PARTS = re.compile(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")
RED = re.compile(r'<w:color w:val="FF0000"(?: [^/]*)?/>')
RANGE = re.compile(r"<w:commentRange(?:Start|End) [^>]*/>")
REF_RUN = re.compile(r"<w:r>\s*<w:commentReference [^>]*/>\s*</w:r>")
BARE_REF = re.compile(r"<w:commentReference [^>]*/>")
REL = re.compile(r'<Relationship [^>]*Target="comments\.xml"[^>]*/>')
OVERRIDE = re.compile(r'<Override PartName="/word/comments\.xml"[^>]*/>')


def main(src, dst):
    red = ranges = refs = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for item in zin.infolist():
            if item.filename == "word/comments.xml":
                continue
            data = zin.read(item)
            if PARTS.match(item.filename):
                text = data.decode("utf8")
                text, k = RED.subn("", text)
                red += k
                text, k = RANGE.subn("", text)
                ranges += k
                text, k = REF_RUN.subn("", text)
                refs += k
                text = BARE_REF.sub("", text)
                data = text.encode("utf8")
            elif item.filename == "word/_rels/document.xml.rels":
                data = REL.sub("", data.decode("utf8")).encode("utf8")
            elif item.filename == "[Content_Types].xml":
                data = OVERRIDE.sub("", data.decode("utf8")).encode("utf8")
            zout.writestr(item, data)
    print(
        f"{red} red colour mark(s), {ranges} comment range(s), "
        f"{refs} comment reference(s) removed -> {dst}"
    )


if __name__ == "__main__":
    main(*sys.argv[1:3])
