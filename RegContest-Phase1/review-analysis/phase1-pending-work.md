# Phase-1 Pending-Work Assessment (from the guidelines folder)

**Trigger:** "go through the files in guidelines, see if any work pending in Phase 1."
**New inputs discovered in `guidelines/`:** two sample PES Phase-1 reports —
- `Sample-Project-Phase-1-Report.pdf` ("Digital Borders: Animal Tracking through Re-identification", PES M.Tech, the **canonical report template/exemplar**).
- `PES2PG19CS003_ProjectReport (2).pdf` (a second PES sample report).

These were **not** available when the earlier deliverables were built. They define the **mandatory report structure**, which differs materially from the paper-style structure in `phase1-report/`. This is the headline pending item.

---

## 1. THE BIG ONE — the report must follow the official PES 7-chapter structure

The exemplar's structure (authoritative for PES M.Tech Phase-1):

| # | Chapter (official) | Sub-sections in the exemplar |
|---|---|---|
| Front | **Title page** | PES University header; title; "Submitted in fulfillment… Project phase-1"; Submitted by [Name, SRN]; Under guidance of [Guide]; month-year; Faculty/Dept/Program |
| Front | **Certificate** | bonafide statement; **signatures: Internal Guide · Chairperson · Dean of Faculty**; Examiners 1/2/3 |
| Front | **Table of Contents · Table of Figures · List of Tables** | auto-generated |
| 1 | **Introduction** | 1.1 Background · 1.2 Problem Statement · 1.3 [domain concepts] · 1.4 Proposed Solution |
| 2 | **Literature Survey** | thematic subsections + **Summary with pros/cons comparison table** |
| 3 | **System Requirements Specification** | 3.1 System Visualization/overview · 3.2 Functional (F1..Fn) + Non-Functional (N1..Nn) · 3.2.3 Constraints & Assumptions · 3.3 **Test Case Specification** (test-case tables) · 3.4 **Requirements Traceability Matrix** · 3.5 System Environment (3.5.1 Hardware, 3.5.2 Software) |
| 4 | **Proposed Methodology** | 4.1 System Architecture · 4.2 System Design · 4.3 Software/Algorithm Design |
| 5 | **Implementation Details** | 5.1 Software and Tools (versions table) · 5.2 Modules · 5.3 [key procedure] |
| 6 | **Intermediate Results and Discussion** | 6.1 Datasets · 6.2 Performance Metrics · 6.3 Results · 6.4 Discussion |
| 7 | **Conclusions and Future Work** | 7.1 Conclusions · 7.2 Future Work |
| End | **References** | **IEEE numbered style** `[1] … [n]` |
| End | **Acknowledgements** | — |

### 1.1 Gap of my current `phase1-report/` vs the official template

My earlier report (abstract · introduction · literature-survey · research-gap · proposed-system · architecture · algorithms · expected-outcomes · references) is **paper-style**, derived from the *review-deliverable list* — not the PES *report* template. Mapping:

| Official chapter | Status in current `phase1-report/` | Action |
|---|---|---|
| Title page | ❌ missing | Create (PES format) |
| Certificate (signatures) | ❌ missing | Create with signature blocks |
| ToC / Figures / Tables | ❌ missing | Auto-generate in Overleaf |
| 1 Introduction | 🟡 `introduction.md` (close) | Re-org into 1.1 Background / 1.2 Problem / 1.3 concepts / 1.4 Proposed Solution |
| 2 Literature Survey | ✅ `literature-survey.md` | Add an explicit pros/cons Summary table |
| **3 System Requirements Specification** | 🔴 **MISSING ENTIRELY** | **Write the whole chapter** (see §1.2) |
| 4 Proposed Methodology | 🟡 split across `proposed-system/architecture/algorithms.md` | Merge into 4.1/4.2/4.3 |
| **5 Implementation Details** | 🔴 missing as a chapter | Write 5.1 tools / 5.2 modules / 5.3 procedure (source: vertical slice) |
| **6 Intermediate Results & Discussion** | 🔴 missing (had only `expected-outcomes.md`) | **Populate with REAL vertical-slice results** (see §1.3) |
| **7 Conclusions & Future Work** | 🔴 missing | Write |
| References | 🟡 `references.md` (author-year) | Convert to **IEEE numbered** style |
| `research-gap.md`, `expected-outcomes.md` | extra (paper-style) | Fold into Ch 2/3/6/7; keep for the journal paper |

### 1.2 Chapter 3 (SRS) — the single largest missing piece

RegContest has **no SRS artifacts** in the report form the template requires. Must produce:
- **3.2 Functional requirements** (F1…Fn), e.g. F1 "emit a signed contestability artifact with every decision"; F2 "compute FOIR and evaluate the hard policy clause"; F3 "generate minimal counterfactual witnesses for rejections"; F4 "serve a model-free re-decision for in-region contestations"; F5 "escalate out-of-region contestations"; F6 "refuse emission on incomplete derivation or missing §6 coverage".
- **3.2 Non-functional requirements** (N1…Nn): overhead < 100 ms p95; e2e < 250 ms; soundness inside R(A) = 100%; 0 unsound auto-decisions; §6 coverage 100%; tamper-evident artifacts.
- **3.2.3 Constraints & Assumptions**: synthetic data; monotone-trained model (A1–A4); single use case; single node.
- **3.3 Test Case Specification**: map directly from the vertical-slice tests (`test_soundness.py`, `test_assembler.py`) into a test-case table (positive/negative/performance), e.g. inside-region→approve (positive), out-of-region→escalate (negative), tamper→verify-fail (negative), §6-gate refusal (negative), overhead (performance).
- **3.4 Requirements Traceability Matrix**: map F1–F6 ↔ test cases (the slice already gives this content).
- **3.5 System Environment**: Hardware (the machine specs used) + Software (Python 3.10, Pydantic 2.13, cryptography, FastAPI, XGBoost 2.x, pytest — versions table).

