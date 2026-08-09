# Builds the Word (.docx) version of the FINAL Phase-1 ESA report — a faithful
# transcription of the LaTeX report RegContest-Phase1/phase1-report/overleaf/main.tex
# (same title page, Fourth-Semester certificate, declaration, acknowledgement,
# abstract, chapters 1-7, tables, figures and bibliography). All numbers are the
# measured Phase-1 results already fixed in the reviewed report; nothing is
# recomputed here so the DOCX matches the compiled PDF exactly.
#
# Run with the slice venv python (has python-docx):
#   regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_phase1_final_report_docx.py

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "RegContest-Phase1", "phase1-report", "overleaf")
OUT = os.path.join(ROOT, "RegContest-Phase1", "phase1-report", "RegContest_Phase1_Final_Report.docx")

STUDENT = "Vijay Hegde"
SRN = "PES2PGE24DS217"
GUIDE = "Dr. Pulkit Dwedi"
PERIOD = "January – June 2026"
TITLE = "RegContest: Contestability-by-Construction for Regulated Banking AI"

doc = Document()
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)
for s in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[s].font.color.rgb = RGBColor(0x0F, 0x24, 0x47)

for nm in ("TableCaption", "FigureCaption"):
    st = doc.styles.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
    st.base_style = doc.styles["Normal"]
    st.font.size = Pt(9); st.font.italic = True

sec = doc.sections[0]
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
run._r.append(fld)


def para(text="", align=None, bold=False, italic=False, size=None, after=6, before=0):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    return p


def bullets(items, style="List Bullet"):
    for it in items:
        doc.add_paragraph(it, style=style)


def numbered(items):
    for it in items:
        doc.add_paragraph(it, style="List Number")


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val)); r.font.size = Pt(10)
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


def figure(path, caption_text, width=6.0):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    p2 = doc.add_paragraph(caption_text, style="FigureCaption")
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(10)


def field(instr, placeholder):
    p = doc.add_paragraph()
    r = p.add_run()
    fl = OxmlElement("w:fldSimple"); fl.set(qn("w:instr"), instr)
    t = OxmlElement("w:t"); t.text = placeholder
    fl.append(t); r._r.append(fl)

# ============================ TITLE PAGE ======================================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(os.path.join(SRC, "pes_logo.png"), width=Inches(0.9))
para("Dissertation on", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10)
para("“" + TITLE + "”", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=17, after=16)
para("Submitted in partial fulfilment of the requirements for the award of degree of",
     WD_ALIGN_PARAGRAPH.CENTER, size=11, after=4)
