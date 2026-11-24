"""VERSION 2 — prose-humanised. Builds the Phase-2 report to PDF via LaTeX.

Same content as the .docx builder (sections.py is reused verbatim), but:
  * \\tableofcontents / \\listoftables / \\listoffigures populate automatically
    on the second pass — no manual "Update Field" step;
  * every character is explicitly mapped, so nothing renders as a box;
  * no Office automation required.

Run:  ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pdf.py
"""

import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import latex_backend as LB
import sections_v2 as sections

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(IEEE, "experiments")
PFIG = os.path.join(IEEE, "paper", "figures")
FIGDIR = os.path.join(HERE, "figures")
OUTDIR = os.path.join(os.path.dirname(HERE), "pdf")
BUILD = os.path.join(HERE, "_latex_v2")
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

XELATEX = r"D:\tmp\texlive\TinyTeX\bin\windows\xelatex.exe"

STUDENT, SRN, GUIDE = "Vijay Hegde BK", "PES2PGE24DS217", "Dr. Pulkit Dwivedi"
PERIOD = "May 2026 -- October 2026"
PROGRAMME = "Data Science and Artificial Intelligence"
TITLE_1 = "RegContest: Contestability-by-Construction for Regulated Banking AI"
TITLE_2 = ("Leakage-Minimal Artifacts with Certified Box Bounds: Sound Model-Free "
           "Re-Decisioning on Four Credit Datasets")

# Same two editions as build_report_pes.py: identical body from sections.py,
# only the front matter and 1.2 differ.  --edition pes|ieee  (default ieee)
EDITION = "ieee"
for _i, _a in enumerate(sys.argv):
    if _a == "--edition" and _i + 1 < len(sys.argv):
        EDITION = sys.argv[_i + 1].lower()
if EDITION not in ("pes", "ieee"):
    raise SystemExit("--edition must be 'pes' or 'ieee'")
IS_PES = EDITION == "pes"


def load(name, base=EXP):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        raise SystemExit(f"missing committed run: {p} -- run artifact/reproduce.sh first")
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
GRAND = R["grand_totals"]
L500, L25 = LOAD["levels"][-1], LOAD["levels"][0]


def agg(ds, *path):
    cur = R["datasets"][ds]["aggregate"]
    for p in path:
        cur = cur[p]
    return cur


def m(ds, *path):
    return agg(ds, *path)["mean"]


# charts share the report design language; charts.py reads the committed runs
import charts as _charts
_CH = _charts.make_all(FIGDIR)

import diagrams as _diagrams
_DIAG = _diagrams.make_all(FIGDIR)
F_ARCH, F_DFD0, F_DFD1 = _DIAG["architecture"], _DIAG["dfd0"], _DIAG["dfd1"]
F_DFD2, F_USECASE = _DIAG["dfd2"], _DIAG["usecase"]

doc = LB.LatexDoc()
H = LB.make_helpers(doc, FIGDIR)
para, table, tcaption, bullets, figure, code = (
    H["para"], H["table"], H["tcaption"], H["bullets"], H["figure"], H["code"])

D = {"R": R, "LOAD": LOAD, "MP": MP, "DROPS": DROPS, "MESH": MESH, "IDX": IDX,
     "TIMING": TIMING, "SYS": SYS, "DS": DS, "LBL": LBL, "ROWS": ROWS,
     "agg": agg, "m": m, "GRAND": GRAND,
     "F_ESC": _CH["escalation"],
     "F_LOAD": _CH["load"],
     "F_BOX": _CH["boxfloor"],
     "F_KNOB": _CH["knob"],
     "F_EXT": _CH["extraction"],
     "F_FRONT": _CH["frontier"],
     "LEAN_PATH": os.path.join(IEEE, "theory", "BoxSoundness.lean"),
     "PREREG_PATH": os.path.join(IEEE, "study", "PREREGISTRATION.md")}

T = LB.tex

# ============================ FRONT MATTER ====================================
REPORTKIND = "Dissertation on" if IS_PES else "Research Report on"
FULFILMENT = ("Submitted in partial fulfilment of the requirements for the award of degree of" if IS_PES
              else "An extension of the Project Phase -- 2 dissertation of the degree of")
LOGO = os.path.join(HERE, "pes_logo.png").replace("\\", "/")
LOGOBLOCK = (("\\includegraphics[width=2.1cm]{%s}\\\\[2mm]\n" % LOGO)
             if IS_PES and os.path.exists(LOGO) else "")
CERTLOGO = (("\\includegraphics[width=2.1cm]{%s}\\\\[4mm]\n" % LOGO)
            if IS_PES and os.path.exists(LOGO) else "")
TRACKLINE = "Project Phase -- 2" if IS_PES else "IEEE Research Track --- Phase 2"

