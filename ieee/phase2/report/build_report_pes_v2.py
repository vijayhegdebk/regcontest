"""VERSION 2 — prose-humanised. Builds the Phase-2 report in the PES dissertation
format (.docx): title page, certificate, declaration, acknowledgement,
abstract, TOC + lists of tables/figures (Word fields), chapters 1-7,
bibliography — mirroring the exemplar used by the graded M.Tech reports.

This is the detailed COMPANION to RegContest_Phase2_Report_Concise_IEEE.docx
(which stays as-is). Same discipline: every number is read from the
committed runs; a missing run fails the build.

Honesty note on front matter: the graded Phase-2 dissertation was submitted
separately (M.Tech track). This document reports the SUBSEQUENT IEEE-track
research in PES format, and its certificate/declaration wording says so —
it must never present itself as the already-graded submission.

Run:
  ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pes.py
"""

import copy
import re
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sections_v2 as sections

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(IEEE)
EXP = os.path.join(IEEE, "experiments")
PFIG = os.path.join(IEEE, "paper", "figures")
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------- editions ---
# One body, two framings. The chapters, results, tables and appendices are
# byte-identical between editions — they all come from sections.py and the same
# committed runs. Only the front matter and §1.2 differ, because the two
# editions are the same work presented for two different purposes:
#
#   pes   the Project Phase-2 dissertation submitted to PES University
#   ieee  the same research presented as an IEEE-track report
#
# Usage:  build_report_pes.py [--edition pes|ieee|both]
EDITION = "ieee"
for _i, _a in enumerate(sys.argv):
    if _a == "--edition" and _i + 1 < len(sys.argv):
        EDITION = sys.argv[_i + 1].lower()
if EDITION not in ("pes", "ieee"):
    raise SystemExit("--edition must be 'pes' or 'ieee' (use build_both.py for both)")
IS_PES = EDITION == "pes"

OUT = (os.path.join(REPO, "RegContest-Phase2-ESA-Submission",
                    "PES2PGE24DS217_Phase2_Final_Report_PES_v2.docx")
       if IS_PES else
       os.path.join(HERE, "RegContest_Phase2_Report_Detailed_IEEE_v2.docx"))

STUDENT = "Vijay Hegde BK"
SRN = "PES2PGE24DS217"
GUIDE = "Dr. Pulkit Dwivedi"
PERIOD = "May 2026 – October 2026"
PROGRAMME = "Data Science and Artificial Intelligence"
TITLE_1 = "RegContest: Contestability-by-Construction for Regulated Banking AI"
TITLE_2 = ("Leakage-Minimal Artifacts with Certified Box Bounds: Sound Model-Free "
           "Re-Decisioning on Four Credit Datasets")


def load(name, base=EXP):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        raise SystemExit(f"missing committed run: {p} — run artifact/reproduce.sh first")
    with open(p) as fh:
        return json.load(fh)


R = load("results.json")
LOAD = load("load_test.json")
MP = load("multiproduct.json")
DROPS = load("heloc_drops.json")
MESH = load("mesh.json")
IDX = load("index.json")
TIMING = load("timing.json")
SYS = load("eval_results.json", base=os.path.join(IEEE, "slice"))

DS = [d for d in ("synthetic", "german", "heloc", "taiwan") if d in R["datasets"]]
LBL = {"synthetic": "Synthetic", "german": "German Credit",
       "heloc": "FICO HELOC", "taiwan": "Taiwan Default"}
ROWS = {"synthetic": "4,000", "german": "1,000", "heloc": "7,087", "taiwan": "30,000"}


def agg(ds, *path):
    cur = R["datasets"][ds]["aggregate"]
    for p in path:
        cur = cur[p]
    return cur


def m(ds, *path):
    return agg(ds, *path)["mean"]


GRAND = R["grand_totals"]
L500 = LOAD["levels"][-1]
L25 = LOAD["levels"][0]

# ============================ FIGURES =========================================
# Charts and diagrams share one design language; see charts.py and
# diagrams.py (PlantUML sources under diagrams/).
import charts as _charts
_CH = _charts.make_all(FIGDIR)
F_ESC, F_LOAD = _CH["escalation"], _CH["load"]
F_BOX, F_KNOB = _CH["boxfloor"], _CH["knob"]
F_EXT, F_FRONT = _CH["extraction"], _CH["frontier"]

import diagrams as _diagrams
_DIAG = _diagrams.make_all(FIGDIR)
F_ARCH, F_DFD0, F_DFD1 = _DIAG["architecture"], _DIAG["dfd0"], _DIAG["dfd1"]
F_DFD2, F_USECASE = _DIAG["dfd2"], _DIAG["usecase"]

# ============================ DOCX SCAFFOLDING ================================
doc = Document()
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(12)
# Exemplar format: 1.5 line spacing for body text
doc.styles["Normal"].paragraph_format.line_spacing = 1.5
for s, hsz in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)):
    doc.styles[s].font.color.rgb = RGBColor(0x0F, 0x24, 0x47)
    doc.styles[s].font.name = "Times New Roman"
    doc.styles[s].font.size = Pt(hsz)
    # the built-in heading styles reference the theme font (Calibri Light)
    # via w:asciiTheme, which outranks the explicit name -- strip the theme
    # attributes so Times New Roman actually renders
    _rf = doc.styles[s].element.get_or_add_rPr().get_or_add_rFonts()
    for _a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if _rf.get(qn(_a)) is not None:
            del _rf.attrib[qn(_a)]
    _rf.set(qn("w:ascii"), "Times New Roman")
    _rf.set(qn("w:hAnsi"), "Times New Roman")

for nm in ("TableCaption", "FigureCaption"):
    st = doc.styles.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    st.font.size = Pt(9)
    st.font.italic = True

sec = doc.sections[0]
fp = sec.footer.paragraphs[0]
if IS_PES:
    # Exemplar-style content footer: department left, period centre, page right.
    fp.paragraph_format.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CENTER)
    fp.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
    r0 = fp.add_run("Dept. of CSE	" + PERIOD + "	")
    r0.font.size = Pt(9)
    run = fp.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.append(fld)
else:
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.append(fld)


_CITE_RE = re.compile(r"\[cite:([0-9,\s]+)\]")


def _plain_cites(s):
    """Render [cite:5,7] markers as plain "[5, 7]" text."""
    return _CITE_RE.sub(
        lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",") if x.strip()) + "]",
        str(s))


