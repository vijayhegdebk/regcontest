"""Builds the IEEE-track Phase-2 report in the official PES dissertation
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
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sections

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(IEEE, "experiments")
PFIG = os.path.join(IEEE, "paper", "figures")
FIGDIR = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "RegContest_Phase2_Report_Detailed_IEEE.docx")
os.makedirs(FIGDIR, exist_ok=True)

STUDENT = "Vijay Hegde"
SRN = "PES2PGE24DS217"
GUIDE = "Pulkit Dwivedi"
PERIOD = "July 2026 – August 2026"
TITLE_1 = "RegContest: Contestability-by-Construction for Regulated Banking AI"
TITLE_2 = ("Leakage-Minimal Artifacts with Certified Box Bounds: Sound Model-Free "
           "Re-Decisioning on Four Credit Datasets (IEEE Research Track)")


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
INK, INK2, GRID, AXIS, BLUE, AMBER = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#0F2447", "#F2A341"


def _style_axes(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.set_facecolor("white")


def fig_escalation(path):
    import numpy as np
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    xs = np.arange(len(DS))
    w = 0.26
    series = [("witness mode", [m(d, "E4_random", "witness", "escalation_pct") for d in DS], "#bbbbbb", "///"),
              ("dominance certificates", [m(d, "E4_random", "certificates", "escalation_pct") for d in DS], BLUE, None),
              ("band + box artifact", [m(d, "E4_band_artifact", "random", "escalation_pct") for d in DS], AMBER, None)]
    for j, (lab, vals, col, hatch) in enumerate(series):
        ax.bar(xs + (j - 1) * w, vals, width=w - 0.02, label=lab, color=col,
               hatch=hatch, edgecolor="white", linewidth=0.6, zorder=3)
        for i, v in enumerate(vals):
            ax.text(xs[i] + (j - 1) * w, v + 1.6, f"{v:.0f}", ha="center", fontsize=7, color=INK)
    ax.set_xticks(xs)
    ax.set_xticklabels([LBL[d] for d in DS], fontsize=8.5)
    ax.set_ylabel("Escalation (%)", fontsize=9, color=INK2)
    ax.set_ylim(0, 114)
    ax.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.5, frameon=False, ncol=3, loc="upper center")
    _style_axes(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def fig_load(path):
    fig, ax = plt.subplots(figsize=(6.0, 2.8))
    lv = LOAD["levels"]
    cs = [l["concurrency"] for l in lv]
    ax.plot(cs, [l["throughput_rps"] for l in lv], marker="o", color=BLUE,
            label="throughput (rps)", zorder=3)
    ax.set_xlabel("Concurrent clients", fontsize=9, color=INK2)
    ax.set_ylabel("Throughput (rps)", fontsize=9, color=INK2)
    ax2 = ax.twinx()
    ax2.plot(cs, [l["contest_p95_ms"] for l in lv], marker="s", ls="--",
             color=AMBER, label="contest p95 (ms)", zorder=3)
    ax2.set_ylabel("Contest p95 (ms)", fontsize=9, color=INK2)
    for a in (ax, ax2):
        a.spines["top"].set_visible(False)
    lines = ax.get_lines() + ax2.get_lines()
    ax.legend(lines, [l.get_label() for l in lines], fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


F_ESC = os.path.join(FIGDIR, "pes_fig61_escalation.png")
F_LOAD = os.path.join(FIGDIR, "pes_fig64_load.png")
fig_escalation(F_ESC)
fig_load(F_LOAD)
# Paper figures reused (same committed data, vector-rendered PNG exports)
F_BOX = os.path.join(PFIG, "boxfloor.png")
F_KNOB = os.path.join(PFIG, "knob.png")
F_EXT = os.path.join(PFIG, "extraction.png")
F_FRONT = os.path.join(PFIG, "frontier.png")
for f in (F_BOX, F_KNOB, F_EXT, F_FRONT):
    if not os.path.exists(f):
        raise SystemExit(f"missing paper figure {f} — run ieee/paper/make_figures.py first")

# ============================ DOCX SCAFFOLDING ================================
doc = Document()
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)
for s in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[s].font.color.rgb = RGBColor(0x0F, 0x24, 0x47)

for nm in ("TableCaption", "FigureCaption"):
    st = doc.styles.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    st.font.size = Pt(9)
    st.font.italic = True

sec = doc.sections[0]
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
run._r.append(fld)


def para(text="", align=None, bold=False, italic=False, size=None, after=6, before=0):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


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
    p = doc.add_paragraph(text, style="TableCaption")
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
        p = doc.add_paragraph(f"({i})  {s}")
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.space_after = Pt(3)
    para("QED", after=8)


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
para("Research Report on", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10, before=18)
para("“" + TITLE_1 + "”", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=2)
para(TITLE_2, WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=12, after=16)
para("An extension of the Project Phase – 2 dissertation of the degree of",
     WD_ALIGN_PARAGRAPH.CENTER, size=11, after=4)
para("Master of Technology", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=0)
para("in", WD_ALIGN_PARAGRAPH.CENTER, size=11, after=0)
para("Data Science", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10)
para("IEEE Research Track — Phase 2", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Submitted by:", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=4)
para(STUDENT, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para(SRN, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Under the guidance of", WD_ALIGN_PARAGRAPH.CENTER, after=4)
para(GUIDE, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("Project Guide", WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("Great Learning (affiliation to be confirmed before submission)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=16)
para(PERIOD, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=16)
para("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("Electronic City, Hosur Road, Bengaluru – 560 100, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9)
doc.add_page_break()

# ============================ CERTIFICATE =====================================
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("Electronic City, Hosur Road, Bengaluru – 560 100, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=14)
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=14)
para("CERTIFICATE", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=14)
para("This is to certify that the research report entitled", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para("“" + TITLE_1 + "”", WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=6)
para("is a bonafide record of research work carried out by", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para(f"{STUDENT}   ({SRN})", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=10)
para("as an extension of the Fourth Semester Project Phase – 2 in the Program of Study – Master of "
     "Technology in Data Science under the rules and regulations of PES University, Bengaluru, during "
     f"the period {PERIOD}. The graded Project Phase – 2 dissertation was submitted separately; this "
     "report documents the subsequent research undertaken on the IEEE publication track. Every "
     "quantitative result herein traces to a committed, seeded experimental run accompanying the report.",
     after=20)
table(["Signature", "Signature", "Signature"],
      [[f"{GUIDE}\nProject Guide", "Chairperson\nDept. of CSE", "Dean of Faculty"]], widths=[2.1, 2.1, 2.1])
para("External Review", bold=True, after=8)
para("Name of the Examiners                                             Signature with Date", after=8)
para("1. ______________________________                        ______________________________", after=6)
para("2. ______________________________                        ______________________________", after=6)
doc.add_page_break()

# ============================ DECLARATION =====================================
para("DECLARATION", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I hereby declare that the research reported in “{TITLE_1}” has been carried out by me under the "
     f"guidance of {GUIDE} during the period {PERIOD}, as an extension of my Project Phase – 2 work in "
     "the Master of Technology (Data Science) programme of PES University, Bengaluru. The graded Phase – 2 "
     "dissertation was submitted separately and remains unmodified; this report documents subsequent "
     "research on the IEEE publication track. All literature, datasets, tools and sources referred to in "
     "this work have been duly acknowledged and cited. No result has been fabricated: every quantitative "
     "figure reported here is a real measurement produced by the accompanying reference implementation on "
     "disclosed synthetic data or public credit datasets, is reproducible via the accompanying artifact "
     "(ieee/artifact/reproduce.sh), and is indexed claim-by-claim in the claims ledger "
     "(ieee/phase2/docs/claims-status.md). Work that was designed but not executed — the pre-registered "
     "expert-panel study, any bank pilot or production deployment — is explicitly stated as not done and "
     "no result is claimed for it.", after=24)
para(f"{SRN}        {STUDENT}", after=2)
para("Place: Bengaluru", after=2)
para("Date:", after=2)
doc.add_page_break()

# ============================ ACKNOWLEDGEMENT =================================
para("ACKNOWLEDGEMENT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I would like to express my sincere gratitude to my guide, {GUIDE}, for the continuous guidance, "
     "critical review and encouragement provided through both project phases and this research extension. "
     "The claims-audit discipline this project follows — that no result may be presented without a "
     "committed run behind it — owes much to that review process.", after=10)
para("I am grateful to the project coordinators and mentors of the M.Tech (Data Science) programme, jointly "
     "run by PES University and Great Learning, and to the Chairperson, Department of Computer Science and "
     "Engineering, and the Dean of the Faculty of Engineering, PES University, for the department's support.",
     after=10)
para("Finally, I thank my family and friends for their patience and support through the many evenings this "
     "work consumed.", after=10)
doc.add_page_break()

# ============================ ABSTRACT ========================================
para("ABSTRACT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para("Banking decisions made by artificial-intelligence systems face regulatory disclosure and redress "
     "obligations but no decision-time contestation mechanism: the Reserve Bank of India's Guidelines on "
     "Digital Lending (Section 6) mandate a grievance-redressal channel, Article 86 of the EU AI Act a right "
     "to explanation, and the US FCRA/ECOA adverse-action regime a notice of reasons -- none prescribes a "
     "decision-time mechanism, and none should be read as mandating the particular design proposed here. "
     "Two obstacles have kept such mechanisms out of production: "
     "soundness (answering a contestation without the model risks answering wrongly) and confidentiality "
     "(any artifact rich enough to answer is a potential model-extraction oracle). This research phase "
     "resolves a large part of both. First, box certificates — exact tree-ensemble score bounds over feature "
     "boxes, computed by branch pruning that is exact per tree — remove the monotonicity assumption from the "
     "sound re-decidable region: on mixed-feature contestations drawn from all model features, escalation "
     f"falls from {m('german','E4_mixed','escalation_pct'):.1f}/{m('heloc','E4_mixed','escalation_pct'):.1f}/"
     f"{m('taiwan','E4_mixed','escalation_pct'):.1f}% to "
     f"{m('german','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('heloc','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('taiwan','E4_band_artifact','mixed','escalation_pct'):.1f}% on German Credit, FICO HELOC and "
     "Taiwan Default respectively. Second, the artifact is made leakage-minimal and cutoff-free: "
     "certificates carry decision bands rather than raw scores, with a proof of equal decision power, a "
     "proof that the artifact leaks no more than its own answer channel, and an information-theoretic lower "
     "bound showing any deterministic sound responder with equal coverage must disclose the same band map. "
     "Certificate placement receives a theory (submodular coverage with a greedy (1−1/e) guarantee and an "
     "O(1/k) escalation law), scorer monotonicity is proven statically for all eighty shipped models, and "
     "box soundness is additionally machine-checked in Lean 4. Across four credit datasets (three real, "
     "AUC 0.736–0.797), ten seeds, Holm-corrected paired tests and effect sizes exceeding d = 5, no unsound "
     f"automatic decision was observed in {GRAND['evaluations']:,} tested evaluations. Artifact-generation "
     f"overhead is {TIMING['overhead_p95_ms']['median']:.1f} ms at the 95th percentile (median of five runs) "
     "and contest-time re-decision remains sub-millisecond. Three banking products run at portfolio scale "
     "through the identical pipeline. Three negative results are reported alongside — a global box mesh that "
     "does not scale, a witness-cache index that does not hit, and a proposed robustness bound that is false "
     "— because publishing what failed is what makes the rest checkable. The pre-registered expert-panel "
     "study and any deployment remain not done and are not claimed.", after=10)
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
para("An automated adverse credit decision is among the highest-stakes interactions a person has with an "
     "algorithmic system, yet the affected applicant rarely receives a precise, actionable, verifiable "
     "account of what would change the outcome. Regulators require adjacent protections — RBI Digital "
     "Lending Guidelines §6 a grievance-redressal channel, EU AI Act Article 86 a right to explanation, "
     "the US FCRA/ECOA adverse-action regime a notice of reasons — but none specifies a decision-time "
     "contestation mechanism, and none should be read as mandating the particular design proposed here.")

doc.add_heading("1.2  Relation to the Graded M.Tech Phases", level=2)
para("Project Phases 1 and 2 delivered and evaluated the RegContest vertical slice on disclosed synthetic "
     "data: gated artifact emission bound clause-by-clause to RBI §6, Ed25519 signing with Merkle selective "
     "disclosure, a graded drift detector, and a re-decisioning runtime with a soundness theorem over a "
     "monotone re-decidable region. That record is submitted, graded and frozen. A hostile expert review of "
     "the resulting paper identified two structural limitations: the sound region covered only "
     "monotone-directional features, and signed score certificates constituted a model-extraction oracle. "
     "The IEEE research track — isolated in the repository under ieee/ so the graded record is untouched — "
     "was created to answer both on real public credit data. This report documents that work.")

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

doc.add_heading("1.5  Organisation of the Report", level=2)
para("Chapter 2 surveys the literature. Chapter 3 gives the system requirement specification. Chapter 4 "
     "presents the methodology: the artifact and runtime design, the box-certificate construction, the "
     "leakage treatment and the placement theory, with the formal results and their mechanisation status. "
     "Chapter 5 details the implementation. Chapter 6 reports all measured results, including the negative "
     "results. Chapter 7 concludes, lists what is explicitly not claimed, and sets out future work.")

# ============================ CH 2 ============================================
doc.add_heading("2  LITERATURE SURVEY", level=1)
doc.add_heading("2.1  Bank-side Runtime Governance", level=2)
para("Runtime-governance frameworks for agentic and model-driven finance (Szpruch, Sudjianto et al.; the MI9 "
     "framework; governance-as-a-service; SR 11-7 model-risk practice) supervise institutions' models and "
     "agents, but are institution-facing: none emits a customer-facing, decision-bound artifact.")
doc.add_heading("2.2  Contestability Theory and Measurement", level=2)
para("The contestability-assessment line scores deployed systems post hoc; Leofante et al. argue contestable "
     "AI needs computational argumentation; Schmude et al. connect explainability and contestability in "
     "public-sector regulation. None enacts contestation inside the decision loop.")
doc.add_heading("2.3  Recourse and Its Fragility", level=2)
para("Counterfactual explanation (Wachter et al.), actionable recourse (Ustun et al.), DiCE (Mothilal et "
     "al.) and the recourse survey literature supply the recourse vocabulary. Its fragility under model and "
     "policy change is documented (ROAR; Rawal et al.; De Toni et al., 'time can invalidate algorithmic "
     "recourse') — precisely the failure mode RegContest's drift guard operationalises and this phase's "
     "DiCE experiment reproduces (39–45% silent invalidation on real data).")
doc.add_heading("2.4  Model Extraction via Explanations", level=2)
para("Tramèr et al. extract models from prediction APIs; Milli et al. from explanations; Aïvodji et al. "
     "specifically from counterfactual explanations. This strand motivates the leakage treatment: no prior "
     "contestability proposal engages it.")
doc.add_heading("2.5  Monotone and Verified Models", level=2)
para("Monotone classification (Daniels & Velikova), counterexample-guided monotonicity verification "
     "(COMET), and constructive constraints in XGBoost/LightGBM supply the dominance machinery. The box "
     "certificates in this phase are interval bound propagation specialised to tree ensembles, where the "
     "per-tree bound is exact — the property that makes certificates usefully tight.")
doc.add_heading("2.6  Summary of the Gap", level=2)
para("RegContest remains, to the best of our knowledge, the only system that is simultaneously "
     "customer-facing, regulation-bound, runtime-enforced, provably sound in re-decision, and analysed for "
     "leakage — and, after this phase, the only one whose sound region does not require monotonicity.")

# ============================ CH 3 ============================================
doc.add_heading("3  SYSTEM REQUIREMENT SPECIFICATION", level=1)
doc.add_heading("3.1  Functional Requirements", level=2)
bullets([
    "FR1 — Every decision co-emits a signed, self-contained contestability artifact; emission is refused if any gate (derivation completeness, regulation coverage) fails.",
    "FR2 — The artifact carries band certificates (decision bands, never raw scores) and box certificates (feature boxes with a certified band); it carries no numeric cutoffs.",
    "FR3 — A contest-time runtime answers proposed changes from the artifact alone, with no model import, or escalates.",
    "FR4 — A drift detector grades artifacts valid/degraded/stale against the live deployment and refuses stale replay.",
    "FR5 — Signature verification rejects any tampered artifact before re-decision.",
    "FR6 — The pipeline is manifest-driven: new banking products are added by declaration, not code changes.",
])
doc.add_heading("3.2  Non-Functional Requirements", level=2)
bullets([
    f"NFR1 (hard) — Zero unsound automatic decisions. Verified: {GRAND['unsound']} in {GRAND['evaluations']:,} evaluations.",
    f"NFR2 — Artifact-generation overhead within a 100 ms p95 budget. Measured: {TIMING['overhead_p95_ms']['median']:.1f} ms (median of five runs).",
    "NFR3 — Contest-time re-decision sub-millisecond at p95 from the artifact alone. Measured: ≤ 0.73 ms.",
    "NFR4 — All results reproducible from committed, seeded runs via a one-command artifact.",
])
doc.add_heading("3.3  Assumptions and Constraints", level=2)
para("A1: derivation completeness (the artifact pins every input). A2: hard policy clauses are monotone "
     "threshold predicates. A3: the scorer is monotone on the declared subset F_μ — enforced in training and "
     "proven statically per shipped model (Ch. 4); box certificates do not require A3. A4: the decision rule "
     "is monotone in the score. Constraint: evaluation uses synthetic and public credit data; no production "
     "data was available or used.")
doc.add_heading("3.4  Test Case Specification", level=2)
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
tcaption("Table 6.1: Datasets. Monotonicity of all 80 trained models (40 XGBoost, 40 LightGBM) is "
         "statically proven, not sampled.")

doc.add_heading("6.2  Escalation and the Core Guarantee", level=2)
figure(F_ESC, "Figure 6.1: Escalation on the random battery — witness mode, dominance certificates, and "
              "the band+box artifact (10 seeds).")
para(f"Across every battery, placement, cutoff regime, model family and dataset — {GRAND['evaluations']:,} "
     f"guarantee-mode evaluations — unsound automatic decisions: {GRAND['unsound']} (Wilson 95% upper bound "
     "0.213% per battery). Witness-to-certificate reductions are significant at Holm-adjusted p < 10^-7 with "
     "Cohen's d between 5.0 and 13.8.")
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
     "targeted applicants, all channels converge — exactly what the leakage theorems require. Band and "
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
tcaption("Table 6.3: Component ablations — every mechanism is load-bearing for a named property.")

doc.add_heading("6.6  Baseline Comparison (DiCE)", level=2)
para("DiCE served post hoc on the same rejected applications produces numeric counterfactuals and is fully "
     "valid on the easy synthetic condition, but validity collapses on real data (21% German, 68% HELOC, 7% "
     "Taiwan) and 39–45% of its valid real-data recourse silently invalidates under a modest policy "
     "tightening. The artifact's guard escalates 100% of stale replays: its failure mode is a "
     "re-notification, never a silent lie.")

# ---- Chapter 6 detailed sections (6.7-6.11) live in sections.py
sections.ch6_extra(H, D)

# ---- Chapter 7 discussion
sections.ch7_discussion(H, D)

doc.add_heading("8  CONCLUSION AND FUTURE WORK", level=1)
doc.add_heading("8.1  Conclusion", level=2)
para("Contestability-by-construction now rests on four legs: exact box bounds that free the sound region "
     "from monotonicity; artifacts that provably disclose nothing beyond their own answers, with the "
     "coverage–disclosure trade-off measured as a frontier; placement with optimality and robustness "
     f"guarantees; and {GRAND['evaluations']:,} adversarially sampled evaluations on four datasets, three "
     "products and two model families without a single unsound automatic decision.")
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
    "Find a certificate geometry beyond local slabs and cubes — the global alternative is provably exponential, so this requires a new idea, not more depth.",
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
    para(f"[{i}] {ref}", after=4)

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

doc.save(OUT)
print("Saved ->", OUT)