doc.body.append(r"""
\begin{titlepage}\centering\linespread{1}\selectfont
\vspace*{0cm}
%s{\Large\bfseries %s\par}\vspace{3mm}
{\LARGE\bfseries ``%s''\par}\vspace{3mm}
{\large\itshape %s\par}\vspace{3mm}
%s\par\vspace{2mm}
{\Large\bfseries Master of Technology\par}
in\par
{\Large\bfseries %s\par}\vspace{4mm}
{\large\bfseries %s\par}\vspace{4mm}
\emph{Submitted by:}\par\vspace{2mm}
{\large\bfseries %s\par}{\bfseries %s\par}\vspace{3mm}
Under the guidance of\par
{\bfseries %s\par}Project Guide\par PES University\par\vspace{3mm}
{\bfseries %s\par}\vspace{3mm}
{\bfseries DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\par
FACULTY OF ENGINEERING\par PES UNIVERSITY\par}
{\small (Established under Karnataka Act No. 16 of 2013)\par
Electronic City, Hosur Road, Bengaluru -- 560 100, Karnataka, India\par}
\end{titlepage}
""" % (LOGOBLOCK, T(REPORTKIND), T(TITLE_1), T(TITLE_2), T(FULFILMENT), T(PROGRAMME), T(TRACKLINE),
       T(STUDENT), T(SRN), T(GUIDE), T(PERIOD)))

# Certificate
doc.body.append(r"""
\clearpage
\begingroup\linespread{1}\selectfont
\begin{center}
%s{\bfseries PES UNIVERSITY}\par{\small (Established under Karnataka Act No. 16 of 2013)\par
Electronic City, Hosur Road, Bengaluru -- 560 100, Karnataka, India\par}\vspace{6mm}
{\bfseries FACULTY OF ENGINEERING}\par\vspace{6mm}
{\LARGE\bfseries CERTIFICATE}\par\vspace{6mm}
\emph{This is to certify that the %s entitled}\par\vspace{2mm}
{\bfseries ``%s''}\par\vspace{2mm}
\emph{%s}\par\vspace{2mm}
{\large\bfseries %s\quad(%s)}\par\vspace{4mm}
\end{center}
%s
\vspace{10mm}
\begin{longtable}{p{0.3\linewidth}p{0.3\linewidth}p{0.3\linewidth}}
\toprule
\textbf{Signature} & \textbf{Signature} & \textbf{Signature} \\ \midrule
%s\newline Project Guide & Chairperson\newline Dept.\ of CSE & Dean of Faculty \\
\bottomrule
\end{longtable}
\vspace{6mm}\noindent\textbf{%s}\par\vspace{3mm}
Name of the Examiners \hfill Signature with Date\par\vspace{4mm}
1.\ \rule{6cm}{0.4pt} \hfill \rule{6cm}{0.4pt}\par\vspace{4mm}
2.\ \rule{6cm}{0.4pt} \hfill \rule{6cm}{0.4pt}\par
\endgroup
""" % (CERTLOGO, T("dissertation" if IS_PES else "research report"), T(TITLE_1),
       T("is a bonafide work carried out by" if IS_PES
         else "is a bonafide record of research work carried out by"), T(STUDENT), T(SRN),
       T(("in partial fulfilment for the completion of Fourth Semester Project Phase - 2 in the "
          "Program of Study - Master of Technology in " + PROGRAMME + " under the rules and "
          "regulations of PES University, Bengaluru, during the period " + PERIOD + ". It is "
          "certified that all corrections and suggestions indicated for internal assessment have "
          "been incorporated in the report. The dissertation has been approved as it satisfies the "
          "fourth-semester academic requirements in respect of project work. Every quantitative "
          "result herein traces to a committed, seeded experimental run accompanying the report.")
         if IS_PES else
         ("as an extension of the Fourth Semester Project Phase - 2 in the Program of Study - "
          "Master of Technology in " + PROGRAMME + " under the rules and regulations of PES University, "
          "Bengaluru, during the period " + PERIOD + ". The graded Project Phase - 2 dissertation was "
          "submitted separately; this report documents the subsequent research undertaken on the IEEE "
          "publication track. Every quantitative result herein traces to a committed, seeded "
          "experimental run accompanying the report.")),
       T(GUIDE), T("External Viva" if IS_PES else "External Review")))

# Declaration + acknowledgement
doc.body.append("\n\\clearpage\n\\begin{center}{\\LARGE\\bfseries DECLARATION}\\end{center}\n")
para("I hereby declare that the work reported in \u201c" + TITLE_1 + "\u201d has been carried "
     "out by me under the guidance of " + GUIDE + " during the period " + PERIOD + ", "
     + ("as my Project Phase - 2 work in the Master of Technology in " + PROGRAMME + " programme "
        "of PES University, Bengaluru. The matter embodied in this report has not been submitted "
        "to any other university or institution for the award of any degree. " if IS_PES else
        "as an extension of my Project Phase - 2 work in the Master of Technology in " + PROGRAMME +
        " programme of PES University, Bengaluru. The graded Phase - 2 dissertation was submitted "
        "separately and remains unmodified; this report documents subsequent research on the IEEE "
        "publication track. ")
     + "All literature, datasets, tools and sources referred to in this work have been duly "
     "acknowledged and cited. No result has been fabricated: every quantitative figure reported "
     "here is a real measurement produced by the accompanying reference implementation on disclosed "
     "synthetic data or public credit datasets, is reproducible via the accompanying artifact, and "
     "is indexed claim-by-claim in the claims ledger. Work that was designed but not executed - the "
     "pre-registered expert-panel study, any bank pilot or production deployment - is explicitly "
     "stated as not done and no result is claimed for it.")