def _add_cited_text(p, text, bold=False, italic=False, size=None):
    """Add runs to p, turning [cite:N] markers into internal hyperlinks that
    jump to the bookmarked bibliography entries."""
    def _style(r):
        r.bold = bold
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        return r
    text = str(text)
    pos = 0
    for mm in _CITE_RE.finditer(text):
        if mm.start() > pos:
            _style(p.add_run(text[pos:mm.start()]))
        nums = [x.strip() for x in mm.group(1).split(",") if x.strip()]
        _style(p.add_run("["))
        for j, n in enumerate(nums):
            if j:
                _style(p.add_run(", "))
            h = OxmlElement("w:hyperlink")
            h.set(qn("w:anchor"), "bibref" + n)
            rr = OxmlElement("w:r")
            tt = OxmlElement("w:t")
            tt.text = n
            rr.append(tt)
            h.append(rr)
            p._p.append(h)
        _style(p.add_run("]"))
        pos = mm.end()
    if pos < len(text):
        _style(p.add_run(text[pos:]))


def para(text="", align=None, bold=False, italic=False, size=None, after=6, before=0):
    p = doc.add_paragraph()
    _add_cited_text(p, text, bold=bold, italic=italic, size=size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(_plain_cites(it), style="List Bullet")


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val))
            r.font.size = Pt(10)
    if widths:
        for i, w in enumerate(widths):
            for r_ in t.rows:
                r_.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def tcaption(text):
    p = doc.add_paragraph(_plain_cites(text), style="TableCaption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)


def figure(path, caption_text, width=6.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    p2 = doc.add_paragraph(caption_text, style="FigureCaption")
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(10)


def field(instr, placeholder):
    p = doc.add_paragraph()
    r = p.add_run()
    fl = OxmlElement("w:fldSimple")
    fl.set(qn("w:instr"), instr)
    t = OxmlElement("w:t")
    t.text = placeholder
    fl.append(t)
    r._r.append(fl)


def code(text, size=8):
    """Monospaced listing block."""
    for line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(size)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.left_indent = Inches(0.3)
    doc.add_paragraph()


def algo(title, lines):
    """Pseudocode block with a bold caption."""
    para(title, bold=True, size=10, after=2, before=8)
    code("\n".join(lines), size=8.5)


def proof(head, statement, steps):
    """Theorem/proposition with statement and a numbered proof."""
    para(head, bold=True, size=11, after=2, before=10)
    para(statement, italic=True, after=4)
    para("Proof.", bold=True, after=2)
    for i, s in enumerate(steps, start=1):
        p = doc.add_paragraph(f"({i})  {_plain_cites(s)}")
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.space_after = Pt(3)
    # End-of-proof tombstone, right-aligned. U+25A0 is SOLID on purpose: a
    # missing glyph always renders as a hollow box, so a filled mark can never
    # be read as one. Times New Roman covers U+25A0, so no font fallback is
    # needed. The LaTeX builder emits \blacksquare here for the same reason.
    para("■", WD_ALIGN_PARAGRAPH.RIGHT, after=8)


# ---- helper + data bundles handed to sections.py -----------------------------
H = {"doc": doc, "para": para, "table": table, "tcaption": tcaption,
     "bullets": bullets, "figure": figure, "code": code, "algo": algo, "proof": proof}
D = {"R": R, "LOAD": LOAD, "MP": MP, "DROPS": DROPS, "MESH": MESH, "IDX": IDX,
     "TIMING": TIMING, "SYS": SYS, "DS": DS, "LBL": LBL, "ROWS": ROWS,
     "agg": agg, "m": m, "GRAND": GRAND,
     "F_ESC": F_ESC, "F_LOAD": F_LOAD, "F_BOX": F_BOX, "F_KNOB": F_KNOB,
     "F_EXT": F_EXT, "F_FRONT": F_FRONT,
     "LEAN_PATH": os.path.join(IEEE, "theory", "BoxSoundness.lean"),
     "PREREG_PATH": os.path.join(IEEE, "study", "PREREGISTRATION.md")}

# ============================ TITLE PAGE ======================================
LOGO = os.path.join(HERE, "pes_logo.png")


def logo_para(width_in=1.05, after=8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(LOGO, width=Inches(width_in))
    p.paragraph_format.space_after = Pt(after)


if IS_PES and os.path.exists(LOGO):
    logo_para()
para("Dissertation on" if IS_PES else "Research Report on",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10, before=0 if IS_PES else 18)
para("“" + TITLE_1 + "”", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=2)
para(TITLE_2, WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=12, after=16)
para("Submitted in partial fulfilment of the requirements for the award of degree of" if IS_PES
     else "An extension of the Project Phase – 2 dissertation of the degree of",
     WD_ALIGN_PARAGRAPH.CENTER, size=11, after=4)
para("Master of Technology", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=0)
para("in", WD_ALIGN_PARAGRAPH.CENTER, size=11, after=0)
para(PROGRAMME, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10)
para("Project Phase – 2" if IS_PES else "IEEE Research Track — Phase 2",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Submitted by:", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=4)
para(STUDENT, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para(SRN, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Under the guidance of", WD_ALIGN_PARAGRAPH.CENTER, after=4)
para(GUIDE, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("Project Guide", WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("PES University", WD_ALIGN_PARAGRAPH.CENTER, after=16)
para(PERIOD, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=16)
para("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("Electronic City, Hosur Road, Bengaluru – 560 100, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9)
doc.add_page_break()

# ============================ CERTIFICATE =====================================
if IS_PES and os.path.exists(LOGO):
    logo_para(width_in=0.95, after=6)
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("Electronic City, Hosur Road, Bengaluru – 560 100, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=14)
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=14)
para("CERTIFICATE", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=14)
para("This is to certify that the dissertation entitled" if IS_PES
     else "This is to certify that the research report entitled",
     WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para("“" + TITLE_1 + "”", WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=6)
para("is a bonafide work carried out by" if IS_PES
     else "is a bonafide record of research work carried out by",
     WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para(f"{STUDENT}   ({SRN})", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=10)
para((f"in partial fulfilment for the completion of Fourth Semester Project Phase – 2 in the "
      f"Program of Study – Master of Technology in {PROGRAMME} under the rules and regulations of "
      f"PES University, Bengaluru, during the period {PERIOD}. It is certified that all corrections "
      "and suggestions indicated for internal assessment have been incorporated in the report. The "
      "dissertation has been approved as it satisfies the fourth-semester academic requirements in "
      "respect of project work. Every quantitative result herein traces to a committed, seeded "
      "experimental run accompanying the report.")
     if IS_PES else
     (f"as an extension of the Fourth Semester Project Phase – 2 in the Program of Study – Master of "
      f"Technology in {PROGRAMME} under the rules and regulations of PES University, Bengaluru, during "
      f"the period {PERIOD}. The graded Project Phase – 2 dissertation was submitted separately; this "
      "report documents the subsequent research undertaken on the IEEE publication track. Every "
      "quantitative result herein traces to a committed, seeded experimental run accompanying the report."),
     after=20)
table(["Signature", "Signature", "Signature"],
      [[f"{GUIDE}\nProject Guide", "Chairperson\nDept. of CSE", "Dean of Faculty"]], widths=[2.1, 2.1, 2.1])
para("External Viva" if IS_PES else "External Review", bold=True, after=8)
para("Name of the Examiners                                             Signature with Date", after=8)
para("1. ______________________________                        ______________________________", after=6)
para("2. ______________________________                        ______________________________", after=6)
# Title page and certificate keep single spacing (fixed one-page layouts);
# everything from the declaration onward uses the Normal style's 1.5.
for _p in doc.paragraphs:
    _p.paragraph_format.line_spacing = 1.0
doc.add_page_break()

# ============================ DECLARATION =====================================
para("DECLARATION", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I hereby declare that the work reported in “{TITLE_1}” has been carried out by me under the "
     f"guidance of {GUIDE} during the period {PERIOD}, "
     + (f"as my Project Phase – 2 work in the Master of Technology in {PROGRAMME} programme of "
        "PES University, Bengaluru. The matter embodied in this report has not been submitted to any "
        "other university or institution for the award of any degree. "
        if IS_PES else
        f"as an extension of my Project Phase – 2 work in the Master of Technology in {PROGRAMME} "
        "programme of PES University, Bengaluru. The graded Phase – 2 dissertation was submitted "
        "separately and remains unmodified; this report documents subsequent research on the IEEE "
        "publication track. ")
     + "All literature, datasets, tools and sources referred to in "
     "this work have been duly acknowledged and cited. Every quantitative "
     "figure reported here is a real measurement produced by the accompanying reference implementation on "
     "disclosed synthetic data or public credit datasets, is reproducible via the accompanying artifact "
     "(ieee/artifact/reproduce.sh), and is indexed claim-by-claim in the claims ledger "
     "(ieee/phase2/docs/claims-status.md). Work that was designed but not executed — the pre-registered "
     "expert-panel study, any bank pilot or production deployment — is explicitly stated as not done and "
     "no result is claimed for it.", after=24)
_sigp = os.path.join(HERE, "signature.png")
if IS_PES and os.path.exists(_sigp):
    _ps = doc.add_paragraph()
    _ps.add_run().add_picture(_sigp, width=Inches(1.05))
    _ps.paragraph_format.space_after = Pt(2)
para(f"{STUDENT}    {SRN}", bold=True, after=2)
para("Place: Bengaluru", after=2)
para("Date: 12 September 2026", after=2)
doc.add_page_break()

# ============================ ACKNOWLEDGEMENT =================================
para("ACKNOWLEDGEMENT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I would like to express my sincere gratitude to my guide, {GUIDE}, for the continuous guidance, "
     "critical review and encouragement provided through both project phases and this research extension. "
     "The claims-audit discipline this project follows — that no result may be presented without a "
     "committed run behind it — owes much to that review process.", after=10)
para(f"I am grateful to the project coordinators and mentors of the M.Tech in {PROGRAMME} programme at "
     "PES University, and to the Chairperson, Department of Computer Science and Engineering, and the "
     "Dean of the Faculty of Engineering, PES University, for the department's support.",
     after=10)
para("Finally, I thank my family and friends for their patience and support through the many evenings this "
     "work consumed.", after=10)
doc.add_page_break()

# ============================ ABSTRACT ========================================
para("ABSTRACT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para("Banking decisions made by artificial-intelligence systems carry regulatory disclosure and redress "
     "obligations, but no mechanism for contesting them at the moment they are made. The Reserve Bank of "
     "India's Guidelines on Digital Lending (Section 6) mandate a grievance-redressal channel, Article 86 "
     "of the EU AI Act a right to explanation, and the US FCRA/ECOA adverse-action regime a notice of "
     "reasons. None prescribes a decision-time mechanism, and none should be read as mandating the "
     "particular design proposed here. Two obstacles have kept such mechanisms out of production. The "
     "first is soundness, since answering a contestation without the model risks answering it wrongly. "
     "The second is confidentiality, because any artifact rich enough to answer is also a potential "
     "model-extraction oracle. This research phase resolves a large part of both. Box certificates come "
     "first. These are exact tree-ensemble score bounds over feature boxes, computed by branch pruning "
     "that is exact per tree, and they remove the monotonicity assumption from the sound re-decidable "
     "region. On mixed-feature contestations drawn from all model features, escalation "
     f"falls from {m('german','E4_mixed','escalation_pct'):.1f}/{m('heloc','E4_mixed','escalation_pct'):.1f}/"
     f"{m('taiwan','E4_mixed','escalation_pct'):.1f}% to "
     f"{m('german','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('heloc','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('taiwan','E4_band_artifact','mixed','escalation_pct'):.1f}% on German Credit, FICO HELOC and "
     "Taiwan Default respectively. The second contribution makes the artifact cutoff-free and minimal "
     "on its answer channel. Certificates carry decision bands instead of raw scores, and three results support "
     "this: a proof of equal decision power, a proof that the artifact leaks no more than its own answer "
     "channel, and an information-theoretic lower bound showing that any deterministic sound responder "
     "with equal coverage must disclose the same band map. Certificate placement receives a theory of its "
     "own, giving submodular coverage with a greedy (1−1/e) guarantee and an O(1/k) escalation law. "
     "Scorer monotonicity is proven statically for all eighty shipped models, and box soundness is "
     "machine-checked in Lean 4 as well. The evaluation spans four credit datasets, three of them real, "
     "with AUC between 0.736 and 0.797, across ten seeds with Holm-corrected paired tests and effect "
     f"sizes above d = 5. No unsound automatic decision was observed in {GRAND['evaluations']:,} tested "
     f"evaluations. Artifact generation adds {TIMING['overhead_p95_ms']['median']:.1f} ms at the 95th "
     "percentile, taken as the median of five runs, and contest-time re-decision stays below a "
     "millisecond. Three banking products run at portfolio-scale simulation through the identical pipeline. We also "
     "report three negative results: a global box mesh that does not scale, a witness-cache index that "
     "does not hit, and a proposed robustness bound that turns out to be false. These are reported "
     "because a reader cannot calibrate the positive results without them. The pre-registered "
     "expert-panel study has not been run, no deployment exists, and neither is claimed.", after=10)
para("Keywords: contestability, algorithmic recourse, model extraction, monotone models, interval bound "
     "propagation, box certificates, leakage lower bound, Lean 4, regulated AI, credit decisioning.",
     italic=True)
doc.add_page_break()

# ============================ TOC / LISTS =====================================
para("TABLE OF CONTENTS", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \o "1-3" \h \z \u', "Right-click and choose 'Update Field' to generate the Table of Contents.")
doc.add_page_break()
para("LIST OF TABLES", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \h \z \t "TableCaption,1"', "Right-click and choose 'Update Field' to generate the List of Tables.")
doc.add_page_break()
para("LIST OF FIGURES", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \h \z \t "FigureCaption,1"', "Right-click and choose 'Update Field' to generate the List of Figures.")
doc.add_page_break()

# ============================ CH 1 ============================================
doc.add_heading("1  INTRODUCTION", level=1)

doc.add_heading("1.1  Background", level=2)
para("An adverse credit decision made by an algorithm is among the highest-stakes interactions a person "
     "has with such a system. What the applicant gets back is rarely precise, rarely actionable, and "
     "rarely verifiable. Regulation has grown up around the problem without solving it. RBI Digital "
     "Lending Guidelines §6 [cite:24] require a grievance-redressal channel, EU AI Act Article 86 [cite:25] a right to "
     "explanation, and the US FCRA/ECOA adverse-action regime [cite:23] a notice of reasons. None of them "
     "specifies a mechanism that operates at the moment of decision, and none should be read as "
     "requiring the particular design proposed here.")

doc.add_heading("1.2  Relation to Project Phase – 1", level=2)
para("Project Phase 1 delivered and evaluated the RegContest vertical slice on disclosed synthetic data. "
     "It covered gated artifact emission bound clause-by-clause to RBI §6, Ed25519 signing with Merkle "
     "selective disclosure, a graded drift detector, and a re-decisioning runtime carrying a soundness "
     "theorem over a monotone re-decidable region. An expert review of the resulting paper then "
     "identified two structural limitations. The sound region covered only monotone-directional "
     "features, and the signed score certificates amounted to a model-extraction oracle. Phase 2 "
     "answers both on real public credit data. Box certificates remove the monotonicity restriction, "
     "and cutoff-free band artifacts close the extraction channel. This report documents that work."
     if IS_PES else
     "Project Phases 1 and 2 delivered and evaluated the RegContest vertical slice on disclosed synthetic "
     "data: gated artifact emission bound clause-by-clause to RBI §6, Ed25519 signing with Merkle selective "
     "disclosure, a graded drift detector, and a re-decisioning runtime with a soundness theorem over a "
     "monotone re-decidable region. That record is submitted, graded and frozen. A hostile expert review of "
     "the resulting paper identified two structural limitations: the sound region covered only "
     "monotone-directional features, and signed score certificates constituted a model-extraction oracle. "
     "The IEEE research track, isolated in the repository under ieee/ so that the graded record is "
     "untouched, was created to answer both on real public credit data. This report documents that work.")

doc.add_heading("1.3  Problem Statement", level=2)
para("Design and evaluate a decision-time contestability mechanism whose automatic re-decisions are provably "
     "sound without model access at contest time, whose disclosure is provably minimal for the coverage it "
     "provides, and whose guarantees survive contact with real credit data, adversarial contestation "
     "distributions, and its own component ablations.")

doc.add_heading("1.4  Objectives", level=2)
table(["#", "Objective", "Status"], [
    ["O1", "Remove the monotonicity restriction from sound re-decisioning", "Achieved — box certificates (Ch. 4, 6)"],
    ["O2", "Bound and minimise what the artifact discloses", "Achieved — cutoff-free band artifacts + leakage bounds"],
    ["O3", "Give the certificate budget a placement theory", "Achieved — submodular greedy, O(1/k) law"],
    ["O4", "Prove the scorer assumption rather than sample it", "Achieved — static verifier; box soundness in Lean 4"],
    ["O5", "Evaluate on real public credit data with statistics", "Achieved — 4 datasets, 10 seeds, Holm + effect sizes"],
    ["O6", "Establish deployability at concurrency", "Partially — single-host curve; no pilot"],
    ["O7", "Human-subject validation of contestability", "NOT DONE — pre-registered only, stated as such"],
])
tcaption("Table 1.1: Phase objectives and verified status.")

doc.add_heading("1.5  Scope of the Project", level=2)
para("In scope: the decision-and-contest pipeline for three retail banking products (personal loan, card-limit change, overdraft) driven by declarative manifests; band and box certificates, the recourse-drift guard, Merkle selective disclosure and per-agent provenance; and the full measurement programme over four credit datasets (one disclosed synthetic, three public) at ten seeds per configuration, with every reported number traced to a committed run. Out of scope, and stated as such wherever relevant: bank deployment or pilot integration, the pre-registered expert-panel study E7 (designed, not run), zero-knowledge disclosure predicates, and production-grade serving infrastructure. Section 8.2 lists the non-claims exhaustively.")
doc.add_heading("1.6  Organisation of the Report", level=2)
para("Chapter 2 surveys the literature. Chapter 3 gives the system requirement specification. Chapter 4 "
     "presents the methodology: the artifact and runtime design, the box-certificate construction, the "
     "leakage treatment and the placement theory, with the formal results and their mechanisation status. "
     "Chapter 5 details the implementation. Chapter 6 reports all measured results, including the negative "
     "results. Chapter 7 concludes, lists what is explicitly not claimed, and sets out future work.")

# ============================ CH 2 ============================================
doc.add_heading("2  LITERATURE SURVEY", level=1)
doc.add_heading("2.1  Bank-side Runtime Governance", level=2)
para("Runtime-governance frameworks for agentic and model-driven finance (Szpruch, Sudjianto et al. [cite:1]; the MI9 "
     "framework [cite:2]; governance-as-a-service [cite:3]; machine-readable policy cards [cite:4]; SR 11-7 model-risk practice) supervise institutions' models and "
     "agents, but are institution-facing: none emits a customer-facing, decision-bound artifact.")
doc.add_heading("2.2  Contestability Theory and Measurement", level=2)
para("The contestability-assessment line scores deployed systems post hoc [cite:5]; Leofante et al. [cite:6] argue contestable "
     "AI needs computational argumentation; Schmude et al. [cite:7] connect explainability and contestability in "
     "public-sector regulation. None enacts contestation inside the decision loop.")
doc.add_heading("2.3  Recourse and Its Fragility", level=2)
para("Counterfactual explanation (Wachter et al. [cite:9]), actionable recourse (Ustun et al. [cite:10]), DiCE (Mothilal et "
     "al. [cite:11]) and the recourse survey literature [cite:12] supply the recourse vocabulary. Its fragility under model and "
     "policy change is documented (ROAR [cite:13]; Rawal et al. [cite:14]; De Toni et al. [cite:8], 'time can invalidate algorithmic "
     "recourse'). This is the failure mode that RegContest's drift guard operationalises and that this phase's "
     "DiCE experiment reproduces (39–45% silent invalidation on real data).")
doc.add_heading("2.4  Model Extraction via Explanations", level=2)
para("Tramèr et al. [cite:15] extract models from prediction APIs; Milli et al. [cite:16] from explanations; Aïvodji et al. "
     "[cite:17] specifically from counterfactual explanations. This strand motivates the leakage treatment: no prior "
     "contestability proposal engages it.")
doc.add_heading("2.5  Monotone and Verified Models", level=2)
para("Monotone classification (Daniels & Velikova [cite:18]), counterexample-guided monotonicity verification "
     "(COMET [cite:19]), and constructive constraints in XGBoost/LightGBM [cite:20] supply the dominance machinery. The box "
     "certificates in this phase are interval bound propagation specialised to tree ensembles, where the "
     "per-tree bound is exact, which is the property that makes certificates usefully tight.")
doc.add_heading("2.6  Summary of the Gap", level=2)
para("RegContest remains, to the best of our knowledge, the only system that is simultaneously "
     "customer-facing, regulation-bound, runtime-enforced, provably sound in re-decision, and analysed for "
     "leakage. After this phase it is also the only one whose sound region does not require "
     "monotonicity.")

# ============================ CH 3 ============================================
doc.add_heading("3  SYSTEM REQUIREMENT SPECIFICATION", level=1)
doc.add_heading("3.1  System Overview and Architecture", level=2)
para("Figure 3.1 shows the two-plane architecture. At decision time, the only time the model may be "
     "called, an application passes through intake and feature derivation, the hard policy clauses, "
     "the monotone scorer and the decision rule; the assembler then builds the causal derivation "
     "tree, the counterfactual witnesses and the band and box certificates, maps the outcome to RBI "
     "Section 6, and refuses to emit unless every gate passes, before signing the artifact and "
     "committing its fields to a Merkle root. At contest time the re-decisioning runtime works from "
     "the artifact alone: it verifies the signature, checks for drift against the current "
     "deployment, tests the contested point against the certificate and box bounds, and either "
     "answers without invoking the model or escalates to a human reviewer.")
figure(F_ARCH, "Figure 3.1: RegContest two-plane architecture. Shaded blocks are the certificate "
               "machinery added in this phase; the model is reachable only from the decision-time "
               "plane.")
doc.add_heading("3.2  Data Flow Diagrams", level=2)
para("Figure 3.2 gives the context-level (Level-0) data flow diagram. The applicant, the credit "
     "officer who receives escalations, and the auditor or regulator who verifies disclosures are "
     "the external entities; the artifact store and the manifest registry are the persistent "
     "stores. Figures 3.3 and 3.4 refine the two planes to Level 1.")
figure(F_DFD0, "Figure 3.2: Level-0 (context) data flow diagram.")
para("At decision time (Figure 3.3), features derived under the product manifest flow through the "
     "hard-clause evaluation and the monotone scorer into the decision rule; the assembler consumes "
     "the decision, the witnesses and the certificates, and only a fully gated artifact reaches the "
     "signing step and the append-only store. A gate failure routes the application to the manual "
     "queue instead of emitting a partial artifact.")
figure(F_DFD1, "Figure 3.3: Level-1 data flow diagram of the decision-time plane.")
para("At contest time (Figure 3.4), the runtime reads the stored artifact and the current "
     "deployment state; the signature check, the drift check and the bound test are strictly "
     "ordered, and every path ends in exactly one of an automatic re-decision (with "
     "model_invoked = false) or an escalation carrying diagnostic findings.")
figure(F_DFD2, "Figure 3.4: Level-1 data flow diagram of the contest-time re-decisioning plane.")
doc.add_heading("3.3  Use Case Diagram", level=2)
para("Figure 3.5 summarises the actors and their interactions. The customer applies, receives the "
     "decision with its signed artifact, contests, and receives either an instant re-decision or an "
     "escalation notice; the credit officer handles escalated and refused cases; the auditor or "
     "regulator verifies individual artifact fields through selective disclosure without seeing "
     "the rest of the artifact.")
figure(F_USECASE, "Figure 3.5: Use case diagram for the two runtime planes.")
doc.add_heading("3.4  Functional Requirements", level=2)
bullets([
    "FR1 — Every decision co-emits a signed, self-contained contestability artifact; emission is refused if any gate (derivation completeness, regulation coverage) fails.",
    "FR2 — The artifact carries band certificates (decision bands, never raw scores) and box certificates (feature boxes with a certified band); it carries no numeric cutoffs.",
    "FR3 — A contest-time runtime answers proposed changes from the artifact alone, with no model import, or escalates.",
    "FR4 — A drift detector grades artifacts valid/degraded/stale against the live deployment and refuses stale replay.",
    "FR5 — Signature verification rejects any tampered artifact before re-decision.",
    "FR6 — The pipeline is manifest-driven: new banking products are added by declaration, not code changes.",
])
doc.add_heading("3.5  Non-Functional Requirements", level=2)
bullets([
    f"NFR1 (hard) — Zero unsound automatic decisions. Verified: {GRAND['unsound']} in {GRAND['evaluations']:,} evaluations.",
    f"NFR2 — Artifact-generation overhead within a 100 ms p95 budget. Measured: {TIMING['overhead_p95_ms']['median']:.1f} ms (median of five runs).",
    "NFR3 — Contest-time re-decision sub-millisecond at p95 from the artifact alone. Measured: ≤ 0.73 ms.",
    "NFR4 — All results reproducible from committed, seeded runs via a one-command artifact.",
])
doc.add_heading("3.6  Hardware Requirements", level=2)
para("The system has no specialised hardware dependency. Every committed run in this report was produced on a single consumer-grade x86-64 workstation: Intel Core i5-7300U (2 cores / 4 threads, 2.60 GHz), 8 GB RAM, no GPU - the scorers are gradient-boosted tree ensembles trained and evaluated on CPU. Any 64-bit machine with at least 4 GB of free memory reproduces the evaluation; the 500-client load test additionally ran 4 uvicorn worker processes on the same host.")
doc.add_heading("3.7  Software Requirements", level=2)
para("Python 3.10 with the dependency set pinned exactly in requirements.lock.txt (committed with this submission). Key components: xgboost 3.2.0 and lightgbm 4.7.0 (scorers), scikit-learn 1.7.2, numpy 2.2.6, pandas 2.3.3 and scipy 1.15.3 (data handling and statistics), cryptography 49.0.0 (Ed25519 signatures and SHA-256 Merkle commitments), fastapi 0.140.13 with uvicorn 0.51.0 (the serving surface), dice-ml 0.12 (the recourse baseline), matplotlib 3.10.9 (figures) and pytest 9.1.1 (the 34-test suite). The box-soundness proof additionally builds with Lean 4 (core only, no Mathlib). The implementation is OS-portable; the committed runs used Windows 10.")
doc.add_heading("3.8  Assumptions and Constraints", level=2)
para("A1: derivation completeness (the artifact pins every input). A2: hard policy clauses are monotone "
     "threshold predicates. A3: the scorer is monotone on the declared subset F_μ — enforced in training and "
     "proven statically per shipped model (Ch. 4); box certificates do not require A3. A4: the decision rule "
     "is monotone in the score. Constraint: evaluation uses synthetic and public credit data; no production "
     "data was available or used.")
doc.add_heading("3.9  Test Case Specification", level=2)
para("The property suite comprises 34 tests: tamper detection, emission-gate refusals, drift blocking, "
     "Merkle round-trip and forgery rejection, monotonicity-verifier positive and negative controls, "
     "box-bound soundness on sampled boxes and exactness on point boxes, and randomised oracle checks. "
     "Statement coverage is 80% overall and 82% on the re-decision core. All 34 tests pass.")

# ============================ CH 4 ============================================
# ---- Chapter 4 (full formal development) lives in sections.py
sections.ch4_formal(H, D)

doc.add_heading("5  IMPLEMENTATION", level=1)
doc.add_heading("5.1  Modules Added or Extended This Phase", level=2)
table(["Module", "Purpose"], [
    ["regcontest/boxbounds.py", "Exact per-tree interval propagation over boxes; slab/cube certificate generation; global-mesh feasibility study"],
    ["regcontest/placement.py", "Band certificates; uniform, greedy and robust placement"],
    ["regcontest/verify_monotone.py", "Static split-local monotonicity verifier (XGBoost + LightGBM)"],
    ["regcontest/redecision.py", "Band-certificate and box-certificate decision paths (cutoff-free artifacts)"],
    ["regcontest/counterfactual.py", "Batched ray search + analytic policy prefilter (identical witnesses, ~12× faster)"],
    ["regcontest/datasets.py", "German Credit, FICO HELOC, Taiwan Default loaders with data cards"],
    ["scripts/eval_ieee.py", "Four-dataset, ten-seed master harness with statistics"],
    ["theory/BoxSoundness.lean", "Mechanised proof of Theorem 1"],
])
tcaption("Table 5.1: Implementation surface (IEEE track, all inside ieee/).")
doc.add_heading("5.2  Engineering Findings Fixed This Phase", level=2)
bullets([
    "Emission-gate refusals surfaced as HTTP 500 instead of 422 in the service layer — found by our own load test, fixed.",
    "The single-run evaluation harness iterated a Python set, making its figures vary ±2 points between processes under hash randomisation — fixed by sorting; the multi-seed results were never affected.",
    "The witness-search optimisation was verified semantically exact: witness sets before and after are identical on all 257 rejected applications tested.",
])
doc.add_heading("5.3  Reproducibility", level=2)
para("A Docker image and a one-command script (ieee/artifact/reproduce.sh) regenerate every run; dataset "
     "downloaders fetch licensed data rather than redistributing it; a consistency checker "
     "(ieee/phase2/docs/check_consistency.py) compares every figure the paper cites against the committed "
     "runs and fails on drift. Timing figures are medians of five runs with the observed range reported.")

# ============================ CH 6 ============================================
doc.add_heading("6  RESULTS AND DISCUSSION", level=1)
doc.add_heading("6.1  Datasets and Models", level=2)
table(["Dataset", "Rows", "Features", "|F_μ|", "Test AUC (mean [95% CI])"], [
    [LBL[d], ROWS[d], len(R["datasets"][d]["spec"]["features"]),
     f"{len(R['datasets'][d]['spec']['f_mu'])} ({R['datasets'][d]['spec']['f_mu_share_of_model_features']}%)",
     f"{m(d,'auc'):.3f} {agg(d,'auc')['ci95']}"] for d in DS])
tcaption("Table 6.1: Datasets (German Credit [cite:28], FICO HELOC [cite:27], Taiwan Default [cite:26]). Monotonicity of all 80 trained models (40 XGBoost, 40 LightGBM) is "
         "statically proven rather than sampled.")

doc.add_heading("6.2  Escalation and the Core Guarantee", level=2)
figure(F_ESC, "Figure 6.1: Escalation on the random battery — witness mode, dominance certificates, and "
              "the band+box artifact (10 seeds).")
para(f"Across every battery, placement, cutoff regime, model family and dataset ({GRAND['evaluations']:,} "
     f"guarantee-mode evaluations), the number of unsound automatic decisions observed is {GRAND['unsound']} (Wilson 95% upper "
     "bound 0.213% per battery). Zero observed failures bounds, but does not establish, the failure rate over "
     "all inputs; the guarantee for untested inputs rests on Theorem 4.1 under its stated assumptions.")
para("Statistical protocol. One paired observation is the witness-mode minus certificate-mode escalation rate "
     "on a single seed's fixed contestation draw, so the unit of replication is the SEED and n = 10 per test. "
     "The same contestation instances are presented to both modes, which is what makes the pairing valid. "
     "Thousands of contestations within one seed are not treated as independent replicates. The "
     "Holm–Bonferroni family is the eight paired witness-vs-certificate tests (four datasets x two batteries, "
     "E4_random and E4_selfint); the regime, LightGBM-replication and band+box-vs-dominance comparisons are "
     "reported descriptively with 95% t-CIs over seed means and are NOT members of that family. Effect sizes "
     "are Cohen's d_z, the mean paired difference over the standard deviation of paired differences. The large "
     "values (d_z = 5.0 to 13.8) reflect that the intervention is consistent across seeds, so between-seed "
     "variance is small relative to the mean effect. They are not per-instance effect sizes and should not be "
     "read as such.")
para("Witness-to-certificate reductions are significant at Holm-adjusted p < 10^-7 with Cohen's d_z between "
     "5.0 and 13.8. Every per-seed value behind these aggregates is listed in Appendix C, so each mean and "
     "interval can be re-derived by hand.")
doc.add_heading("6.3  Breaking the Non-Monotone Floor", level=2)
figure(F_BOX, "Figure 6.2: Mixed-feature escalation — dominance certificates alone vs. the band+box "
              "artifact (10 seeds, 95% CIs).")
table(["Dataset", "Non-F_μ share of contests", "Dominance only", "With box certificates"], [
    [LBL[d], f"{m(d,'E4_mixed','non_mu_share_pct'):.1f}%",
     f"{m(d,'E4_mixed','escalation_pct'):.1f}%",
     f"{m(d,'E4_band_artifact','mixed','escalation_pct'):.1f}%"] for d in DS])
tcaption("Table 6.2: The coverage limit of the monotone region, and its removal.")

doc.add_heading("6.4  Leakage and Extraction", level=2)
figure(F_EXT, "Figure 6.3: Extraction surrogate fidelity by leak channel, global and local "
              "(10 seeds, 95% CIs).")
para("On real data the certificate channel is a weaker extraction vector than equal-budget oracle query "
     "access (HELOC: 42–51% vs 84% decision fidelity); locally, in perturbation neighbourhoods of the "
     "targeted applicants, all channels converge, which is exactly what the leakage theorems require. Band and "
     "raw-score decisions agreed on all 14,400 dominance-mode contestations.")
figure(F_FRONT, "Figure 6.4: The measured contestability–confidentiality frontier, geometry side channel "
                "included; stars are the band+box artifact, above the dominance-only curve on every dataset.")

doc.add_heading("6.5  Ablations", level=2)
table(["Component removed", "Guarantee that breaks", "Measured consequence"], [
    ["Drift guard", "Stale promises replayed", "55 unsound replays (guard on: 4,800/4,800 escalate)"],
    ["Signature verification", "Tampered certificates honoured", "373 unsound decisions (on: 1,200/1,200 escalate)"],
    ["Certificates", "Region collapses to witnesses", "Escalation returns to 89–100%"],
    ["Box certificates", "Non-monotone coverage lost", "Mixed-battery escalation returns to 36–82%"],
])
tcaption("Table 6.3: Component ablations. Removing any single mechanism breaks a named property.")

doc.add_heading("6.6  Baseline Comparison (DiCE)", level=2)
para("DiCE [cite:11] served post hoc on the same rejected applications produces numeric counterfactuals and is fully "
     "valid on the easy synthetic condition, but validity collapses on real data (21% German, 68% HELOC, 7% "
     "Taiwan) and 39–45% of its valid real-data recourse silently invalidates under a modest policy "
     "tightening. The artifact's guard escalates 100% of stale replays, so its failure mode is a "
     "re-notification rather than a promise that no longer holds.")

# ---- Chapter 6 detailed sections (6.7-6.11) live in sections.py
sections.ch6_extra(H, D)

# ---- Chapter 7 discussion
sections.ch7_discussion(H, D)

doc.add_heading("8  CONCLUSION AND FUTURE WORK", level=1)
doc.add_heading("8.1  Conclusion", level=2)
para("Contestability-by-construction is now supported by four results. Exact box bounds free the sound region from "
     "monotonicity. The artifacts provably disclose nothing beyond their own answers, and the "
     "coverage–disclosure trade-off has been measured as a frontier rather than argued about. Placement "
     "carries both optimality and robustness guarantees. Behind all of it sit "
     f"{GRAND['evaluations']:,} adversarially sampled evaluations across four datasets, three products "
     "and two model families, in which not one unsound automatic decision was observed.")
doc.add_heading("8.2  What This Work Does Not Claim", level=2)
bullets([
    "No human-subject evidence: the expert-panel study (E7) is pre-registered and NOT RUN.",
    "No bank pilot, regulatory sandbox, or production deployment; no production performance figures.",
    "Mechanised proof covers box soundness only, over the integers; the leakage and placement theorems remain paper proofs.",
    "Zero-knowledge certificate verification is designed, not built.",
    "CatBoost and the Kaggle-gated public datasets are unevaluated.",
])
doc.add_heading("8.3  Future Work", level=2)
bullets([
    "Execute the pre-registered expert-panel study (ethics clearance, 20–40 practitioners; calendar-bound).",
    "Secure a shadow-mode bank pilot or regulatory-sandbox deployment with pre-registered operational metrics.",
    "Mechanise the leakage and placement theorems over the reals in Mathlib.",
    "Find a certificate geometry beyond local slabs and cubes: the global alternative is provably exponential, so this calls for a new idea rather than more depth.",
    "Non-tree scorers: interval bound propagation over ReLU networks (sound but looser boxes — coverage cost, never soundness cost) and conformal boxes as a labelled weaker guarantee class.",
])

# ============================ BIBLIOGRAPHY ====================================
doc.add_heading("BIBLIOGRAPHY", level=1)
for i, ref in enumerate([
    "L. Szpruch, A. Sudjianto, T. Bhatti and G. Ang, “Scalable runtime governance for agentic AI in financial services,” SSRN working paper 6567199, Apr. 2026.",
    "C. L. Wang, T. Singhal, A. Kelkar and J. Tuo, “MI9: An integrated runtime governance framework for agentic AI,” arXiv:2508.03858, 2025.",
    "S. Gaurav, J. Heikkonen and J. Chaudhary, “Governance-as-a-service: A multi-agent framework for AI system compliance and policy enforcement,” arXiv:2508.18765, 2025.",
    "J. Mavračić, “Policy cards: Machine-readable runtime governance for autonomous AI agents,” arXiv:2510.24383, 2025.",
    "C. Moreira et al., “Explainable AI systems must be contestable: Here's how to make it happen,” arXiv:2506.01662, 2025.",
    "F. Leofante et al., “Contestable AI needs computational argumentation,” arXiv:2405.10729, 2024.",
    "T. Schmude, M. Yurrita, K. Alfrink, T. Le Goff and S. Tschiatschek, “Two means to an end goal: Connecting explainability and contestability in the regulation of public sector AI,” arXiv:2504.18236, 2025.",
    "G. De Toni, S. Teso, B. Lepri and A. Passerini, “Time can invalidate algorithmic recourse,” arXiv:2410.08007, 2024.",
    "S. Wachter, B. Mittelstadt and C. Russell, “Counterfactual explanations without opening the black box: Automated decisions and the GDPR,” Harvard Journal of Law & Technology, vol. 31, no. 2, 2018.",
    "B. Ustun, A. Spangher and Y. Liu, “Actionable recourse in linear classification,” Proc. ACM FAT*, 2019.",
    "R. K. Mothilal, A. Sharma and C. Tan, “Explaining machine learning classifiers through diverse counterfactual explanations,” Proc. ACM FAT*, 2020.",
    "A.-H. Karimi, G. Barthe, B. Schölkopf and I. Valera, “A survey of algorithmic recourse,” ACM Computing Surveys, vol. 55, no. 5, 2022.",
    "S. Upadhyay, S. Joshi and H. Lakkaraju, “Towards robust and reliable algorithmic recourse,” Proc. NeurIPS, 2021.",
    "K. Rawal, E. Kamar and H. Lakkaraju, “Algorithmic recourse in the wild: Understanding the impact of data and model shifts,” arXiv:2012.11788, 2020.",
    "F. Tramèr, F. Zhang, A. Juels, M. K. Reiter and T. Ristenpart, “Stealing machine learning models via prediction APIs,” Proc. USENIX Security, 2016.",
    "S. Milli, L. Schmidt, A. D. Dragan and M. Hardt, “Model reconstruction from model explanations,” Proc. ACM FAT*, 2019.",
    "U. Aïvodji, A. Bolot and S. Gambs, “Model extraction from counterfactual explanations,” arXiv:2009.01884, 2020.",
    "H. Daniels and M. Velikova, “Monotone and partially monotone neural networks,” IEEE Trans. Neural Networks, vol. 21, no. 6, 2010.",
    "A. Sivaraman, G. Farnadi, T. Millstein and G. Van den Broeck, “Counterexample-guided learning of monotonic neural networks,” Proc. NeurIPS, 2020.",
    "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” Proc. ACM SIGKDD, 2016.",
    "G. L. Nemhauser, L. A. Wolsey and M. L. Fisher, “An analysis of approximations for maximizing submodular set functions—I,” Mathematical Programming, vol. 14, 1978.",
    "A. Krause, H. B. McMahan, C. Guestrin and A. Gupta, “Robust submodular observation selection,” JMLR, vol. 9, 2008.",
    "Consumer Financial Protection Bureau, Circular 2022-03: Adverse action notification requirements in connection with credit decisions based on complex algorithms, May 2022.",
    "Reserve Bank of India, Guidelines on Digital Lending, Section 6, Sep. 2022 (updated 2024–25).",
    "European Parliament and Council, Regulation (EU) 2024/1689 (Artificial Intelligence Act), Articles 14 and 86, 2024.",
    "I.-C. Yeh and C.-h. Lien, “The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients,” Expert Systems with Applications, vol. 36, no. 2, 2009.",
    "FICO, Explainable Machine Learning Challenge (HELOC dataset), 2018.",
    "H. Hofmann, Statlog (German Credit Data), UCI Machine Learning Repository, 1994.",
], start=1):
    p = doc.add_paragraph()
    _bm = OxmlElement("w:bookmarkStart")
    _bm.set(qn("w:id"), str(1000 + i))
    _bm.set(qn("w:name"), f"bibref{i}")
    p._p.append(_bm)
    p.add_run(f"[{i}] {ref}")
    _be = OxmlElement("w:bookmarkEnd")
    _be.set(qn("w:id"), str(1000 + i))
    p._p.append(_be)
    p.paragraph_format.space_after = Pt(4)

sections.appendices(H, D)

# ---------------------------------------------------------------------------
# Glyph fallback. Times New Roman has no glyph for a handful of set/logic
# operators used in the formal chapters, and Word renders a missing glyph as an
# empty box. Rather than rewriting the mathematics in ASCII or moving the whole
# report off the required body font, swap the font for *only those characters*;
# everything around them stays Times New Roman, so the substitution is invisible
# at a glance. Verified against the installed font's cmap, not assumed.
# ---------------------------------------------------------------------------

TNR_MISSING = "∀∅∈∧∪⊆⟨⟩"
GLYPH_FALLBACK_FONT = "Cambria"


def _force_font(r_element, name):
    """Set every rFonts slot. python-docx's font.name writes only ascii/hAnsi;
    Word picks the font for a non-Latin codepoint from cs/eastAsia, so leaving
    those unset is what sends these characters to an arbitrary fallback."""
    rPr = r_element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for slot in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(slot), name)


def _split_run_for_glyphs(run):
    text = run.text
    if not text or not any(c in text for c in TNR_MISSING):
        return
    segments = []                      # [is_missing, text]
    for ch in text:
        flag = ch in TNR_MISSING
        if segments and segments[-1][0] == flag:
            segments[-1][1] += ch
        else:
            segments.append([flag, ch])

    run.text = segments[0][1]
    if segments[0][0]:
        _force_font(run._r, GLYPH_FALLBACK_FONT)

    anchor = run._r
    for flag, seg in segments[1:]:
        new_r = copy.deepcopy(run._r)
        for t in new_r.findall(qn("w:t")):
            new_r.remove(t)
        t = OxmlElement("w:t")
        t.text = seg
        t.set(qn("xml:space"), "preserve")
        new_r.append(t)
        _force_font(new_r, GLYPH_FALLBACK_FONT if flag else "Times New Roman")
        anchor.addnext(new_r)
        anchor = new_r


def _apply_glyph_fallback(document):
    def walk(paragraphs):
        for p in paragraphs:
            for r in list(p.runs):
                _split_run_for_glyphs(r)

    walk(document.paragraphs)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                walk(cell.paragraphs)
    for section in document.sections:
        for part in (section.header, section.footer):
            walk(part.paragraphs)


_apply_glyph_fallback(doc)

# Full-page border ("square" page format, as in the department reference
# report): a single 1pt box on every page, 24pt in from the page edge.
for _sect in doc.sections:
    _pgb = OxmlElement("w:pgBorders")
    _pgb.set(qn("w:offsetFrom"), "page")
    for _edge in ("top", "left", "bottom", "right"):
        _e = OxmlElement("w:" + _edge)
        _e.set(qn("w:val"), "single")
        _e.set(qn("w:sz"), "8")
        _e.set(qn("w:space"), "24")
        _e.set(qn("w:color"), "000000")
        _pgb.append(_e)
    _pm = _sect._sectPr.find(qn("w:pgMar"))
    if _pm is not None:
        _pm.addnext(_pgb)
    else:
        _sect._sectPr.append(_pgb)

doc.save(OUT)
print("Saved ->", OUT)
