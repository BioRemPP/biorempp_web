"""Write response_to_reviewers.docx from the LaTeX master.

The .tex is the single source. Pandoc cannot read the macros defined in its
preamble, so this first rewrites them into plain LaTeX -- reviewer comments
become quoted italic paragraphs, \\answer and \\changes become bold run-in
headings, \\TODO becomes a bold bracketed marker -- and then converts the
result. The intermediate file is thrown away.

Usage: python make_docx.py          (needs Docker; nothing is installed locally)
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "response_to_reviewers.tex")
FLAT = os.path.join(HERE, "_flat.tex")
OUT = "response_to_reviewers.docx"


def strip_preamble(tex):
    """Keep the document body; the preamble is macros pandoc cannot use."""
    body = tex.split("\\begin{document}", 1)[1].rsplit("\\end{document}", 1)[0]
    return body


def quoted(match):
    """refcomment -> a quote block whose paragraphs are italic."""
    inner = match.group(1).strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", inner) if p.strip()]
    return ("\\begin{quote}\n"
            + "\n\n".join("\\emph{" + p + "}" for p in paras)
            + "\n\\end{quote}\n")


def flatten(body):
    body = re.sub(r"\\begin\{refcomment\}(.*?)\\end\{refcomment\}", quoted, body, flags=re.S)
    body = re.sub(r"\\refitem\{(.*?)\}", r"\\subsection*{\1}", body, flags=re.S)
    body = body.replace("\\answer\n", "\\textbf{Answer.} ")
    body = body.replace("\\changes\n", "\\textbf{Changes in the manuscript.} ")
    body = re.sub(r"\\TODO\{(.*?)\}", r"\\textbf{[\1]}", body, flags=re.S)
    body = body.replace("\\sepline", "")
    body = body.replace("\\clearpage", "\\newpage")
    # the summary table: tabularx is not read by pandoc, plain tabular is
    body = body.replace("\\begin{tabularx}{\\linewidth}{@{}l X l@{}}",
                        "\\begin{tabular}{@{}lll@{}}")
    body = body.replace("\\end{tabularx}", "\\end{tabular}")
    body = re.sub(r"\\noindent\s*", "", body)
    body = re.sub(r"\\begin\{center\}|\\end\{center\}", "", body)
    body = re.sub(r"\{\\(Large|large)\\bfseries (.*?)\}", r"\\textbf{\2}", body)
    body = re.sub(r"\{\\(Large|large) (.*?)\}", r"\2", body)
    body = body.replace("\\textbf{Response to Reviewers}",
                        "\\section*{Response to Reviewers}")
    body = re.sub(r"\{\\itshape (.*?)\}", r"\\emph{\1}", body)
    # A LaTeX line break is a new paragraph in Word -- but not inside the
    # table, where \\ ends a row. Protect the table, convert the rest.
    head, _, rest = body.partition("\\begin{tabular}")
    table, _, tail = rest.partition("\\end{tabular}")
    brk = lambda t: re.sub(r"\\\\\s*(\[[\d.]+em\])?", "\n\n", t)
    body = brk(head) + "\\begin{tabular}" + table + "\\end{tabular}" + brk(tail)
    body = body.replace("\\bigskip", "").replace("\\medskip", "")
    body = body.replace("\\,", "\u2009").replace("\\ldots", "\u2026")
    body = body.replace("\\textdegree", "\u00b0")
    return body


def main():
    tex = open(SRC, encoding="utf8").read()
    open(FLAT, "w", encoding="utf8").write(flatten(strip_preamble(tex)))
    vol = HERE.replace("\\", "/")
    cmd = ["docker", "run", "--rm", "-v", vol + ":/data", "pandoc/core:latest",
           "-f", "latex", "-t", "docx", "--standalone",
           "-o", OUT, os.path.basename(FLAT)]
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    sys.stderr.write(r.stderr)
    if r.returncode:
        sys.exit(r.returncode)
    os.remove(FLAT)
    path = os.path.join(HERE, OUT)
    print(f"{OUT} written, {os.path.getsize(path)/1024:.0f} KB")


if __name__ == "__main__":
    main()