doc.body.append("\\vspace{10mm}\n")
# para() escapes its argument for LaTeX, so a raw \qquad would print literally.
# Emit the spacing as markup instead of trying to smuggle it through the escaper.
SIG = os.path.join(HERE, "signature.png").replace("\\", "/")
if IS_PES and os.path.exists(SIG):
    doc.body.append("\n\\noindent\\includegraphics[width=2.6cm]{%s}\\par\\vspace{1mm}\n" % SIG)
doc.body.append("\n\\noindent\\textbf{%s}\\quad %s\n" % (T(STUDENT), T(SRN)))
para("Place: Bengaluru")
para("Date: 12 September 2026")

doc.body.append("\n\\clearpage\n\\begin{center}{\\LARGE\\bfseries ACKNOWLEDGEMENT}\\end{center}\n")
para("I would like to express my sincere gratitude to my guide, " + GUIDE + ", for the continuous "
     "guidance, critical review and encouragement provided through both project phases and this "
     "research extension. The claims-audit discipline this project follows - that no result may be "
     "presented without a committed run behind it - owes much to that review process.")
para("I am grateful to the project coordinators and mentors of the M.Tech in " + PROGRAMME + " "
     "programme at PES University, and to the Chairperson, Department of "
     "Computer Science and Engineering, and the Dean of the Faculty of Engineering, PES University, "
     "for the department's support.")
para("Finally, I thank my family and friends for their patience and support through the many "
     "evenings this work consumed.")

# Abstract
doc.body.append("\n\\clearpage\n\\begin{center}{\\LARGE\\bfseries ABSTRACT}\\end{center}\n")
para("Banking decisions made by artificial-intelligence systems face regulatory disclosure and "
     "redress obligations, yet no mechanism exists for contesting such a decision at the moment it "
     "is made. The Reserve Bank of India's "
     "Guidelines on Digital Lending (Section 6) mandate a grievance-redressal channel, Article 86 "
     "of the EU AI Act a right to explanation, and the US FCRA/ECOA adverse-action regime a notice "
     "of reasons. None of these prescribes a decision-time mechanism, and none should be read as "
     "mandating the particular design proposed here. Two obstacles have kept such mechanisms out "
     "of production. The first is soundness, because answering a contestation without the model "
     "risks answering it wrongly. The second is confidentiality, because any artifact rich enough "
     "to answer is a potential model-extraction oracle. This research phase resolves a large part "
     "of both. First, box certificates remove the monotonicity assumption from the sound "
     "re-decidable region. These are exact tree-ensemble score bounds over feature boxes, computed "
     "by branch pruning that is exact per tree. On mixed-feature contestations drawn from all "
     "model features, escalation "
     f"falls from {m('german','E4_mixed','escalation_pct'):.1f}/"
     f"{m('heloc','E4_mixed','escalation_pct'):.1f}/{m('taiwan','E4_mixed','escalation_pct'):.1f}% "
     f"to {m('german','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('heloc','E4_band_artifact','mixed','escalation_pct'):.1f}/"
     f"{m('taiwan','E4_band_artifact','mixed','escalation_pct'):.1f}% on German Credit, FICO HELOC "
     "and Taiwan Default respectively. Second, the artifact is made leakage-minimal and cutoff-free. "
     "Certificates carry decision bands rather than raw scores, supported by a proof of equal "
     "decision power, a proof that the artifact leaks no more than its own answer channel, and an "
     "information-theoretic lower bound showing that any deterministic sound responder with equal "
     "coverage must disclose the same band map. Certificate placement receives a theory of its own, "
     "namely submodular coverage with a greedy (1-1/e) guarantee and an O(1/k) escalation law. "
     "Scorer monotonicity is proven statically for all eighty shipped models, and box soundness is "
     "additionally machine-checked in Lean 4. Across four credit datasets (three real, AUC 0.736-0.797), ten "
     "seeds, Holm-corrected paired tests and effect sizes exceeding d = 5, no unsound automatic "
     f"decision was observed in {GRAND['evaluations']:,} tested evaluations. Artifact-generation "
     f"overhead is {TIMING['overhead_p95_ms']['median']:.1f} ms at the 95th percentile (median of "
     "five runs) and contest-time re-decision remains sub-millisecond. Three banking products run "
     "at portfolio scale through the identical pipeline. Three negative results are reported "
     "alongside the positive ones: a global box mesh that does not scale, a witness-cache index "
     "that does not hit, and a proposed robustness bound that is false. They are included because "
     "a reader cannot calibrate the positive results without them. The pre-registered expert-panel study and any deployment remain not done "
     "and are not claimed.")
para("Keywords: contestability, algorithmic recourse, model extraction, monotone models, interval "
     "bound propagation, box certificates, leakage lower bound, Lean 4, regulated AI, credit "
     "decisioning.", italic=True)

# Contents pages -- these populate automatically on the second pdflatex pass
if IS_PES:
    # Exemplar-style content footer: department left, period centre, page right.
    doc.body.append(
        "\n\\def\\ps@pesfoot{\\def\\@oddhead{}\\def\\@evenhead{}"
        "\\def\\@oddfoot{\\footnotesize Dept.\\ of CSE\\hfil "
        + LB.tex(PERIOD) +
        "\\hfil\\thepage}\\let\\@evenfoot\\@oddfoot}\n\\pagestyle{pesfoot}\n")
