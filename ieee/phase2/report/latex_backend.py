"""LaTeX backend for the Phase-2 report.

Emits the same document as the .docx builder by exposing an identical helper
API, so sections.py is reused verbatim. Produced because:

  * a real \\tableofcontents / \\listoftables / \\listoffigures populates on the
    second LaTeX pass, instead of a Word field a reader must refresh manually;
  * every character is mapped explicitly, so nothing renders as a box;
  * it needs no Office automation (this machine's C: drive is full, which makes
    Word's PDF export hang).
"""

import os
import re

# Unicode -> LaTeX. Anything not listed and non-ASCII is reported by audit().
UNI = {
    "—": "---", "–": "--", "·": "\\textperiodcentered{}", "…": "\\ldots{}",
    "“": "``", "”": "''", "‘": "`", "’": "'",
    "§": "\\S{}", "±": "$\\pm$", "×": "$\\times$", "−": "$-$",
    "≤": "$\\leq$", "≥": "$\\geq$", "≈": "$\\approx$", "≠": "$\\neq$",
    "∈": "$\\in$", "⊆": "$\\subseteq$", "∪": "$\\cup$", "∩": "$\\cap$",
    "∏": "$\\prod$", "Σ": "$\\Sigma$", "∅": "$\\emptyset$", "∞": "$\\infty$",
    "→": "$\\rightarrow$", "←": "$\\leftarrow$", "↦": "$\\mapsto$",
    "∀": "$\\forall$", "∃": "$\\exists$", "∧": "$\\wedge$", "∨": "$\\vee$",
    "¬": "$\\neg$", "⟨": "$\\langle$", "⟩": "$\\rangle$", "□": "$\\square$",
    "α": "$\\alpha$", "β": "$\\beta$", "γ": "$\\gamma$", "δ": "$\\delta$",
    "ε": "$\\varepsilon$", "θ": "$\\theta$", "μ": "$\\mu$", "ρ": "$\\rho$",
    "σ": "$\\sigma$", "τ": "$\\tau$", "Δ": "$\\Delta$", "Θ": "$\\Theta$",
    "è": "\\`e", "é": "\\'e", "ï": '\\"i', "ö": '\\"o', "č": "\\v{c}",
    "ć": "\\'c", "ˇ": "", "\u0304": "", "\u0332": "",
    "₀": "$_0$", "₁": "$_1$", "₂": "$_2$", "ᵢ": "$_i$",
    "⁻": "$^-$", "⁷": "$^7$", "⪰": "$\\succeq$", "⪯": "$\\preceq$",
    "⋃": "$\\bigcup$", "∎": "$\\blacksquare$",
}
SPECIAL = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
           "^": r"\textasciicircum{}", "\\": r"\textbackslash{}"}

_unmapped = set()


def tex(s):
    """Escape a prose string for LaTeX."""
    s = str(s)
    out = []
    for ch in s:
        if ch in SPECIAL:
            out.append(SPECIAL[ch])
        elif ch in UNI:
            out.append(UNI[ch])
        elif ord(ch) > 127:
            _unmapped.add(ch)
            out.append("?")
        else:
            out.append(ch)
    t = "".join(out)
    # collapse adjacent inline-math so "$\leq$$\tau$" reads as one group
    return t.replace("$$", "")


def verb(s):
    """Escape for a verbatim-ish listing (keeps source fidelity)."""
    return s


def audit():
    return sorted(_unmapped)


class LatexDoc:
    """Mimics the python-docx Document API surface that sections.py uses."""

    def __init__(self):
        self.body = []

    # -- docx-compatible surface -------------------------------------------
    def add_heading(self, text, level=1):
        cmd = {1: "chapterlike", 2: "section", 3: "subsection"}.get(level, "subsection")
        if cmd == "chapterlike":
            self.body.append("\n\\clearpage\n\\section{%s}\n" % tex(text))
        else:
            self.body.append("\n\\%s{%s}\n" % (cmd, tex(text)))

    def add_paragraph(self, text="", style=None):
        if style == "List Bullet":
            self.body.append("\\begin{itemize}\\item %s\\end{itemize}\n" % tex(text))
        else:
            self.body.append("\n%s\n" % tex(text))
        return self

    def add_page_break(self):
        self.body.append("\n\\clearpage\n")

    # -- emit ---------------------------------------------------------------
    def render(self):
        return "".join(self.body)


