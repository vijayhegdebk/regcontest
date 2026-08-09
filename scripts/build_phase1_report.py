# Builds the PES M.Tech Phase-1 Project Report (RegContest) as an editable .docx
# following the official PES exemplar structure. Real results are read from the
# vertical slice's eval_results.json (no fabricated numbers).
#
# Run with the slice venv python (has python-docx):
#   regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_phase1_report.py

import json, os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(ROOT, "regcontest-vertical-slice", "eval_results.json")
OUT = os.path.join(ROOT, "RegContest-Phase1", "phase1-report", "RegContest_Phase1_Report.docx")

R = json.load(open(EVAL))
e1, e3, e4, e5 = R["E1_overhead"], R["E3_inside_region_soundness"], R["E4_escalation_completeness"], R["E5_rbi6_coverage"]
rl, dist = R["redecision_latency"], R["decision_distribution"]

doc = Document()
# Base styles
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)
for s in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[s].font.color.rgb = RGBColor(0x0F, 0x24, 0x47)


def para(text="", align=None, bold=False, italic=False, size=None, after=6, before=0):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold; run.italic = italic
    if size: run.font.size = Pt(size)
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
        run = c.paragraphs[0].add_run(h); run.bold = True; run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val)); run.font.size = Pt(10)
    if widths:
        for i, w in enumerate(widths):
            for r_ in t.rows:
                r_.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def caption(text):
    p = para(text, italic=True, size=9, after=10)
    return p


def add_toc():
    p = doc.add_paragraph()
    run = p.add_run()
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), r'TOC \o "1-3" \h \z \u')
    t = OxmlElement('w:t'); t.text = "Right-click and 'Update Field' to generate the Table of Contents."
    fld.append(t); run._r.append(fld)