doc.body.append("\n\\clearpage\n\\tableofcontents\n"
                "\\clearpage\n\\listoffigures\n"
                "\\clearpage\n\\phantomsection\\addcontentsline{toc}{section}{List of Tables}"
                "\\section*{List of Tables}\\@starttoc{lot}\n")

# ============================ CHAPTERS ========================================
doc.add_heading("1  INTRODUCTION", level=1)
doc.add_heading("1.1  Background", level=2)
para("An automated adverse credit decision is among the highest-stakes interactions a person has "
     "with an algorithmic system, yet the affected applicant rarely receives a precise, actionable, "
     "verifiable account of what would change the outcome. Regulators require adjacent protections: "
     "RBI Digital Lending Guidelines Section 6 [cite:24] a grievance-redressal channel, EU AI Act Article 86 [cite:25] a "
     "right to explanation, and the US FCRA/ECOA adverse-action regime [cite:23] a notice of reasons. None of "
     "them specifies a decision-time contestation mechanism, and none should be read as mandating "
     "the particular design proposed here.")
doc.add_heading("1.2  Relation to Project Phase - 1" if IS_PES
                else "1.2  Relation to the Graded M.Tech Phases", level=2)
para("Project Phase 1 delivered and evaluated the RegContest vertical slice on disclosed synthetic "
     "data: gated artifact emission bound clause-by-clause to RBI Section 6, Ed25519 signing with "
     "Merkle selective disclosure, a graded drift detector, and a re-decisioning runtime with a "
     "soundness theorem over a monotone re-decidable region. An expert review of the resulting "
     "paper identified two structural limitations: the sound region covered only "
     "monotone-directional features, and signed score certificates constituted a model-extraction "
     "oracle. Phase 2 answers both on real public credit data: box certificates remove the "
     "monotonicity restriction, and cutoff-free band artifacts close the extraction channel. This "
     "report documents that work."
     if IS_PES else
     "Project Phases 1 and 2 delivered and evaluated the RegContest vertical slice on disclosed "
     "synthetic data: gated artifact emission bound clause-by-clause to RBI Section 6, Ed25519 "
     "signing with Merkle selective disclosure, a graded drift detector, and a re-decisioning "
     "runtime with a soundness theorem over a monotone re-decidable region. That record is "
     "submitted, graded and frozen. A hostile expert review of the resulting paper identified two "
     "structural limitations: the sound region covered only monotone-directional features, and "
     "signed score certificates constituted a model-extraction oracle. The IEEE research track, "
     "isolated in the repository under ieee/ so that the graded record is untouched, was created to "
     "answer both on real public credit data. This report documents that work.")
doc.add_heading("1.3  Problem Statement", level=2)
para("Design and evaluate a decision-time contestability mechanism whose automatic re-decisions are "
     "provably sound without model access at contest time, whose disclosure is provably minimal for "
     "the coverage it provides, and whose guarantees survive contact with real credit data, "
     "adversarial contestation distributions, and its own component ablations.")
doc.add_heading("1.4  Objectives", level=2)
table(["#", "Objective", "Status"], [
    ["O1", "Remove the monotonicity restriction from sound re-decisioning", "Achieved - box certificates (Ch. 4, 6)"],
    ["O2", "Bound and minimise what the artifact discloses", "Achieved - cutoff-free band artifacts + leakage bounds"],
    ["O3", "Give the certificate budget a placement theory", "Achieved - submodular greedy, O(1/k) law"],
    ["O4", "Prove the scorer assumption rather than sample it", "Achieved - static verifier; box soundness in Lean 4"],
    ["O5", "Evaluate on real public credit data with statistics", "Achieved - 4 datasets, 10 seeds, Holm + effect sizes"],
    ["O6", "Establish deployability at concurrency", "Partially - single-host curve; no pilot"],
    ["O7", "Human-subject validation of contestability", "NOT DONE - pre-registered only, stated as such"],
])
tcaption("Table 1.1: Phase objectives and verified status.")
doc.add_heading("1.5  Scope of the Project", level=2)
para("In scope: the decision-and-contest pipeline for three retail banking products (personal loan, card-limit change, overdraft) driven by declarative manifests; band and box certificates, the recourse-drift guard, Merkle selective disclosure and per-agent provenance; and the full measurement programme over four credit datasets (one disclosed synthetic, three public) at ten seeds per configuration, with every reported number traced to a committed run. Out of scope, and stated as such wherever relevant: bank deployment or pilot integration, the pre-registered expert-panel study E7 (designed, not run), zero-knowledge disclosure predicates, and production-grade serving infrastructure. Section 8.2 lists the non-claims exhaustively.")
doc.add_heading("1.6  Organisation of the Report", level=2)
para("Chapter 2 surveys the literature. Chapter 3 gives the system requirement specification. "
     "Chapter 4 presents the methodology and the full formal development with complete proofs. "
     "Chapter 5 details the implementation. Chapter 6 reports all measured results, including the "
     "negative results. Chapter 7 discusses their significance and limits. Chapter 8 concludes and "
     "sets out future work. Appendices A-J carry the artifact schema, the mechanised proof source, "
     "per-seed results, data cards, the unrun pre-registration, the claims ledger, reproduction "
     "commands, the threat model, the test suite and the core source listings.")