**Good news:** the runnable vertical slice supplies almost all of Chapter 3's raw material (requirements, tests, traceability, environment) — it just needs writing up.

### 1.3 Chapter 6 (Intermediate Results) — populate with REAL slice results

The exemplar's Chapter 6 contains **real measured intermediate results** (the student replicated/ran the pipeline — matching the GL "replicate base paper" expectation). RegContest can do the same **without fabrication**, because the vertical slice produces real numbers:
- **Datasets (6.1):** the disclosed synthetic Indian-retail generator (10k applications, seeded), + German/Home Credit external-validity note.
- **Performance Metrics (6.2):** artifact overhead; inside-region soundness agreement; unsound-auto-decision rate; §6 coverage; model AUC.
- **Results (6.3):** run the slice and tabulate — e.g. **monotone XGBoost AUC 0.9956 (grid-verified monotone)**; **9/9 tests pass**; **400 random contestations → 0 unsound auto-decisions**; inside-region re-decision **APPROVED, model_invoked=false**; add a measured overhead micro-benchmark (E1) and §6-coverage count (E5).
- **Discussion (6.4):** trade-offs (monotonicity vs accuracy; region size vs escalation rate); limitations.

This converts the previously "no results yet" position into a **defensible intermediate-results chapter built on real, reproducible numbers** — and simultaneously satisfies the GL base-paper-replication expectation (CAS/Sudjianto baselines = Ch 2/6).

---

## 2. Other pending Phase-1 items (carried forward, still open)

These were identified earlier (`compliance-matrix.md`, `gap-analysis.md`) and remain pending; the guidelines re-confirm them:

| # | Pending item | Guideline ref | Status |
|---|---|---|---|
| P1 | **Report restructured to the PES 7-chapter template** | [PES] report format | 🔴 (this doc, §1) |
| P2 | **Certificate page + Guide/HoD signatures** | R4-4 | 🔴 |
| P3 | **Report maintained in Overleaf** | R3-5 | 🔴 (currently markdown) |
| P4 | **Weekly guide-meeting + guidance-call logs** | R3-1, R3-2 | 🔴 (no `meetings/`) |
| P5 | **Base-paper replication** (CAS + Sudjianto as baselines) | R3-7 | 🟡 (designated; CAS baseline not yet coded) |
| P6 | **80% code (Second Review) / 100% + demo (Third)** | R1-S6/R1-T7 | 🟡 (vertical slice ≈30% done) |
| P7 | **Full experimental results E1–E6** | R1-T3/T4 | 🟡 (E3/E4-style done in slice; E1/E2/E5/E6 to run) |
| P8 | **ESA deck in the Olympus template** | R2-2 | 🟡 (content done; not in template) |
| P9 | **arXiv preprint / journal submission** | R5-1 | 🟡 (draft only) |
| P10 | **IEEE-numbered reference style** | [PES] format | 🔴 (currently author-year) |

---

## 3. Prioritised pending-work plan

**Tier 1 — format/compliance blockers (do first):**
1. Restructure the report into the PES 7-chapter template (P1) — biggest single task.
2. Write **Chapter 3 (SRS)** from the vertical slice (requirements, test cases, traceability, environment) (§1.2).
3. Add **Title page + Certificate** with signature blocks (P2).
4. Convert references to **IEEE numbered** style (P10).
5. Port to **Overleaf** (P3).

**Tier 2 — substance (do next):**
6. Populate **Chapter 6** with real vertical-slice results; add E1 (overhead) and E5 (§6 coverage) measurements (§1.3, P7).
7. Write **Chapter 5 (Implementation Details)** and **Chapter 7 (Conclusions & Future Work)**.
8. Implement the **CAS baseline** to satisfy base-paper replication (P5).

**Tier 3 — process/extending:**
9. Start a `meetings/` log (P4).
10. Grow the slice toward 80%/100% (DiCE, OPA, fuller eval) (P6); ESA template port (P8); arXiv preprint (P9).

---

## 4. Bottom line

**Yes — there is meaningful Phase-1 work pending, and the most important piece was invisible until the sample reports surfaced:** the report must be **rebuilt to the official PES 7-chapter SRS-based template**, of which **Chapter 3 (System Requirements Specification), Chapter 5 (Implementation Details), Chapter 6 (Intermediate Results & Discussion), Chapter 7 (Conclusions & Future Work), the Certificate page, the ToC/figure/table lists, and IEEE-style references are currently missing or non-conformant**. The strong positive is that the **runnable vertical slice already supplies the raw material** for Chapters 3, 5, and 6 (requirements, tests, traceability, environment, and *real* results), so the gap is mostly *writing-up and reformatting*, not new research. The earlier compliance gaps (Overleaf, signatures, meeting logs, base-paper baseline, full E1–E6, ESA template, publication) remain and are listed above.