para("Master of Technology", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=0)
para("in", WD_ALIGN_PARAGRAPH.CENTER, size=11, after=0)
para("Data Science", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=10)
para("Project Phase – 1", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Submitted by:", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=4)
para(STUDENT, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para(SRN, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=16)
para("Under the guidance of", WD_ALIGN_PARAGRAPH.CENTER, after=4)
para(GUIDE, WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("Project Guide, PES University", WD_ALIGN_PARAGRAPH.CENTER, after=16)
para(PERIOD, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=16)
para("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=0)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("Electronic City, Hosur Road, Bengaluru – 560 100, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9)
doc.add_page_break()

# ============================ CERTIFICATE =====================================
para("CERTIFICATE", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para("This is to certify that the dissertation entitled "
     f"“{TITLE}” is a bonafide work carried out by {STUDENT} ({SRN}) in partial fulfilment "
     "for the completion of Fourth Semester Project Phase – 1 in the Program of Study – Master of "
     "Technology in Data Science under the rules and regulations of PES University, Bengaluru "
     "during the period Jan. 2026 – Jun. 2026.", after=40)
para(GUIDE, WD_ALIGN_PARAGRAPH.RIGHT, after=0)
para("Project Guide", WD_ALIGN_PARAGRAPH.RIGHT, after=0)
doc.add_page_break()

# ============================ DECLARATION =====================================
para("DECLARATION", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I hereby declare that the Project Phase – 1 entitled “{TITLE}” has been carried out under "
     f"the guidance of {GUIDE} and submitted in partial fulfilment of the course requirements for "
     "the award of the degree of Master of Technology in Data Science of PES University, Bengaluru "
     f"during the academic semester {PERIOD}. The matter embodied in this report has not been "
     "submitted to any other university or institution for the award of any degree.", after=40)
para(f"{STUDENT} ({SRN})", after=2)
para("Place: Bengaluru", after=2)
para("Date:", after=2)
doc.add_page_break()

# ============================ ACKNOWLEDGEMENT =================================
para("ACKNOWLEDGEMENT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para(f"I would like to express my gratitude to {GUIDE}, my project guide, for his continuous "
     "guidance and support. I am also thankful to the project coordinators of the M.Tech "
     "(Data Science) programme, run jointly by PES University and Great Learning, for their help "
     "throughout the process. I take this opportunity to thank the Chairperson of the Department "
     "of CSE, PES University, for the support and guidance. I am grateful to the Dean of Faculty "
     "and the university leadership for the opportunities provided. Finally, I extend heartfelt "
     "thanks to my family and friends for their constant support.", after=10)
doc.add_page_break()

# ============================ ABSTRACT ========================================
para("ABSTRACT", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=16, before=10)
para("Banking decisions made by artificial-intelligence systems are contestable in law but not in "
     "mechanism. When an automated system rejects a retail loan application, the affected customer "
     "typically receives a generic notification and enters a manual grievance process whose "
     "resolution may take roughly two weeks, during which even the institution cannot readily "
     "reconstruct the precise reasons for the decision. Regulatory instruments — the Reserve Bank "
     "of India's Guidelines on Digital Lending (Section 6), Article 86 of the EU AI Act, and the "
     "US Fair Credit Reporting Act — assert a right to contest such decisions, yet none prescribes "
     "a technical pattern by which contestability can be enacted efficiently at the moment a "
     "decision is made. This work proposes RegContest, a runtime framework in which every decision "
     "co-emits a self-contained, machine-verifiable contestability artifact comprising minimal "
     "counterfactual flip-conditions, the bound policy clauses (traced to regulation), a "
     "pre-computed appeal path with service-level commitments, and a typed causal derivation tree. "
     "The central contribution is a re-decisioning runtime that computes a customer's re-decision "
     "from the artifact alone, without re-invoking the original model, together with a formal "
     "characterisation of the re-decidable region over which this re-decision is provably "
     "consistent with the full decision pipeline, and a guarantee that the runtime escalates "
     "rather than emits an unsound decision outside that region. Soundness is obtained by "
     "exploiting the monotone structure of hard credit-policy predicates and by training the "
     "scoring model under monotonicity constraints. Phase-1 delivers a locked artifact schema, a "
     "runnable reference implementation for Indian retail personal-loan adjudication on a "
     "disclosed synthetic dataset, a clause-level RBI §6 mapping enforced in code, the soundness "
     "theorem with a proof sketch, and an evaluation. On the synthetic data, the system attains "
     "artifact-generation overhead of 79.795 ms at the 95th percentile (within the 100 ms budget), "
     "100% agreement with a full-pipeline oracle for in-region contestations, 0 unsound automatic "
     "decisions across 654 random contestations, and 100% RBI §6 coverage. Production performance "
     "is not claimed.", after=10)
para("Keywords: contestability, algorithmic recourse, regulated AI, counterfactual explanations, "
     "model risk management, RBI Digital Lending Guidelines, credit decisioning.", italic=True)
doc.add_page_break()

# ============================ TOC / LISTS =====================================
para("TABLE OF CONTENTS", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \o "1-3" \h \z \u', "Right-click and choose 'Update Field' to generate the Table of Contents.")
doc.add_page_break()
para("LIST OF FIGURES", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \h \z \t "FigureCaption,1"', "Right-click and choose 'Update Field' to generate the List of Figures.")
doc.add_page_break()
para("LIST OF TABLES", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=12)
field(r'TOC \h \z \t "TableCaption,1"', "Right-click and choose 'Update Field' to generate the List of Tables.")
doc.add_page_break()

# ============================ CH 1 INTRODUCTION ===============================
doc.add_heading("1  Introduction", level=1)
para("Automated adverse credit decisions are among the highest-stakes interactions an individual "
     "has with an algorithmic system. A rejection shapes access to housing, education, and "
     "economic mobility, yet the affected person is rarely given a precise, actionable account of "
     "why the decision was reached or what would change it. In the prevailing operational pattern, "
     "a rejected applicant receives a generic notification, contacts a call centre whose agents "
     "cannot see the model's reasoning, files a grievance, and waits for a manual review whose "
     "typical horizon is on the order of two weeks. The institution incurs operational cost on "
     "each such case, and neither party learns what would actually have altered the outcome. This "
     "pattern intensifies as institutions adopt increasingly complex and prospectively agentic "
     "decisioning systems. Regulators have asserted a right to contest automated decisions — RBI "
     "Digital Lending Guidelines §6 [17], EU AI Act Article 86 [18], and the US FCRA "
     "adverse-action regime [19] — but none specifies a mechanism by which contestability is "
     "realised at the point of decision. This report introduces RegContest, a runtime framework "
     "that makes such decisions contestable by construction.")

doc.add_heading("1.1  Problem Statement", level=2)
para("There exists no published technical pattern that, at decision time in regulated retail "
     "credit, emits a self-contained structure enabling a customer to contest a decision and "
     "obtain a correct re-decision in bounded time without re-running the original model. The "
     "research problem is the constructibility and soundness of such a structure; the operational "
     "cost of the grievance loop is the motivation, not a claimed outcome of this work.")

doc.add_heading("1.2  Objectives", level=2)
bullets([
    "Design and lock a schema for a signed, self-contained contestability artifact co-emitted "
    "with every decision: minimal counterfactual flip-conditions, regulation-bound policy "
    "clauses, a pre-computed appeal path with service-level commitments, and a typed causal "
    "derivation tree.",
    "Build a re-decisioning runtime that serves a customer's re-decision from the artifact alone "
    "— without re-invoking the original model — and escalates every contestation it cannot "
    "decide soundly.",
    "Formally characterise the re-decidable region R(A) and prove soundness inside it (Theorem 1) "
    "and escalation completeness outside it (Theorem 2), under monotonicity assumptions enforced "
    "in the implementation.",
    "Bind the artifact clause-by-clause to Section 6 of the RBI Digital Lending Guidelines and "
    "enforce the mapping in code as an emission gate.",
    "Evaluate on a disclosed synthetic Indian retail-credit dataset: artifact-generation "
    "overhead, in-region soundness against a full-pipeline oracle, escalation completeness, and "
    "regulatory coverage.",
])

doc.add_heading("1.3  Scope of the Project", level=2)
para("Phase-1 covers a single use case (Indian retail personal-loan adjudication) and one "
     "regulation bound end-to-end (RBI Digital Lending Guidelines §6). Evaluation uses a "
     "disclosed, seeded synthetic dataset calibrated to plausible Indian retail-credit "
     "distributions; no production data is used and no production performance is claimed. "
     "Soundness is conditional on monotone hard policy predicates and a monotonicity-constrained "
     "scoring model (assumptions A1–A4, Chapter 4). Deployment is single-node; throughput at "
     "scale is out of scope for Phase-1. Region enlargement, drift detection, multi-agent flows, "
     "cryptographic verifiability, a second use case, and the user study are scoped to Phase-2 "
     "and are listed as future work in Chapter 7.")

doc.add_heading("1.4  Organization of the Report", level=2)
para("Chapter 2 surveys the literature and identifies the research gap. Chapter 3 specifies the "
     "system requirements. Chapter 4 presents the proposed methodology: the architecture, the "
     "artifact, the re-decisioning algorithm, and the formal results. Chapter 5 details the "
     "implementation. Chapter 6 reports and discusses the measured results. Chapter 7 concludes "
     "and outlines future work.")

# ============================ CH 2 LITERATURE SURVEY ==========================
doc.add_heading("2  Literature Survey", level=1)
para("The literature relevant to RegContest organises into five themes: bank-side runtime "
     "governance, policy specification and adverse-action explanation, contestability theory and "
     "measurement, recourse and counterfactual methods, and verifiability and adjacent "
     "governance. All summaries below are the author's own paraphrase of the cited works.")

doc.add_heading("2.1  Existing Systems", level=2)
para("Bank-side runtime governance. Sudjianto et al. [1] present the most developed published "
     "framework for runtime governance of agentic AI in financial services, spanning telemetry, "
     "authorisation, conformance, drift and containment. Wang et al. [2], in the MI9 framework, "
     "propose a six-component runtime safety architecture oriented toward the model-risk officer. "
     "Governance-as-a-service proposals [3] generalise such governance to multi-agent settings.")
para("Policy specification and explanation. Policy Cards [4] declare an institution's policies in "
     "machine-readable form with regulatory crosswalks. Earlier work on explaining adverse credit "
     "actions [5] addresses why a decision occurred.")
para("Contestability theory and measurement. The Contestability Assessment Score [6] scores "
     "contestability post-hoc across eight properties. Toni et al. [7] argue contestability "
     "requires explicit computational argumentation; Toni et al. [8] show recourse can be "
     "invalidated by drift over time. An empirical study of how individuals use explanations [9] "
     "finds that actionable counterfactuals are valued over feature attributions.")
para("Recourse and counterfactual methods. Counterfactual explanation was introduced by Wachter "
     "et al. [10]; Ustun et al. [11] formalise actionable recourse under feasibility constraints; "
     "Mothilal et al. [12] (DiCE) generate diverse counterfactuals for tabular models. The "
     "scoring model in this work uses gradient-boosted trees [13] trained under monotone "
     "constraints.")

doc.add_heading("2.2  Limitations of Existing Systems", level=2)
para("Two mature bodies of work flank the problem without closing it. Institution-side governance "
     "frameworks [1, 2, 3] produce strong runtime audit trails for the bank but no customer-facing "
     "artifact and no contestation mechanism. Contestability scholarship [6, 7] measures or "
     "theorises contestability after the fact rather than enacting it within a decision. Policy "
     "declarations [4] are static and unbound to specific runtime decisions; adverse-action "
     "explanations [5] carry no re-decision or service-level commitment; and counterfactual "
     "recourse methods [10, 11, 12] are techniques, not regulation-bound mechanisms — their "
     "outputs are not signed, not traced to named clauses, and not servable as a guaranteed "
     "re-decision. The empty cell — by-construction, customer-side, regulation-bound, soundly "
     "re-decidable contestability for retail credit — is the gap this project fills.")

doc.add_heading("2.3  Proposed Solution", level=2)
para("RegContest co-emits a signed contestability artifact with every decision. The artifact "
     "contains: (i) minimal counterfactual flip-conditions; (ii) the bound policy clauses that "
     "constrained the decision, each traced to a regulatory provision; (iii) a pre-computed "
     "appeal path linking submittable evidence to those counterfactuals with service-level "
     "commitments; and (iv) a typed causal derivation tree. A re-decisioning runtime then serves "
     "a customer's re-decision from the artifact alone, without re-invoking the model, over a "
     "precisely characterised region where monotonicity guarantees correctness, escalating "
     "elsewhere. The contribution is the artifact as a runtime mechanism and the soundness "
     "guarantee — not the reused explanation components.")

# ============================ CH 3 SRS ========================================
doc.add_heading("3  System Requirements Specification", level=1)
para("This chapter covers the system requirements, including hardware and software "
     "specifications necessary for the project.")

doc.add_heading("3.1  Hardware Requirements", level=2)
bullets([
    "Processor: x86-64, 4 logical CPUs, approximately 2 GHz (laptop class)",
    "RAM: 8 GB minimum",
    "Disk: approximately 1 GB for code, model and synthetic data",
])

doc.add_heading("3.2  Software Requirements", level=2)
bullets([
    "Operating System: Windows 10 / Linux (64-bit)",
    "Language: Python 3.10+",
    "Schema and validation: Pydantic 2.x",
    "Scoring model: XGBoost 2.x with monotone constraints (analytic monotone fallback)",
    "Artifact signing: cryptography library — Ed25519 (HMAC fallback)",
    "Service layer: FastAPI + Uvicorn",
    "Testing: pytest; Numerics: NumPy",
])

doc.add_heading("3.3  Functional Requirements", level=2)
bullets([
    "F1. Given an application, emit a decision (approved / manual_review / rejected).",
    "F2. Co-emit a signed, schema-valid contestability artifact with every decision.",
    "F3. Evaluate the FOIR hard policy clause and bind it to RBI §6 with traceable references.",
    "F4. For rejections, generate minimal counterfactual witnesses and a pre-computed appeal path.",
    "F5. Build a causal derivation tree and verify input-completeness before emission.",
    "F6. Serve a re-decision for an in-region contestation without re-invoking the model.",
    "F7. Escalate any out-of-region or adverse-direction contestation to manual review.",
    "F8. Refuse to emit an artifact if §6 coverage or derivation-completeness is incomplete.",
])

doc.add_heading("3.4  Non-Functional Requirements", level=2)
table(["ID", "Requirement", "Target"],
      [["N1", "Artifact-generation overhead (non-model) at p95", "< 100 ms"],
       ["N2", "End-to-end decision latency at p95", "< 250 ms"],
       ["N3", "In-region re-decision agreement with full-pipeline oracle", "100%"],
       ["N4", "Unsound automatic decisions outside the region", "0"],
       ["N5", "RBI §6 clause-to-field coverage on emitted artifacts", "100%"],
       ["N6", "Artifact integrity (tamper-evident)", "Ed25519 verify"]],
      widths=[0.6, 4.2, 1.6])
tcaption("Table 3.1  Non-functional requirements.")

doc.add_heading("3.5  Use Case Diagram", level=2)
figure(os.path.join(SRC, "use_case_diagram.png"), "Figure 3.1  Use Case Diagram", width=5.6)

# ============================ CH 4 METHODOLOGY ================================
doc.add_heading("4  Proposed Methodology", level=1)
para("This chapter explains the overall methodology, model architecture, data flow, and "
     "algorithms used.")

doc.add_heading("4.1  System Architecture", level=2)
figure(os.path.join(SRC, "system_architecture.png"), "Figure 4.1  System Architecture Diagram", width=5.8)
para("RegContest comprises nine components across three planes. Offline preparation: a seeded "
     "synthetic-data generator, feature engineering, a deterministic train/test split, "
     "monotonicity-constrained model training, and version pinning. Online serving: a Decision "
     "Generation service, a Policy Engine, a Causal Derivation Engine (with a completeness gate), "
     "a Counterfactual Engine, an Evidence Mapper, and an Artifact Assembler (with an RBI §6 "
     "gate, Ed25519 signing and an append-only audit store). Re-decisioning: a runtime that "
     "performs no model inference. A loan application is normalised into derived features "
     "including FOIR = (existing EMIs + proposed EMI) / monthly income. The model produces a "
     "score; the policy engine evaluates the hard FOIR clause. A hard-constraint violation "
     "rejects outright; otherwise the score is compared against approval and review cutoffs. The "
     "causal derivation tree is built and checked for completeness; for rejections, "
     "counterfactual witnesses and an appeal path are generated. The assembler maps the result "
     "to RBI §6, refuses to emit unless every required clause maps to a populated field, signs "
     "the artifact, and persists it.")

doc.add_heading("4.2  Algorithm or Model Description", level=2)
para("Re-decidable region. Let Fμ be the set of policy-relevant features carrying a monotone "
     "approval direction μ. The re-decidable region R(A) is the set of contested inputs that "
     "differ from the artifact's inputs only on features in Fμ, each moved in the approval "
     "direction, and that dominate a counterfactual witness verified at generation time. The "
     "re-decisioning runtime (Algorithm 6) is:")
numbered([
    "verify(A); x′ = apply(A.inputs, changes)",
    "for each changed feature f: if f ∉ Fμ or sign(Δf) ≠ μ(f): escalate",
    "re-evaluate monotone hard clauses analytically; if violated: rejected (sound)",
    "if x′ dominates a counterfactual witness: approved (sound, no model); else: escalate",
])
para("Formal contribution. Under assumptions A1 (derivation completeness), A2 (monotone hard "
     "threshold predicates), A3 (model monotone on Fμ, enforced by constrained training and "
     "grid-verified), and A4 (monotone decision rule), two results hold. Theorem 1 (Soundness on "
     "R(A)): for every contestation with x′ ∈ R(A), the runtime returns the full-pipeline "
     "decision without invoking the model. Theorem 2 (Escalation completeness): for every "
     "contestation outside R(A), the runtime escalates and never emits an unsupported automatic "
     "decision. Corollary: no unsound automatic decision is possible. The proof exploits the fact "
     "that, over a monotone region, a contestation that dominates a pre-computed counterfactual "
     "witness (verified to clear the cutoff at generation time) is guaranteed by monotonicity to "
     "also clear it — for the whole region, not a single point — which is what makes 'sound "
     "without re-invoking the model' non-trivial rather than circular. The scoring model is "
     "trained with per-feature monotone constraints aligned to the approval directions (income ↑, "
     "EMI ↓, CIBIL ↑, tenure ↑) and monotonicity is verified after training on a perturbation "
     "grid.")

doc.add_heading("4.3  Workflow Diagram", level=2)
figure(os.path.join(SRC, "workflow_diagram.png"),
       "Figure 4.2  Re-decisioning runtime workflow (no model access)", width=5.8)

# ============================ CH 5 IMPLEMENTATION =============================
doc.add_heading("5  Implementation Details", level=1)
para("This chapter provides details of the development process, programming languages used, "
     "tools and libraries, dataset descriptions, preprocessing steps, model building, and "
     "evaluation metrics.")

doc.add_heading("5.1  Development Environment", level=2)
para("The reference implementation is a self-contained Python (3.10+) package that runs "
     "end-to-end from a fresh clone; every dependency installs via pip without account creation "
     "or licensing. Development was on Windows 10 (64-bit) with the code equally runnable on "
     "Linux. Table 5.1 lists the software tools.")
table(["Task", "Library / Framework"],
      [["Schema and validation", "Pydantic 2.x"],
       ["Scoring model", "XGBoost 2.x (monotone constraints); analytic fallback"],
       ["Policy evaluation", "Inlined declarative bundle (OPA/Rego in the full build)"],
       ["Counterfactual generation", "Analytic monotone search (DiCE in the full build)"],
       ["Artifact signing", "cryptography — Ed25519 (HMAC fallback)"],
       ["Service layer", "FastAPI + Uvicorn"],
       ["Testing", "pytest (property-style soundness tests)"],
       ["Numerics / data", "NumPy; seeded synthetic generator"]],
      widths=[2.4, 4.0])
tcaption("Table 5.1  Software tools used in the implementation.")
para("The implementation modules map one-to-one to the report's algorithms: decision "
     "(Algorithm 1 — decision generation, also the evaluation oracle), assembler (Algorithms 2 "
     "and 7 — assemble, gate, sign, validate), counterfactual (Algorithm 3), evidence "
     "(Algorithm 4), derivation (Algorithm 5), redecision (Algorithm 6 — the re-decisioning "
     "runtime, which imports no model), plus policy, regulation, signing and service (FastAPI "
     "endpoints /decide, /contest, /verify).")

doc.add_heading("5.2  Dataset Description", level=2)
para("A seeded synthetic Indian-retail-credit generator produces applications whose marginal "
     "distributions are calibrated to be plausible for Indian retail credit: CIBIL score around "
     "a mean of 720, FOIR around the 0.50 regulatory cap, monthly income in the range "
     "Rs. 25,000–2,25,000, and bimodal employment tenure. Synthetic data is a disclosed "
     "methodology: every figure reported in Chapter 6 is a real measurement on this data and is "
     "not presented as production performance. For the evaluation run reported here, 400 "
     "applications were generated; the resulting decision distribution was 132 approved, 218 "
     "rejected, 11 manual-review, and 39 refused (rejections for which no actionable "
     "counterfactual could be found, correctly routed to manual review rather than emitting a "
     "non-compliant artifact).")

doc.add_heading("5.3  Model Implementation", level=2)
para("The scoring model is a monotonicity-constrained XGBoost classifier (test AUC 0.9956; "
     "monotonicity grid-verified), trained purely to make the governance layer meaningful — "
     "predictive accuracy is not the contribution. Per-feature monotone constraints are aligned "
     "to the approval directions (income ↑, existing EMI ↓, requested EMI ↓, CIBIL ↑, tenure ↑). "
     "The re-decisioning module imports no model: it re-evaluates the FOIR clause arithmetically "
     "and proves an approval only when the contested inputs dominate a stored counterfactual "
     "witness. This makes the absence of a model call a structural, testable property rather "
     "than a claim; every re-decision response carries model_invoked = false.")

doc.add_heading("5.4  Evaluation Metrics", level=2)
para("Four metric families are reported: E1 artifact-generation overhead (latency beyond model "
     "inference, p50/p95, against a 100 ms p95 budget); E3 in-region soundness (agreement of the "
     "model-free re-decision with a full-pipeline oracle that does re-invoke the model); E4 "
     "escalation completeness (unsound automatic decisions across random contestations — target "
     "exactly zero); and E5 regulatory coverage (RBI §6 clause-to-field coverage on emitted "
     "artifacts). A property-style test suite covers rejection on FOIR breach, artifact emission "
     "and validity, tamper detection, in-region re-decision, out-of-region and adverse-direction "
     "escalation, completeness and coverage gates, and the overhead budget.")

# ============================ CH 6 RESULTS ====================================
doc.add_heading("6  Results and Discussion", level=1)
para("This chapter presents the measured results. All figures are real measurements on the "
     "disclosed synthetic dataset using the reference implementation, reproducible from a fresh "
     "clone via the evaluation harness.")
table(["Quantity", "p50 (ms)", "p95 (ms)"],
      [["Model inference only", "0.929", "1.563"],
       ["Full decision + artifact", "20.306", "81.358"],
       ["RegContest overhead (non-model)", "19.377", "79.795"],
       ["Target (overhead p95)", "—", "100"]],
      widths=[3.4, 1.4, 1.4])
tcaption("Table 6.1  E1 — artifact-generation latency over n = 361 decisions.")
table(["Metric", "Value", "Target"],
      [["In-region contestations evaluated (E3)", "453", "—"],
       ["Agreement with oracle", "453/453 (100%)", "100%"],
       ["Random contestations (E4)", "654", "—"],
       ["Auto-decided / escalated", "176 / 478", "—"],
       ["Unsound automatic decisions", "0", "0"],
       ["Re-decision latency p95 (no model call)", "0.9513 ms", "sub-second"]],
      widths=[3.6, 1.7, 1.2])
tcaption("Table 6.2  E3 + E4 — soundness and escalation completeness, reported as a pair.")
table(["Metric", "Value", "Target"],
      [["Artifacts checked (E5)", "361", "—"],
       ["Fully §6-covered", "361/361 (100%)", "100%"]],
      widths=[3.6, 1.7, 1.2])
tcaption("Table 6.3  E5 — RBI Digital Lending §6 clause-to-field coverage.")
figure(os.path.join(SRC, "results_graph.png"),
       "Figure 6.1  E1 latency: overhead stays within the 100 ms p95 budget", width=5.8)
para("In addition, the property-style test suite (covering the test cases of Chapter 3) passes "
     "in full.")

doc.add_heading("6.1  Result Analysis", level=2)
para("The results validate the Phase-1 hypotheses on synthetic data: overhead remains within "
     "budget, in-region re-decisioning agrees with the oracle without a single unsound automatic "
     "decision, and regulatory coverage is complete. Three points merit discussion. First, the "
     "overhead is dominated by counterfactual search rather than by model inference, signalling "
     "counterfactual caching as the first optimisation target. Second, the runtime escalates the "
     "majority of random contestations (478 of 654); this is intended — the re-decidable region "
     "is a deliberately conservative subset, and a non-trivial escalation rate is the price of "
     "provable soundness. Third, the refused rejections (no actionable counterfactual found) are "
     "not failures but a designed safety behaviour: rather than emit a non-compliant artifact, "
     "the assembler routes those cases to manual review. The principal limitation is that all "
     "results are on synthetic data and that soundness is conditional on the monotonicity "
     "assumptions, which are enforced and grid-verified rather than symbolically proven.")

# ============================ CH 7 CONCLUSION =================================
doc.add_heading("7  Conclusion and Future Work", level=1)
para("This chapter summarizes the outcomes of the project, the conclusions drawn, and suggests "
     "directions for future work.")

doc.add_heading("7.1  Conclusion", level=2)
para("This Phase-1 work establishes contestability-by-construction for regulated retail credit. "
     "It delivers a locked artifact schema, a runnable reference implementation, a clause-level "
     "RBI §6 binding enforced in code, and a formal soundness result characterising when a "
     "model-free re-decision is provably correct. On the disclosed synthetic dataset the system "
     "meets every Phase-1 target: artifact overhead within budget (79.795 ms p95 against 100 ms), "
     "complete in-region soundness (453/453 oracle agreement) with zero unsound automatic "
     "decisions across 654 random contestations, and full RBI §6 coverage (361/361). The "
     "contribution is the artifact as a runtime mechanism and the region-based soundness "
     "guarantee; the explanation and policy components are deliberately reused.")

doc.add_heading("7.2  Future Work", level=2)
bullets([
    "Enlarge the re-decidable region to reduce the escalation rate while preserving soundness.",
    "Add a policy-relevance drift detector and temporal-validity re-validation.",
    "Extend to multi-agent decision flows and a second use case (e.g., card-limit change).",
    "Add cryptographic (zero-knowledge) verifiability of artifact claims.",
    "Replace the analytic counterfactual search with DiCE and the inlined policy with OPA/Rego.",
    "Conduct a user study of recourse usefulness and a fairness audit of the synthetic generator.",
    "Integrate with a real model registry and model-risk tooling; validate throughput at scale.",
])

# ============================ BIBLIOGRAPHY ====================================
doc.add_heading("Bibliography", level=1)
refs = [
 'Sudjianto, M., et al., "Scalable Runtime Governance for Agentic AI in Financial Services," Wells Fargo & Alan Turing Institute, SSRN 6567199, 2026.',
 'Wang, J., et al., "MI9 — Agentic Model Risk Management," arXiv preprint arXiv:2508.03858, 2025.',
 'Gaurav, A., et al., "Governance-as-a-Service for Multi-Agent Systems," 2025.',
 'Mavracic, N., "Policy Cards: Machine-Readable Policy Specifications with Regulatory Crosswalks," arXiv preprint arXiv:2510.24383, 2025.',
 'Sudjianto, M., et al., "Explaining Adverse Actions in Credit Decisions," arXiv preprint arXiv:2204.12365, 2022.',
 '"Explainable AI Systems Must Be Contestable (Contestability Assessment Score)," arXiv preprint arXiv:2506.01662, 2025.',
 'Toni, F., et al., "Contestable AI Needs Computational Argumentation," arXiv preprint arXiv:2405.10729, 2024.',
 'Toni, F., et al., "Time Can Invalidate Algorithmic Recourse," ACM Conference on Fairness, Accountability, and Transparency (FAccT), 2025.',
 'Schmude, et al., "How Users Engage with Explanations of AI Decisions," arXiv preprint arXiv:2504.18236, 2025.',
 'Wachter, S., Mittelstadt, B., and Russell, C., "Counterfactual Explanations without Opening the Black Box," Harvard Journal of Law & Technology, vol. 31, no. 2, 2017.',
 'Ustun, B., Spangher, A., and Liu, Y., "Actionable Recourse in Linear Classification," ACM Conference on Fairness, Accountability, and Transparency (FAT*), 2019.',
 'Mothilal, R.K., Sharma, A., and Tan, C., "Explaining Machine Learning Classifiers through Diverse Counterfactual Explanations (DiCE)," ACM FAT*, 2020.',
 'Chen, T., and Guestrin, C., "XGBoost: A Scalable Tree Boosting System," ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016.',
 'Kao, "Cryptographic Evidence for Verifiable AI Decisions," arXiv preprint arXiv:2511.17118, 2026.',
 '"ZKMLOps: Operationalising Zero-Knowledge ML Verifiability," arXiv preprint arXiv:2510.26576.',
 'Open Policy Agent Project, "OPA / Rego Documentation," available at https://www.openpolicyagent.org/.',
 'Reserve Bank of India, "Guidelines on Digital Lending," September 2022 (updated 2024–25), Section 6.',
 'European Parliament and Council, "Regulation (EU) 2024/1689 (Artificial Intelligence Act)," 2024, Articles 14 and 86.',
 '"Fair Credit Reporting Act (FCRA)," 15 U.S.C. §1681 et seq., adverse action notice requirements.',
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.add_run(f"[{i}]  ").bold = True
    p.add_run(r).font.size = Pt(10)

doc.save(OUT)
print("REPORT WRITTEN ->", OUT)
print("Paragraphs:", len(doc.paragraphs))