doc.add_heading("2  LITERATURE SURVEY", level=1)
doc.add_heading("2.1  Bank-side Runtime Governance", level=2)
para("Runtime-governance frameworks for agentic and model-driven finance (Szpruch, Sudjianto et "
     "al. [cite:1]; the MI9 framework [cite:2]; governance-as-a-service [cite:3]; machine-readable policy cards [cite:4]; SR 11-7 model-risk practice) supervise "
     "institutions' models and agents, but are institution-facing: none emits a customer-facing, "
     "decision-bound artifact.")
doc.add_heading("2.2  Contestability Theory and Measurement", level=2)
para("The contestability-assessment line scores deployed systems post hoc [cite:5]; Leofante et al. [cite:6] argue "
     "contestable AI needs computational argumentation; Schmude et al. [cite:7] connect explainability and "
     "contestability in public-sector regulation. None enacts contestation inside the decision loop.")
doc.add_heading("2.3  Recourse and Its Fragility", level=2)
para("Counterfactual explanation (Wachter et al. [cite:9]), actionable recourse (Ustun et al. [cite:10]), DiCE "
     "(Mothilal et al. [cite:11]) and the recourse survey literature [cite:12] supply the recourse vocabulary. Its "
     "fragility under model and policy change is documented (ROAR [cite:13]; Rawal et al. [cite:14]; De Toni et al. [cite:8], "
     "'time can invalidate algorithmic recourse'). This is the failure mode that RegContest's drift "
     "guard operationalises and that this phase's DiCE experiment reproduces (39-45% silent "
     "invalidation on real data).")
doc.add_heading("2.4  Model Extraction via Explanations", level=2)
para("Tramer et al. [cite:15] extract models from prediction APIs; Milli et al. [cite:16] from explanations; Aivodji "
     "et al. [cite:17] specifically from counterfactual explanations. This strand motivates the leakage "
     "treatment: no prior contestability proposal engages it.")
doc.add_heading("2.5  Monotone and Verified Models", level=2)
para("Monotone classification (Daniels and Velikova [cite:18]), counterexample-guided monotonicity "
     "verification (COMET [cite:19]), and constructive constraints in XGBoost/LightGBM [cite:20] supply the dominance "
     "machinery. The box certificates in this phase are interval bound propagation specialised to "
     "tree ensembles, where the per-tree bound is exact, which is the property that makes "
     "certificates usefully tight.")
doc.add_heading("2.6  Summary of the Gap", level=2)
para("RegContest remains, to the best of our knowledge, the only system that is simultaneously "
     "customer-facing, regulation-bound, runtime-enforced, provably sound in re-decision, and "
     "analysed for leakage. After this phase it is also the only one whose sound region does not "
     "require monotonicity.")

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
    "FR1 - Every decision co-emits a signed, self-contained contestability artifact; emission is refused if any gate (derivation completeness, regulation coverage) fails.",
    "FR2 - The artifact carries band certificates (decision bands, never raw scores) and box certificates (feature boxes with a certified band); it carries no numeric cutoffs.",
    "FR3 - A contest-time runtime answers proposed changes from the artifact alone, with no model import, or escalates.",
    "FR4 - A drift detector grades artifacts valid/degraded/stale against the live deployment and refuses stale replay.",
    "FR5 - Signature verification rejects any tampered artifact before re-decision.",
    "FR6 - The pipeline is manifest-driven: new banking products are added by declaration, not code changes.",
])
doc.add_heading("3.5  Non-Functional Requirements", level=2)
bullets([
    f"NFR1 (hard) - Zero unsound automatic decisions. Verified: {GRAND['unsound']} in {GRAND['evaluations']:,} evaluations.",
    f"NFR2 - Artifact-generation overhead within a 100 ms p95 budget. Measured: {TIMING['overhead_p95_ms']['median']:.1f} ms (median of five runs).",
    "NFR3 - Contest-time re-decision sub-millisecond at p95 from the artifact alone. Measured: at most 0.73 ms.",
    "NFR4 - All results reproducible from committed, seeded runs via a one-command artifact.",
])
doc.add_heading("3.6  Hardware Requirements", level=2)
para("The system has no specialised hardware dependency. Every committed run in this report was produced on a single consumer-grade x86-64 workstation: Intel Core i5-7300U (2 cores / 4 threads, 2.60 GHz), 8 GB RAM, no GPU - the scorers are gradient-boosted tree ensembles trained and evaluated on CPU. Any 64-bit machine with at least 4 GB of free memory reproduces the evaluation; the 500-client load test additionally ran 4 uvicorn worker processes on the same host.")
doc.add_heading("3.7  Software Requirements", level=2)
para("Python 3.10 with the dependency set pinned exactly in requirements.lock.txt (committed with this submission). Key components: xgboost 3.2.0 and lightgbm 4.7.0 (scorers), scikit-learn 1.7.2, numpy 2.2.6, pandas 2.3.3 and scipy 1.15.3 (data handling and statistics), cryptography 49.0.0 (Ed25519 signatures and SHA-256 Merkle commitments), fastapi 0.140.13 with uvicorn 0.51.0 (the serving surface), dice-ml 0.12 (the recourse baseline), matplotlib 3.10.9 (figures) and pytest 9.1.1 (the 34-test suite). The box-soundness proof additionally builds with Lean 4 (core only, no Mathlib). The implementation is OS-portable; the committed runs used Windows 10.")
doc.add_heading("3.8  Assumptions and Constraints", level=2)
para("A1: derivation completeness (the artifact pins every input). A2: hard policy clauses are "
     "monotone threshold predicates. A3: the scorer is monotone on the declared subset F_mu - "
     "enforced in training and proven statically per shipped model (Chapter 4); box certificates do "
     "not require A3. A4: the decision rule is monotone in the score. Constraint: evaluation uses "
     "synthetic and public credit data; no production data was available or used.")