def make_helpers(doc, figdir):
    """Return the H dict sections.py expects, backed by LaTeX emission."""

    def para(text="", align=None, bold=False, italic=False, size=None,
             after=6, before=0):
        t = tex(text)
        if bold:
            t = "\\textbf{%s}" % t
        if italic:
            t = "\\emph{%s}" % t
        if align is not None:
            t = "\\begin{center}%s\\end{center}" % t
        doc.body.append("\n%s\n" % t)

    def bullets(items):
        doc.body.append("\\begin{itemize}\\setlength{\\itemsep}{2pt}\n")
        for it in items:
            doc.body.append("  \\item %s\n" % tex(it))
        doc.body.append("\\end{itemize}\n")

    def table(headers, rows, widths=None):
        n = len(headers)
        # proportional widths so wide prose tables wrap instead of overflowing
        if n <= 2:
            spec = "p{0.32\\linewidth}p{0.60\\linewidth}"
        elif n == 3:
            spec = "p{0.20\\linewidth}p{0.36\\linewidth}p{0.36\\linewidth}"
        elif n == 4:
            spec = "p{0.20\\linewidth}p{0.24\\linewidth}p{0.24\\linewidth}p{0.24\\linewidth}"
        else:
            w = round(0.92 / n, 3)
            spec = ("p{%s\\linewidth}" % w) * n
        doc.body.append("\n\\begin{longtable}{%s}\n\\toprule\n" % spec)
        doc.body.append(" & ".join("\\textbf{%s}" % tex(h) for h in headers) + " \\\\\n")
        doc.body.append("\\midrule\n\\endhead\n")
        for r in rows:
            doc.body.append(" & ".join(tex(c) for c in r) + " \\\\\n")
        doc.body.append("\\bottomrule\n\\end{longtable}\n")

    def tcaption(text):
        doc.body.append("\n\\begin{center}\\footnotesize\\emph{%s}\\end{center}\n"
                        % tex(text))
        # register in the List of Tables
        doc.body.append("\\addcontentsline{lot}{table}{%s}\n" % tex(text[:110]))

    def figure(path, caption_text, width=6.2):
        rel = path.replace("\\", "/")
        doc.body.append(
            "\n\\begin{figure}[H]\\centering\n"
            "\\includegraphics[width=0.92\\linewidth]{%s}\n"
            "\\caption{%s}\n\\end{figure}\n" % (rel, tex(caption_text)))

    CODE_ESC = {"\\": "\\textbackslash{}", "{": "\\{", "}": "\\}", "$": "\\$",
                "&": "\\&", "#": "\\#", "%": "\\%", "_": "\\_",
                "^": "\\textasciicircum{}", "~": "\\textasciitilde{}"}

    def code(text, size=8):
        # Not verbatim: the installed monospace fonts (Consolas, Courier New,
        # Lucida Console) have no glyph for the Lean operators, so verbatim
        # drops them silently. Rendering escaped monospace lets the math font
        # supply those symbols while keeping alignment and source fidelity.
        doc.body.append("\n\\begingroup\\codefont\\setlength{\\parskip}{0pt}"
                        "\\setlength{\\baselineskip}{9.5pt}\n")
        for line in text.replace("\r\n", "\n").replace("\t", "    ").rstrip("\n").split("\n"):
            out = []
            for ch in line:
                if ch in CODE_ESC:
                    out.append(CODE_ESC[ch])
                elif ch == " ":
                    out.append("~")
                elif ch in UNI:
                    out.append(UNI[ch])
                elif ord(ch) > 127:
                    _unmapped.add(ch)
                    out.append("?")
                else:
                    out.append(ch)
            # \mbox{} anchors the line: TeX discards glue (including ~) at the
            # start of a line, which would silently eat code indentation.
            doc.body.append("\\noindent\\mbox{}" + ("".join(out) or "~") + "\\\\\n")
        doc.body.append("\\endgroup\n\\vspace{4pt}\n")

    def algo(title, lines):
        doc.body.append("\n\\vspace{4pt}\\noindent\\textbf{%s}\n" % tex(title))
        code("\n".join(lines))

    def proof(head, statement, steps):
        doc.body.append("\n\\vspace{6pt}\\noindent\\textbf{%s}\\quad \\emph{%s}\n"
                        % (tex(head), tex(statement)))
        doc.body.append("\n\\noindent\\textit{Proof.}\n\\begin{enumerate}"
                        "\\setlength{\\itemsep}{2pt}\n")
        for s in steps:
            doc.body.append("  \\item %s\n" % tex(s))
        doc.body.append("\\end{enumerate}\n\\noindent\\hfill$\\square$\n\\vspace{4pt}\n")

    return {"doc": doc, "para": para, "table": table, "tcaption": tcaption,
            "bullets": bullets, "figure": figure, "code": code, "algo": algo,
            "proof": proof}


# Compiled with XeLaTeX: native Unicode, so verbatim source listings keep
# fidelity with the real .lean / .py files. Uses only packages present in this
# TinyTeX install (tlmgr cannot add more without `update --self`, which is
# forbidden here because it deletes bin/).
PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\usepackage[margin=1in]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{float}
\usepackage{amsmath,amssymb}
\usepackage{verbatim}
\usepackage{xcolor}
\usepackage[hidelinks]{hyperref}

\setmainfont{Times New Roman}
\newfontfamily\codefont{Consolas}[Scale=0.72]
\definecolor{navy}{HTML}{0F2447}

\makeatletter
\renewcommand{\section}{\@startsection{section}{1}{0pt}
  {12pt plus 3pt minus 2pt}{6pt}{\normalfont\Large\bfseries\color{navy}}}
\renewcommand{\subsection}{\@startsection{subsection}{2}{0pt}
  {10pt plus 2pt minus 2pt}{4pt}{\normalfont\large\bfseries\color{navy}}}
\makeatother

\pagestyle{plain}
\setlength{\parskip}{5pt}\setlength{\parindent}{0pt}
\setcounter{tocdepth}{2}\setcounter{secnumdepth}{0}
\begin{document}
"""
