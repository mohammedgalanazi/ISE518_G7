"""Build the Word version of the final report from the LaTeX source.

Usage (from report/, after compiling the LaTeX once so the .aux file exists):
    python make_docx.py ISE518_G7_Final_Report.aux
Needs pandoc (pip install pypandoc_binary). Citations, figure and table numbers are taken from the
LaTeX .aux file so the Word file uses the same numbering as the PDF; the TikZ P-diagram is replaced by
figures/pdiagram.png.
"""
import re
import subprocess
import sys

import pypandoc

aux = open(sys.argv[1] if len(sys.argv) > 1 else "ISE518_G7_Final_Report.aux").read()
labels = dict(re.findall(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", aux))
cites = dict(re.findall(r"\\bibcite\{([^}]*)\}\{([^}]*)\}", aux))
s = open("ISE518_G7_Final_Report.tex").read()

# Simple title block (the IEEE author blocks are not understood by pandoc)
s = re.sub(r"\\title\{.*?\}\s*\n\s*\n\\author\{.*?\}\}\s*\n", r"""\\title{Predictive Maintenance for Aircraft Engines: Remaining Useful Life Prediction from Multivariate Sensor Data}
\\subtitle{Final Project Report}
\\author{Mohammed Alanazi (G202613400) \\and Fahad Rajhi (G202613320)}
\\date{ISE 518: Data Analytics for Reliability and Maintenance, Group 7. Instructor: Dr. Alaa Khamis. KFUPM, Fall 2026}
""", s, flags=re.S)

# P-diagram as an image; resolve citations and cross-references to numbers
s = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", r"\\includegraphics[width=\\textwidth]{pdiagram.png}", s, flags=re.S)
s = re.sub(r"\\cite\{([^}]*)\}", lambda m: "[" + ", ".join(cites[k.strip()] for k in m.group(1).split(",")) + "]", s)
s = re.sub(r"\\ref\{([^}]*)\}", lambda m: labels[m.group(1)], s)


def number_caption(m):
    # Prefix each caption with its number, since Word does not number pandoc captions.
    body = m.group(0)
    lab = re.search(r"\\label\{([^}]*)\}", body)
    if lab:
        prefix = ("Fig. " if lab.group(1).startswith("fig") else "Table ") + labels[lab.group(1)] + ". "
        body = body.replace(r"\caption{", r"\caption{" + prefix, 1)
    return body


s = re.sub(r"\\begin\{(figure\*?|table)\}.*?\\end\{\1\}", number_caption, s, flags=re.S)
s = s.replace(r"\graphicspath{{figures/}}", "")
s = re.sub(r"\\includegraphics(\[[^]]*\])?\{([^}]*)\}", lambda m: r"\includegraphics" + (m.group(1) or "") + "{figures/" + m.group(2) + "}", s)

# Bibliography as plain numbered paragraphs
items = re.findall(r"\\bibitem\{[^}]*\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\})", s, re.S)
refs = "\\section*{References}\n\n" + "\n\n".join(f"[{i + 1}] {t.strip()}" for i, t in enumerate(items)) + "\n"
s = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", lambda m: refs, s, flags=re.S)

open("_for_docx.tex", "w").write(s)
subprocess.run([pypandoc.get_pandoc_path(), "_for_docx.tex", "-f", "latex", "-t", "docx", "--resource-path=.",
                "-o", "ISE518_G7_Final_Report.docx"], check=True)
print("Wrote ISE518_G7_Final_Report.docx")