doc.add_heading("3.9  Test Case Specification", level=2)
para("The property suite comprises 34 tests: tamper detection, emission-gate refusals, drift "
     "blocking, Merkle round-trip and forgery rejection, monotonicity-verifier positive and "
     "negative controls, box-bound soundness on sampled boxes and exactness on point boxes, and "
     "randomised oracle checks. Statement coverage is 80% overall and 82% on the re-decision core. "
     "All 34 tests pass.")

# Chapter 4 -- full formal development (shared with the docx build)
sections.ch4_formal(H, D)

doc.add_heading("5  IMPLEMENTATION", level=1)
doc.add_heading("5.1  Modules Added or Extended This Phase", level=2)
table(["Module", "Purpose"], [
    ["regcontest/boxbounds.py", "Exact per-tree interval propagation over boxes; slab/cube certificate generation; global-mesh feasibility study"],
    ["regcontest/placement.py", "Band certificates; uniform, greedy and robust placement"],
    ["regcontest/verify_monotone.py", "Static split-local monotonicity verifier (XGBoost + LightGBM)"],
    ["regcontest/redecision.py", "Band-certificate and box-certificate decision paths (cutoff-free artifacts)"],
    ["regcontest/counterfactual.py", "Batched ray search + analytic policy prefilter (identical witnesses, about 12x faster)"],
    ["regcontest/datasets.py", "German Credit, FICO HELOC, Taiwan Default loaders with data cards"],
    ["scripts/eval_ieee.py", "Four-dataset, ten-seed master harness with statistics"],
    ["theory/BoxSoundness.lean", "Mechanised proof of Theorem 4.1"],
])
tcaption("Table 5.1: Implementation surface (IEEE track, all inside ieee/).")
doc.add_heading("5.2  Engineering Findings Fixed This Phase", level=2)
bullets([
    "Emission-gate refusals surfaced as HTTP 500 instead of 422 in the service layer - found by our own load test, fixed.",
    "The single-run evaluation harness iterated a Python set, making its figures vary by about 2 points between processes under hash randomisation - fixed by sorting; the multi-seed results were never affected.",
    "The witness-search optimisation was verified semantically exact: witness sets before and after are identical on all 257 rejected applications tested.",
])
doc.add_heading("5.3  Reproducibility", level=2)
para("A Docker image and a one-command script (ieee/artifact/reproduce.sh) regenerate every run; "
     "dataset downloaders fetch licensed data rather than redistributing it; a consistency checker "
     "compares every figure the conference paper cites against the committed runs and fails on "
     "drift. Timing figures are medians of five runs with the observed range reported.")

doc.add_heading("6  RESULTS", level=1)
doc.add_heading("6.1  Datasets and Models", level=2)
table(["Dataset", "Rows", "Features", "|F_mu|", "Test AUC (mean [95% CI])"], [
    [LBL[d], ROWS[d], len(R["datasets"][d]["spec"]["features"]),
     f"{len(R['datasets'][d]['spec']['f_mu'])} ({R['datasets'][d]['spec']['f_mu_share_of_model_features']}%)",
     f"{m(d,'auc'):.3f} [{agg(d,'auc')['ci95'][0]:.3f}, {agg(d,'auc')['ci95'][1]:.3f}]"] for d in DS])
tcaption("Table 6.1: Datasets (German Credit [cite:28], FICO HELOC [cite:27], Taiwan Default [cite:26]). Monotonicity of all 80 trained models (40 XGBoost, 40 LightGBM) is "
         "statically proven rather than sampled.")

doc.add_heading("6.2  Escalation and the Core Guarantee", level=2)
figure(D["F_ESC"], "Figure 6.1: Escalation on the random battery - witness mode, dominance "
                   "certificates, and the band+box artifact (10 seeds).")
para(f"Across every battery, placement, cutoff regime, model family and dataset "
     f"({GRAND['evaluations']:,} guarantee-mode evaluations), the number of unsound automatic decisions is "
     f"{GRAND['unsound']} (Wilson 95% upper bound 0.213% per battery). Witness-to-certificate "
     "reductions are significant at Holm-adjusted p below 1e-7 with Cohen's d between 5.0 and 13.8.")
table(["Dataset", "Witness", "Dominance certs", "Band+box artifact", "Unsound"], [
    [LBL[d], f"{m(d,'E4_random','witness','escalation_pct'):.1f}%",
     f"{m(d,'E4_random','certificates','escalation_pct'):.1f}%",
     f"{m(d,'E4_band_artifact','random','escalation_pct'):.1f}%", "0"] for d in DS])
tcaption("Table 6.2: Escalation by construction, random battery (10-seed means).")