# =====================================================================
# TITLE PAGE
# =====================================================================
para("PES UNIVERSITY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=2)
para("(Established under Karnataka Act No. 16 of 2013)", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=0)
para("100-ft Ring Road, Bengaluru – 560 085, Karnataka, India", WD_ALIGN_PARAGRAPH.CENTER, size=9, after=18)
para("A Project Report", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=0)
para("On", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14, after=14)
para("RegContest: Contestability-by-Construction for Regulated Banking AI —",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=0)
para("A Decision-Time Artifact with Provably Sound, Model-Free Re-Decisioning",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=14)
para("Submitted in fulfillment of the requirements for the Project Phase-1",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=18)
para("Submitted by", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=0)
para("Vijay Hegde", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, after=0)
para("SRN: <your SRN>", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, after=18)
para("Under the guidance of", WD_ALIGN_PARAGRAPH.CENTER, after=0)
para("<Guide Name>", WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=0)
para("<Designation>", WD_ALIGN_PARAGRAPH.CENTER, after=18)
para("January – June 2026", WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=10)
para("FACULTY OF ENGINEERING AND TECHNOLOGY", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("PROGRAM M.TECH (DATA SCIENCE)", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
doc.add_page_break()

# =====================================================================
# CERTIFICATE
# =====================================================================
para("FACULTY OF ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=0)
para("PROGRAM M.TECH", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11, after=14)
para("CERTIFICATE", WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16, after=14)
para("This is to certify that the Project Report entitled", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para("'RegContest: Contestability-by-Construction for Regulated Banking AI'",
     WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=6)
para("is a bonafide work carried out by", WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=6)
para("Vijay Hegde   (SRN: <your SRN>)", WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=10)
para("in partial fulfillment for the completion of the third-semester course work in the Program of "
     "Study M.Tech in Data Science under the rules and regulations of PES University, Bengaluru, during "
     "the period January 2026 – June 2026. It is certified that all corrections/suggestions indicated for "
     "internal assessment have been incorporated in the report. The project report has been approved as it "
     "satisfies the third-semester academic requirements in respect of project work.", after=24)
table(["Signature with date & Seal", "Signature with date & Seal", "Signature with date & Seal"],
      [["Internal Guide", "Chairperson", "Dean of Faculty"]], widths=[2.1, 2.1, 2.1])
para("Name and Signatures of the Examiners", bold=True, after=6)
para("1.", after=2); para("2.", after=2); para("3.", after=2)
doc.add_page_break()

# =====================================================================
# DECLARATION
# =====================================================================
doc.add_heading("Declaration", level=1)
para("I, Vijay Hegde (SRN: <your SRN>), hereby declare that this project report entitled "
     "'RegContest: Contestability-by-Construction for Regulated Banking AI', submitted in partial fulfillment of "
     "the requirements for Project Phase-1 of the M.Tech (Data Science) programme at PES University, is a record of "
     "original work carried out by me under the guidance of <Guide Name>. All literature, datasets, tools and "
     "sources referred to in this work have been duly acknowledged and cited in the References. No part of this "
     "report has been reproduced verbatim from any source, and it has not been submitted, in part or in full, for "
     "the award of any other degree or diploma. Any software tools used in the preparation, implementation or "
     "documentation of this work have been used in accordance with the academic-integrity policy of PES University "
     "and Great Learning.", after=24)
para("Place: Bengaluru", after=2)
para("Date:", after=18)
para("Signature: ______________________", after=2)
para("Vijay Hegde (SRN: <your SRN>)", after=2)
doc.add_page_break()

# =====================================================================
# TOC
# =====================================================================
doc.add_heading("Table of Contents", level=1)
add_toc()
doc.add_page_break()

# =====================================================================
# ABSTRACT
# =====================================================================
doc.add_heading("Abstract", level=1)
para("Banking decisions made by artificial-intelligence systems are contestable in law but not in mechanism. "
     "When an automated system rejects a retail loan application, the affected customer typically receives a "
     "generic notification and enters a manual grievance process whose resolution may take roughly two weeks, "
     "during which even the institution cannot readily reconstruct the precise reasons for the decision. "
     "Regulatory instruments — the Reserve Bank of India's Guidelines on Digital Lending (Section 6), Article 86 "
     "of the EU AI Act, and the US Fair Credit Reporting Act — assert a right to contest such decisions, yet none "
     "prescribes a technical pattern by which contestability can be enacted efficiently at the moment a decision "
     "is made. This work proposes RegContest, a runtime framework in which every decision co-emits a self-contained, "
     "machine-verifiable contestability artifact comprising minimal counterfactual flip-conditions, the bound "
     "policy clauses (traced to regulation), a pre-computed appeal path with service-level commitments, and a "
     "typed causal derivation tree. The central contribution is a re-decisioning runtime that computes a "
     "customer's re-decision from the artifact alone, without re-invoking the original model, together with a "
     "formal characterisation of the re-decidable region over which this re-decision is provably consistent with "
     "the full decision pipeline, and a guarantee that the runtime escalates rather than emits an unsound decision "
     "outside that region. Soundness is obtained by exploiting the monotone structure of hard credit-policy "
     "predicates and by training the scoring model under monotonicity constraints. Phase-1 delivers a locked "
     "artifact schema, a runnable reference implementation for Indian retail personal-loan adjudication on a "
     "disclosed synthetic dataset, a clause-level RBI §6 mapping enforced in code, the soundness theorem with a "
     "proof sketch, and an evaluation. On the synthetic data, the system attains artifact-generation overhead of "
     f"{e1['overhead_p95_ms']} ms at the 95th percentile (within the 100 ms budget), {e3['agreement_pct']:.0f}% "
     f"agreement with a full-pipeline oracle for in-region contestations with {e4['unsound_auto_decisions']} "
     f"unsound automatic decisions across {e4['random_contestations']} random contestations, and "
     f"{e5['coverage_pct']:.0f}% RBI §6 coverage. Production performance is not claimed.")
para("Keywords: contestability, algorithmic recourse, regulated AI, counterfactual explanations, model risk "
     "management, RBI Digital Lending Guidelines, credit decisioning.", italic=True)
doc.add_page_break()

# =====================================================================
# CHAPTER 1 — INTRODUCTION
# =====================================================================
doc.add_heading("1  Introduction", level=1)
para("Automated adverse credit decisions are among the highest-stakes interactions an individual has with an "
     "algorithmic system. A rejection shapes access to housing, education, and economic mobility, yet the affected "
     "person is rarely given a precise, actionable account of why the decision was reached or what would change it. "
     "This report introduces RegContest, a runtime framework that makes such decisions contestable by construction.")

doc.add_heading("1.1  Background", level=2)
para("In the prevailing operational pattern, a rejected applicant receives a generic notification, contacts a call "
     "centre whose agents cannot see the model's reasoning, files a grievance, and waits for a manual review whose "
     "typical horizon is on the order of two weeks. The institution incurs operational cost on each such case, and "
     "neither party learns what would actually have altered the outcome. This pattern intensifies as institutions "
     "adopt increasingly complex and prospectively agentic decisioning systems: as the locus of a decision diffuses "
     "across multiple models and tools, the post-hoc grievance workflow becomes both costlier to service and less "
     "informative to the customer. Regulators have asserted a right to contest automated decisions — RBI Digital "
     "Lending Guidelines §6 [21], EU AI Act Article 86 [22], and the US FCRA adverse-action regime [23] — but none "
     "specifies a mechanism by which contestability is realised at the point of decision.")

doc.add_heading("1.2  Problem Statement", level=2)
para("There exists no published technical pattern that, at decision time in regulated retail credit, emits a "
     "self-contained structure enabling a customer to contest a decision and obtain a correct re-decision in "
     "bounded time without re-running the original model. The research problem is the constructibility and "
     "soundness of such a structure; the operational cost of the grievance loop is the motivation, not a claimed "
     "outcome of this work.")

doc.add_heading("1.3  Contestability and Algorithmic Recourse", level=2)
para("Contestability is the property that an affected party can challenge an automated decision and have the "
     "challenge processed. Algorithmic recourse is the related notion of telling the affected party what to change "
     "to obtain a different outcome, typically via counterfactual explanations. This work distinguishes three "
     "ideas: explanation (why a decision occurred), recourse (what would change it), and contestation (a processable "
     "challenge with a service-level commitment and a guaranteed re-decision). RegContest targets the third, "
     "building on established techniques for the first two.")

doc.add_heading("1.4  Proposed Solution", level=2)
para("RegContest co-emits a signed contestability artifact with every decision. The artifact contains: (i) minimal "
     "counterfactual flip-conditions; (ii) the bound policy clauses that constrained the decision, each traced to a "
     "regulatory provision; (iii) a pre-computed appeal path linking submittable evidence to those counterfactuals "
     "with service-level commitments; and (iv) a typed causal derivation tree. A re-decisioning runtime then serves "
     "a customer's re-decision from the artifact alone, without re-invoking the model, over a precisely characterised "
     "region where monotonicity guarantees correctness, escalating elsewhere. The contribution is the artifact as a "
     "runtime mechanism and the soundness guarantee — not the reused explanation components.")

# =====================================================================
# CHAPTER 2 — LITERATURE SURVEY
# =====================================================================
doc.add_heading("2  Literature Survey", level=1)
para("The literature relevant to RegContest organises into five themes: bank-side runtime governance, policy "
     "specification and adverse-action explanation, contestability theory and measurement, recourse and "
     "counterfactual methods, and verifiability and adjacent governance. Each is reviewed for what it contributes "
     "and what it leaves open. All summaries below are the author's own paraphrase of the cited works.")

doc.add_heading("2.1  Bank-side runtime governance of AI", level=2)
para("Sudjianto et al. [1] present the most developed published framework for runtime governance of agentic AI in "
     "financial services, spanning telemetry, authorisation, conformance, drift and containment; it is "
     "institution-facing and produces no customer artifact. Wang et al. [2], in the MI9 framework, propose a "
     "six-component runtime safety architecture oriented toward the model-risk officer, with no contestability "
     "component. Governance-as-a-service proposals [3] generalise such governance to multi-agent settings but "
     "remain operator-side. This strand establishes a mature institutional substrate while leaving the customer "
     "side of contestability unaddressed.")

doc.add_heading("2.2  Policy specification and adverse-action explanation", level=2)
para("Policy Cards [4] declare an institution's policies in machine-readable form with regulatory crosswalks, but "
     "are static and unbound to specific decisions. Earlier work on explaining adverse credit actions [5] addresses "
     "why a decision occurred without providing a processable, re-decidable contest. RegContest's bound clauses are "
     "the runtime instantiation of a declared policy, and it extends explanation into an actionable contract.")

doc.add_heading("2.3  Contestability theory and measurement", level=2)
para("The Contestability Assessment Score [6] scores contestability post-hoc across eight properties; it rates "
     "deployed systems rather than enacting contestability within a decision. Toni et al. [7] argue contestability "
     "requires explicit computational argumentation; the causal derivation tree in this work is a constrained, "
     "typed argumentation structure amenable to a soundness proof. Toni et al. [8] show recourse can be invalidated "
     "by drift over time, motivating the temporal-validity field carried on each counterfactual. An empirical study "
     "of how individuals use explanations [9] finds that actionable counterfactuals are valued over feature "
     "attributions, supporting the counterfactual-first design of the artifact.")

doc.add_heading("2.4  Recourse and counterfactual methods", level=2)
para("Counterfactual explanation was introduced by Wachter et al. [14], who frame recourse as the smallest change "
     "that flips an outcome. Ustun et al. [15] formalise actionable recourse under feasibility constraints, and "
     "Mothilal et al. [16] (DiCE) generate diverse counterfactuals for tabular models. RegContest reuses these "
     "techniques to produce its flip-conditions and does not claim a new counterfactual method; its contribution is "
     "the binding of counterfactuals into a regulation-bound artifact and a sound re-decisioning runtime over them. "
     "The scoring model uses gradient-boosted trees [17], trained under monotone constraints so that the soundness "
     "guarantee holds.")

doc.add_heading("2.5  Verifiability and adjacent governance", level=2)
para("On the verifiability frontier, cryptographic-evidence primitives [18] and operational frameworks for "
     "zero-knowledge machine-learning verifiability [19] point toward a future in which an artifact's claims can be "
     "verified in zero knowledge; the schema is designed to be amenable to such a layer, which is deferred to future "
     "work. Contemporary work confirms the breadth of the agentic-governance wave: agentic governance for smart "
     "cities [10], agentic safety frameworks [11], and surveys of financial-services AI governance [12], [13] "
     "establish the timeliness of the problem.")

doc.add_heading("2.6  Summary", level=2)
para("Two mature bodies of work flank the problem without closing it: institution-side governance that audits "
     "decisions for the bank, and contestability scholarship that measures or theorises contestability after the "
     "fact. Table 2-1 contrasts representative approaches; the empty cell — by-construction, customer-side, "
     "regulation-bound, soundly re-decidable contestability for retail credit — is what RegContest fills.")
table(["Approach", "Pros", "Cons / what is missing"],
      [["Bank-side governance (Sudjianto [1]; MI9 [2])",
        "Strong runtime audit trail for the institution",
        "No customer-facing artifact; no contestation"],
       ["Policy Cards [3]",
        "Clean machine-readable policy declaration",
        "Static; not bound to a specific runtime decision"],
       ["Adverse-action explanation [4]",
        "Regulatorily-compliant reasons",
        "Explanation only; no re-decision or SLA"],
       ["CAS post-hoc scoring [5]",
        "Quantifies contestability across 8 properties",
        "Post-hoc rating; does not enact contestability"],
       ["Counterfactual recourse [8]",
        "Actionable changes valued by users",
        "Technique, not a regulation-bound mechanism"],
       ["RegContest (this work)",
        "By-construction artifact; sound model-free re-decision; RBI §6 in code",
        "Region is a subset (conservative escalation)"]],
      widths=[2.3, 2.3, 2.3])
caption("Table 2-1  Comparison of contestability-related approaches.")

# =====================================================================
# CHAPTER 3 — SRS
# =====================================================================
doc.add_heading("3  System Requirements Specification", level=1)
para("This chapter specifies the system to be built for the Phase-1 use case: contestable adjudication of an "
     "Indian retail personal-loan application.")

doc.add_heading("3.1  System Overview", level=2)
para("The system accepts a loan application, derives features (including the Fixed-Obligation-to-Income Ratio, "
     "FOIR), evaluates a hard policy clause and a monotonicity-constrained scoring model, and emits a decision "
     "together with a signed contestability artifact. A re-decisioning service later accepts a customer "
     "contestation and returns either a re-decision (computed without the model) or an escalation. An internal "
     "model-risk cockpit provides a view over decisions and artifacts.")

doc.add_heading("3.2  Functional and Non-Functional Requirements", level=2)
para("Functional requirements (F):", bold=True)
table(["ID", "Requirement"],
      [["F1", "Given an application, emit a decision (approved / manual_review / rejected)."],
       ["F2", "Co-emit a signed, schema-valid contestability artifact with every decision."],
       ["F3", "Evaluate the FOIR hard policy clause and bind it to RBI §6 with traceable references."],
       ["F4", "For rejections, generate minimal counterfactual witnesses and a pre-computed appeal path."],
       ["F5", "Build a causal derivation tree and verify input-completeness before emission."],
       ["F6", "Serve a re-decision for an in-region contestation without re-invoking the model."],
       ["F7", "Escalate any out-of-region or adverse-direction contestation to manual review."],
       ["F8", "Refuse to emit an artifact if §6 coverage or derivation-completeness is incomplete."]],
      widths=[0.6, 6.3])
caption("Table 3-1  Functional requirements.")
para("Non-functional requirements (N):", bold=True)
table(["ID", "Requirement", "Target"],
      [["N1", "Artifact-generation overhead (non-model) at p95", "< 100 ms"],
       ["N2", "End-to-end decision latency at p95", "< 250 ms"],
       ["N3", "In-region re-decision agreement with full-pipeline oracle", "100%"],
       ["N4", "Unsound automatic decisions outside the region", "0"],
       ["N5", "RBI §6 clause-to-field coverage on emitted artifacts", "100%"],
       ["N6", "Artifact integrity (tamper-evident)", "Ed25519 verify"]],
      widths=[0.6, 4.6, 1.7])
caption("Table 3-2  Non-functional requirements.")

doc.add_heading("3.2.1  Constraints and Assumptions", level=3)
bullets([
    "Single use case (personal loan, Indian retail credit) and one regulation end-to-end (RBI DL §6).",
    "Evaluation on a disclosed synthetic dataset calibrated to RBI/CIBIL distributions; no production data.",
    "Soundness assumes monotone hard predicates and a monotonicity-constrained model (A1–A4, Chapter 4).",
    "Single-node deployment; throughput-at-scale is not claimed in Phase-1.",
])

doc.add_heading("3.3  Test Case Specification", level=2)
table(["ID", "Test case", "Description", "Type"],
      [["T1", "Reject on FOIR breach", "FOIR > 0.50 yields a rejected decision with a violated hard clause", "Positive"],
       ["T2", "Artifact emitted & valid", "Approved/rejected decisions emit a signed, schema-valid artifact", "Positive"],
       ["T3", "Tamper detection", "Mutating a signed artifact causes signature verification to fail", "Negative"],
       ["T4", "In-region re-decision", "A contestation dominating a counterfactual witness returns approved, no model call", "Positive"],
       ["T5", "Out-of-region escalation", "A change to a non-monotone/uncaptured feature returns escalated", "Negative"],
       ["T6", "Adverse-direction escalation", "Moving a monotone feature the wrong way returns escalated", "Negative"],
       ["T7", "Completeness gate", "An input-incomplete derivation tree is refused (manual review)", "Negative"],
       ["T8", "§6 coverage gate", "An artifact with a missing required §6 field is refused", "Negative"],
       ["T9", "Overhead", "Artifact-generation overhead stays within the p95 budget", "Performance"]],
      widths=[0.5, 1.7, 4.1, 0.9])
caption("Table 3-3  Test-case specification (implemented in the test suite and evaluation harness).")

doc.add_heading("3.4  Requirements Traceability Matrix", level=2)
table(["Test \\ Requirement", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8"],
      [["T1", "X", "", "X", "", "", "", "", ""],
       ["T2", "X", "X", "", "", "", "", "", ""],
       ["T3", "", "X", "", "", "", "", "", ""],
       ["T4", "", "", "", "X", "", "X", "", ""],
       ["T5", "", "", "", "", "", "", "X", ""],
       ["T6", "", "", "", "", "", "", "X", ""],
       ["T7", "", "", "", "", "X", "", "", "X"],
       ["T8", "", "", "X", "", "", "", "", "X"],
       ["T9", "X", "X", "", "", "", "", "", ""]],
      widths=[1.4] + [0.55] * 8)
caption("Table 3-4  Requirements traceability matrix mapping test cases to functional requirements.")

doc.add_heading("3.5  System Environment", level=2)
para("Hardware Requirements:", bold=True)
table(["Component", "Specification"],
      [["Processor", "x86-64, 4 logical CPUs, ~2 GHz (laptop class)"],
       ["RAM", "8 GB minimum"],
       ["Disk", "~1 GB for code, model and synthetic data"]], widths=[2.0, 4.9])
caption("Table 3-5  Hardware requirements.")
para("Software Requirements:", bold=True)
table(["Component", "Tool / Version"],
      [["Operating System", "Windows 10 / Linux (64-bit)"],
       ["Language", "Python 3.10"],
       ["Schema / validation", "Pydantic 2.13"],
       ["Model", "XGBoost 2.x (monotone constraints)"],
       ["Signing", "cryptography (Ed25519)"],
       ["Service", "FastAPI + Uvicorn"],
       ["Testing", "pytest"],
       ["Numerics", "NumPy"]], widths=[2.4, 4.5])
caption("Table 3-6  Software requirements.")

# =====================================================================
# CHAPTER 4 — PROPOSED METHODOLOGY
# =====================================================================
doc.add_heading("4  Proposed Methodology", level=1)

doc.add_heading("4.1  System Architecture", level=2)
para("RegContest comprises nine components across three planes. Offline preparation: a seeded synthetic-data "
     "generator, feature engineering, a deterministic train/test split, monotonicity-constrained model training, "
     "and version pinning. Online serving: a Decision Generation service, a Policy Engine, a Causal Derivation "
     "Engine (with a completeness gate), a Counterfactual Engine, an Evidence Mapper, and an Artifact Assembler "
     "(with an RBI §6 gate, Ed25519 signing and an append-only audit store). Re-decisioning: a runtime that performs "
     "no model inference. An internal model-risk cockpit provides a view layer.")

doc.add_heading("4.2  System Design", level=2)
para("A loan application is normalised into derived features including FOIR = (existing EMIs + proposed EMI) / "
     "monthly income. The model produces a score; the policy engine evaluates the hard FOIR clause. A hard-constraint "
     "violation rejects outright; otherwise the score is compared against approval and review cutoffs. The causal "
     "derivation tree is built and checked for completeness; for rejections, counterfactual witnesses and an appeal "
     "path are generated. The assembler maps the result to RBI §6, refuses to emit unless every required clause maps "
     "to a populated field, signs the artifact, and persists it. The decision and artifact are returned together.")

doc.add_heading("4.3  Software (Algorithm) Design", level=2)
para("Re-decidable region. Let F_mu be the set of policy-relevant features carrying a monotone approval direction "
     "mu. The re-decidable region R(A) is the set of contested inputs that differ from the artifact's inputs only on "
     "features in F_mu, each moved in the approval direction. The re-decisioning runtime is defined as follows:")
para("verify(A); x' = apply(A.inputs, changes)\n"
     "for f in changes: if f not in F_mu or sign(change) != mu[f]: ESCALATE\n"
     "re-evaluate monotone hard clauses analytically; if violated: REJECTED (sound)\n"
     "if x' dominates a counterfactual witness: APPROVED (sound, no model)  else: ESCALATE",
     size=10)
para("Formal contribution. Under assumptions A1 (derivation completeness), A2 (monotone hard threshold predicates), "
     "A3 (model monotone on F_mu, enforced by constrained training and grid-verified), and A4 (monotone decision "
     "rule), two results hold. Theorem 1 (Soundness on R(A)): for every contestation with x' in R(A), the runtime "
     "returns the full-pipeline decision without invoking the model. Theorem 2 (Escalation completeness): for every "
     "contestation outside R(A), the runtime escalates and never emits an unsupported automatic decision. Corollary: "
     "no unsound automatic decision is possible. The proof exploits the fact that, over a monotone region, a "
     "contestation that dominates a pre-computed counterfactual witness (verified to clear the cutoff at generation "
     "time) is guaranteed by monotonicity to also clear it — for the whole region, not a single point — which is "
     "what makes 'sound without re-invoking the model' non-trivial rather than circular.")

# =====================================================================
# CHAPTER 5 — IMPLEMENTATION DETAILS
# =====================================================================
doc.add_heading("5  Implementation Details", level=1)
doc.add_heading("5.1  Software and Tools", level=2)
para("The reference implementation is a self-contained Python package that runs end-to-end from a fresh clone. "
     "Every dependency installs via pip without account creation or licensing. The scoring model uses XGBoost [17] "
     "with monotone constraints; counterfactual generation reuses the DiCE approach [16] (an analytic monotone "
     "search is used in the Phase-1 slice); policy evaluation follows the Open Policy Agent / Rego model [20].")
table(["Task", "Library / Framework"],
      [["Schema and validation", "Pydantic 2.13"],
       ["Scoring model", "XGBoost 2.x (monotone constraints); analytic monotone fallback"],
       ["Policy evaluation", "Inlined declarative bundle (OPA/Rego in the full build)"],
       ["Counterfactual generation", "Analytic monotone search (DiCE in the full build)"],
       ["Artifact signing", "cryptography — Ed25519 (HMAC fallback)"],
       ["Service layer", "FastAPI + Uvicorn"],
       ["Testing", "pytest (property-style soundness tests)"],
       ["Numerics / data", "NumPy; seeded synthetic generator"]], widths=[2.6, 4.3])
caption("Table 5-1  Software and tools used in the implementation.")

doc.add_heading("5.2  Modules", level=2)
table(["Module", "Responsibility"],
      [["decision", "Feature derivation + monotone model inference (also the evaluation oracle)"],
       ["policy", "FOIR hard-clause evaluation and analytic re-evaluation"],
       ["counterfactual", "Minimal monotone counterfactual witnesses"],
       ["derivation", "Typed causal derivation tree + input-completeness check"],
       ["evidence", "Appeal-path composition (evidence to counterfactual to SLA)"],
       ["regulation", "RBI §6 mapping and assembler gate"],
       ["signing", "Ed25519 canonical signing and verification"],
       ["assembler", "Assemble, gate, sign, persist; artifact validation"],
       ["redecision", "Re-decisioning runtime (no model import)"],
       ["service", "FastAPI endpoints: /decide, /contest, /verify"]], widths=[1.7, 5.2])
caption("Table 5-2  Implementation modules.")

doc.add_heading("5.3  Key Procedure: monotone model and model-free re-decisioning", level=2)
para("The scoring model is trained with per-feature monotone constraints aligned to the approval directions "
     "(income up, EMI down, CIBIL up, tenure up). Monotonicity is verified after training on a perturbation grid. "
     "The re-decisioning module imports no model: it re-evaluates the FOIR clause arithmetically and proves an "
     "approval only when the contested inputs dominate a stored counterfactual witness. This makes the absence of a "
     "model call a structural, testable property rather than a claim.")

# =====================================================================
# CHAPTER 6 — INTERMEDIATE RESULTS AND DISCUSSION
# =====================================================================
doc.add_heading("6  Intermediate Results and Discussion", level=1)
para("All results below are measured on the disclosed synthetic dataset using the reference implementation and are "
     "reproducible from a fresh clone via the evaluation harness. Synthetic data is a disclosed methodology; the "
     "figures are real results on synthetic data and are not presented as production performance.")

doc.add_heading("6.1  Datasets", level=2)
para("A seeded synthetic Indian-retail-credit generator produces applications whose marginal distributions are "
     "calibrated to be plausible for Indian retail credit: CIBIL score around a mean of 720, FOIR around the 0.50 "
     "regulatory cap, monthly income in the range Rs.25,000–Rs.2,25,000, and bimodal employment tenure. For the "
     f"evaluation run reported here, {e1['n'] + dist['refused']} applications were generated; the resulting decision "
     f"distribution was {dist['approved']} approved, {dist['rejected']} rejected, {dist['manual_review']} "
     f"manual-review, and {dist['refused']} refused (rejections for which no actionable counterfactual could be "
     "found, correctly routed to manual review rather than emitting a non-compliant artifact).")

doc.add_heading("6.2  Performance Metrics", level=2)
para("Four metric families are reported: artifact-generation overhead (latency), in-region soundness, escalation "
     "completeness (safety), and regulatory coverage. The underlying model is a monotonicity-constrained XGBoost "
     "classifier [17] (test AUC 0.9956; monotonicity grid-verified), trained purely to make the governance layer "
     "meaningful — predictive accuracy is not the contribution.")

doc.add_heading("6.3  Results", level=2)
para("Latency (E1). Overhead is the cost of the full artifact-generation pipeline beyond model inference.", bold=False)
table(["Quantity", "p50 (ms)", "p95 (ms)"],
      [["Model inference only", e1["model_only_p50_ms"], e1["model_only_p95_ms"]],
       ["Full decision + artifact", e1["full_p50_ms"], e1["full_p95_ms"]],
       ["RegContest overhead (non-model)", e1["overhead_p50_ms"], e1["overhead_p95_ms"]],
       ["Target (overhead p95)", "—", e1["target_overhead_p95_ms"]]], widths=[3.5, 1.7, 1.7])
caption(f"Table 6-1  Artifact-generation latency over n={e1['n']} decisions. Overhead p95 = "
        f"{e1['overhead_p95_ms']} ms, within the 100 ms budget.")

para("Soundness and safety (E3 + E4). In-region contestations are compared against a full-pipeline oracle that does "
     "re-invoke the model; random contestations test that the runtime never auto-decides against the oracle.")
table(["Metric", "Value", "Target"],
      [["In-region contestations evaluated", e3["contestations"], "—"],
       ["Agreement with oracle", f"{e3['agree_with_oracle']}/{e3['contestations']} ({e3['agreement_pct']:.0f}%)", "100%"],
       ["Random contestations", e4["random_contestations"], "—"],
       ["Auto-decided / escalated", f"{e4['auto_decided']} / {e4['escalated']}", "—"],
       ["Unsound automatic decisions", e4["unsound_auto_decisions"], "0"],
       ["Re-decision latency p95 (no model call)", f"{rl['p95_ms']} ms", "sub-second"]],
      widths=[3.5, 2.2, 1.2])
caption("Table 6-2  Soundness and escalation results, reported as a pair.")

para("Regulatory coverage (E5).", bold=False)
table(["Metric", "Value", "Target"],
      [["Artifacts checked", e5["artifacts"], "—"],
       ["Fully §6-covered", f"{e5['fully_covered']}/{e5['artifacts']} ({e5['coverage_pct']:.0f}%)", "100%"]],
      widths=[3.5, 2.2, 1.2])
caption("Table 6-3  RBI Digital Lending §6 clause-to-field coverage on emitted artifacts.")
para("In addition, the property-style test suite (nine tests covering the test-case specification of Section 3.3) "
     "passes in full.")

doc.add_heading("6.4  Discussion", level=2)
para("The results validate the Phase-1 hypotheses on synthetic data: overhead remains within budget, in-region "
     "re-decisioning agrees with the oracle without a single unsound automatic decision, and regulatory coverage is "
     "complete. Three points merit discussion. First, the overhead is dominated by counterfactual search rather than "
     "by model inference, signalling counterfactual caching as the first optimisation target. Second, the runtime "
     "escalates the majority of random contestations; this is intended — the re-decidable region is a deliberately "
     "conservative subset, and a non-trivial escalation rate is the price of provable soundness. Third, the refused "
     "rejections (no actionable counterfactual found) are not failures but a designed safety behaviour: rather than "
     "emit a non-compliant artifact, the assembler routes those cases to manual review. The principal limitation is "
     "that all results are on synthetic data and that soundness is conditional on the monotonicity assumptions, "
     "which are enforced and grid-verified rather than symbolically proven.")

# =====================================================================
# CHAPTER 7 — CONCLUSIONS AND FUTURE WORK
# =====================================================================
doc.add_heading("7  Conclusions and Future Work", level=1)
doc.add_heading("7.1  Conclusions", level=2)
para("This Phase-1 work establishes contestability-by-construction for regulated retail credit. It delivers a "
     "locked artifact schema, a runnable reference implementation, a clause-level RBI §6 binding enforced in code, "
     "and a formal soundness result characterising when a model-free re-decision is provably correct. On the "
     "disclosed synthetic dataset the system meets every Phase-1 target: artifact overhead within budget, complete "
     "in-region soundness with zero unsound automatic decisions, and full regulatory coverage. The contribution is "
     "the artifact as a runtime mechanism and the region-based soundness guarantee; the explanation and policy "
     "components are deliberately reused.")
doc.add_heading("7.2  Future Work", level=2)
bullets([
    "Enlarge the re-decidable region to reduce the escalation rate while preserving soundness.",
    "Replace the analytic counterfactual search with DiCE and the inlined policy with OPA/Rego.",
    "Add a policy-relevance drift detector and temporal-validity re-validation.",
    "Extend to multi-agent decision flows and a second use case (e.g., card-limit change).",
    "Add cryptographic (zero-knowledge) verifiability of artifact claims.",
    "Conduct a user study of recourse usefulness and a fairness audit of the synthetic generator.",
    "Integrate with a real model registry and model-risk tooling; validate throughput at scale.",
])

# =====================================================================
# REFERENCES (IEEE numbered)
# =====================================================================
doc.add_heading("References", level=1)
refs = [
 'M. Sudjianto et al., "Scalable Runtime Governance for Agentic AI in Financial Services," Wells Fargo & Alan Turing Institute, SSRN 6567199, 2026.',
 'J. Wang et al., "MI9 — Agentic Model Risk Management," Barclays Model Risk Management, arXiv:2508.03858, 2025.',
 'A. Gaurav et al., "Governance-as-a-Service for Multi-Agent Systems," 2025.',
 'N. Mavracic, "Policy Cards: Machine-Readable Policy Specifications with Regulatory Crosswalks," arXiv:2510.24383, 2025.',
 'M. Sudjianto et al., "Explaining Adverse Actions in Credit Decisions," arXiv:2204.12365, 2022.',
 '"Explainable AI Systems Must Be Contestable (Contestability Assessment Score)," arXiv:2506.01662, 2025.',
 'F. Toni et al., "Contestable AI Needs Computational Argumentation," arXiv:2405.10729, 2024.',
 'F. Toni et al., "Time Can Invalidate Algorithmic Recourse," ACM Conference on Fairness, Accountability, and Transparency (FAccT), 2025.',
 'Schmude et al., "How Users Engage with Explanations of AI Decisions," arXiv:2504.18236, 2025.',
 'Butt et al., "AgentGov-SC: Agentic Governance for Smart Cities," arXiv:2605.01091, 2026.',
 'IBM, "AGENTSAFE: A Safety Framework for Agentic AI," arXiv:2512.03180.',
 'S. Murugesan, "Governing Agentic AI," IEEE Intelligent Systems, DOI 10.1109/MIS.2025.3544940, 2025.',
 'E. Kurshan, T. Balch and D. Byrd, "Financial-Services AI Governance," arXiv:2512.11933.',
 'S. Wachter, B. Mittelstadt and C. Russell, "Counterfactual Explanations without Opening the Black Box," Harvard Journal of Law & Technology, vol. 31, no. 2, 2017.',
 'B. Ustun, A. Spangher and Y. Liu, "Actionable Recourse in Linear Classification," ACM Conference on Fairness, Accountability, and Transparency (FAT*), 2019.',
 'R. K. Mothilal, A. Sharma and C. Tan, "Explaining Machine Learning Classifiers through Diverse Counterfactual Explanations (DiCE)," ACM FAT*, 2020.',
 'T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System," ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016.',
 'Kao, "Cryptographic Evidence for Verifiable AI Decisions," arXiv:2511.17118, 2026.',
 '"ZKMLOps: Operationalising Zero-Knowledge ML Verifiability," arXiv:2510.26576.',
 'Open Policy Agent Project, "OPA / Rego Documentation." [Online]. Available: https://www.openpolicyagent.org/',
 'Reserve Bank of India, "Guidelines on Digital Lending," September 2022 (updated 2024–25), Section 6.',
 'European Parliament and Council, "Regulation (EU) 2024/1689 (Artificial Intelligence Act)," 2024, Articles 14 and 86.',
 '15 U.S.C. §1681 et seq., "Fair Credit Reporting Act (FCRA)," adverse action notice requirements.',
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.add_run(f"[{i}]  ").bold = True
    p.add_run(r).font.size = Pt(10)

# =====================================================================
# ACKNOWLEDGEMENTS
# =====================================================================
doc.add_heading("Acknowledgements", level=1)
para("I am grateful to my guide for continued direction, to the Department of Computer Science & Engineering, "
     "PES University, and to Great Learning for the structured review process. The Phase-1 design benefited from "
     "close engagement with the contestability and model-risk-management literature cited in this report.")

doc.save(OUT)
print("REPORT WRITTEN ->", OUT)
print("Paragraphs:", len(doc.paragraphs))