doc.add_heading("6.3  Breaking the Non-Monotone Floor", level=2)
figure(D["F_BOX"], "Figure 6.2: Mixed-feature escalation - dominance certificates alone versus the "
                   "band+box artifact (10 seeds, 95% CIs).")
table(["Dataset", "Non-F_mu share of contests", "Dominance only", "With box certificates"], [
    [LBL[d], f"{m(d,'E4_mixed','non_mu_share_pct'):.1f}%",
     f"{m(d,'E4_mixed','escalation_pct'):.1f}%",
     f"{m(d,'E4_band_artifact','mixed','escalation_pct'):.1f}%"] for d in DS])
tcaption("Table 6.3: The coverage limit of the monotone region, and its removal.")

doc.add_heading("6.4  Leakage and Extraction", level=2)
figure(D["F_EXT"], "Figure 6.3: Extraction surrogate fidelity by leak channel, global and local "
                   "(10 seeds, 95% CIs).")
table(["Dataset", "Raw certs", "Band certs", "Answers only", "Oracle queries"], [
    [LBL[d], f"{m(d,'extraction','fidelity_raw_certs_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_band_certs_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_answers_only_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_oracle_queries_pct'):.1f}%"] for d in DS])
tcaption("Table 6.4: Global extraction fidelity by channel. On real data the certificate channel is "
         "weaker than equal-budget oracle access.")
figure(D["F_FRONT"], "Figure 6.4: The measured contestability-confidentiality frontier, geometry "
                     "side channel included; stars mark the band+box artifact.")

doc.add_heading("6.5  Ablations", level=2)
table(["Component removed", "Guarantee that breaks", "Measured consequence"], [
    ["Drift guard", "Stale promises replayed", "55 unsound replays (guard on: 4,800/4,800 escalate)"],
    ["Signature verification", "Tampered certificates honoured", "373 unsound decisions (on: 1,200/1,200 escalate)"],
    ["Certificates", "Region collapses to witnesses", "Escalation returns to 89-100%"],
    ["Box certificates", "Non-monotone coverage lost", "Mixed-battery escalation returns to 36-82%"],
])
tcaption("Table 6.5: Component ablations. Removing any single mechanism breaks a named property.")

doc.add_heading("6.6  Baseline Comparison (DiCE)", level=2)
para("DiCE [cite:11] served post hoc on the same rejected applications produces numeric counterfactuals and "
     "is fully valid on the easy synthetic condition, but validity collapses on real data (21% "
     "German, 68% HELOC, 7% Taiwan) and 39-45% of its valid real-data recourse silently invalidates "
     "under a modest policy tightening. The artifact's guard escalates 100% of stale replays, so its "
     "failure mode is a re-notification rather than a promise that no longer holds.")

# Chapter 6 detail + Chapter 7 discussion (shared with the docx build)
sections.ch6_extra(H, D)
sections.ch7_discussion(H, D)

doc.add_heading("8  CONCLUSION AND FUTURE WORK", level=1)
doc.add_heading("8.1  Conclusion", level=2)
para("Contestability-by-construction is now supported by four results. Exact box bounds free the "
     "sound region from monotonicity. The artifacts provably disclose nothing beyond their own "
     "answers, and the coverage-disclosure trade-off is measured as a frontier. Placement carries "
     f"optimality and robustness guarantees. Finally, {GRAND['evaluations']:,} adversarially "
     "sampled evaluations on four datasets, three products and two model families produced no "
     "unsound automatic decision.")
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
    "Execute the pre-registered expert-panel study (ethics clearance, 20-40 practitioners; calendar-bound).",
    "Secure a shadow-mode bank pilot or regulatory-sandbox deployment with pre-registered operational metrics.",
    "Mechanise the leakage and placement theorems over the reals in Mathlib.",
    "Find a certificate geometry beyond local slabs and cubes: the global alternative is provably exponential, so this calls for a new idea rather than more depth.",
    "Non-tree scorers: interval bound propagation over ReLU networks (sound but looser boxes) and conformal boxes as a labelled weaker guarantee class.",
])

doc.add_heading("BIBLIOGRAPHY", level=1)
REFS = [
    "L. Szpruch, A. Sudjianto, T. Bhatti and G. Ang, \u201cScalable runtime governance for agentic AI in financial services,\u201d SSRN working paper 6567199, Apr. 2026.",
    "C. L. Wang, T. Singhal, A. Kelkar and J. Tuo, \u201cMI9: An integrated runtime governance framework for agentic AI,\u201d arXiv:2508.03858, 2025.",
    "S. Gaurav, J. Heikkonen and J. Chaudhary, \u201cGovernance-as-a-service: A multi-agent framework for AI system compliance and policy enforcement,\u201d arXiv:2508.18765, 2025.",
    "J. Mavracic, \u201cPolicy cards: Machine-readable runtime governance for autonomous AI agents,\u201d arXiv:2510.24383, 2025.",
    "C. Moreira et al., \u201cExplainable AI systems must be contestable: Here's how to make it happen,\u201d arXiv:2506.01662, 2025.",
    "F. Leofante et al., \u201cContestable AI needs computational argumentation,\u201d arXiv:2405.10729, 2024.",
    "T. Schmude, M. Yurrita, K. Alfrink, T. Le Goff and S. Tschiatschek, \u201cTwo means to an end goal: Connecting explainability and contestability in the regulation of public sector AI,\u201d arXiv:2504.18236, 2025.",
    "G. De Toni, S. Teso, B. Lepri and A. Passerini, \u201cTime can invalidate algorithmic recourse,\u201d arXiv:2410.08007, 2024.",
    "S. Wachter, B. Mittelstadt and C. Russell, \u201cCounterfactual explanations without opening the black box,\u201d Harvard Journal of Law and Technology, vol. 31, no. 2, 2018.",
    "B. Ustun, A. Spangher and Y. Liu, \u201cActionable recourse in linear classification,\u201d Proc. ACM FAT*, 2019.",
    "R. K. Mothilal, A. Sharma and C. Tan, \u201cExplaining machine learning classifiers through diverse counterfactual explanations,\u201d Proc. ACM FAT*, 2020.",
    "A.-H. Karimi, G. Barthe, B. Scholkopf and I. Valera, \u201cA survey of algorithmic recourse,\u201d ACM Computing Surveys, vol. 55, no. 5, 2022.",
    "S. Upadhyay, S. Joshi and H. Lakkaraju, \u201cTowards robust and reliable algorithmic recourse,\u201d Proc. NeurIPS, 2021.",
    "K. Rawal, E. Kamar and H. Lakkaraju, \u201cAlgorithmic recourse in the wild,\u201d arXiv:2012.11788, 2020.",
    "F. Tramer, F. Zhang, A. Juels, M. K. Reiter and T. Ristenpart, \u201cStealing machine learning models via prediction APIs,\u201d Proc. USENIX Security, 2016.",
    "S. Milli, L. Schmidt, A. D. Dragan and M. Hardt, \u201cModel reconstruction from model explanations,\u201d Proc. ACM FAT*, 2019.",
    "U. Aivodji, A. Bolot and S. Gambs, \u201cModel extraction from counterfactual explanations,\u201d arXiv:2009.01884, 2020.",
    "H. Daniels and M. Velikova, \u201cMonotone and partially monotone neural networks,\u201d IEEE Trans. Neural Networks, vol. 21, no. 6, 2010.",
    "A. Sivaraman, G. Farnadi, T. Millstein and G. Van den Broeck, \u201cCounterexample-guided learning of monotonic neural networks,\u201d Proc. NeurIPS, 2020.",
    "T. Chen and C. Guestrin, \u201cXGBoost: A scalable tree boosting system,\u201d Proc. ACM SIGKDD, 2016.",
    "G. L. Nemhauser, L. A. Wolsey and M. L. Fisher, \u201cAn analysis of approximations for maximizing submodular set functions - I,\u201d Mathematical Programming, vol. 14, 1978.",
    "A. Krause, H. B. McMahan, C. Guestrin and A. Gupta, \u201cRobust submodular observation selection,\u201d JMLR, vol. 9, 2008.",
    "Consumer Financial Protection Bureau, Circular 2022-03, May 2022.",
    "Reserve Bank of India, Guidelines on Digital Lending, Section 6, Sep. 2022 (updated 2024-25).",
    "European Parliament and Council, Regulation (EU) 2024/1689 (Artificial Intelligence Act), Articles 14 and 86, 2024.",
    "I.-C. Yeh and C.-h. Lien, \u201cThe comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients,\u201d Expert Systems with Applications, vol. 36, no. 2, 2009.",
    "FICO, Explainable Machine Learning Challenge (HELOC dataset), 2018.",
    "H. Hofmann, Statlog (German Credit Data), UCI Machine Learning Repository, 1994.",
]
doc.body.append("\\begin{enumerate}\\setlength{\\itemsep}{2pt}\\sloppy\n")
for _bi, r in enumerate(REFS, start=1):
    doc.body.append("  \\item\\hypertarget{bibref:%d}{} %s\n" % (_bi, LB.tex(r)))
doc.body.append("\\end{enumerate}\n")

# Appendices (shared with the docx build)
sections.appendices(H, D)

doc.body.append("\n\\end{document}\n")

# ============================ COMPILE =========================================
tex_path = os.path.join(BUILD, "report.tex")
with open(tex_path, "w", encoding="utf-8") as fh:
    fh.write(LB.PREAMBLE.replace("\\begin{document}",
                                 "\\makeatletter\n\\begin{document}"))
    fh.write(doc.render())

unmapped = LB.audit()
if unmapped:
    print("WARNING unmapped characters (rendered as '?'):", unmapped)

for i in (1, 2, 3):
    r = subprocess.run([XELATEX, "-interaction=nonstopmode", "-halt-on-error",
                        "report.tex"], cwd=BUILD, capture_output=True, text=True)
    if r.returncode != 0 and i == 1:
        tail = "\n".join(r.stdout.splitlines()[-30:])
        raise SystemExit("xelatex failed:\n" + tail)

pdf = os.path.join(BUILD, "report.pdf")
if not os.path.exists(pdf):
    raise SystemExit("no PDF produced")
target = (os.path.join(os.path.dirname(IEEE),
                       "RegContest-Phase2-ESA-Submission",
                       "PES2PGE24DS217_Phase2_Final_Report_PES_v2.pdf")
          if IS_PES else
          os.path.join(OUTDIR, "RegContest_Phase2_Report_Detailed_IEEE_v2.pdf"))
shutil.copyfile(pdf, target)
print("Saved ->", target)
