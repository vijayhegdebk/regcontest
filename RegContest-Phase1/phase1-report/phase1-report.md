# RegContest — Phase-1 Project Report (Master)

**Programme:** M.Tech (Data Science), PES University + Great Learning (WE)
**Title:** RegContest — Contestability-by-Construction for Regulated Banking AI: A Decision-Time Artifact with Provably Sound, Model-Free Re-Decisioning
**Phase:** Phase-1 (Research Objective 1)
**Candidate / Guide / HoD:** _______________ (signatures required per [PES] R4-4 before submission)

> This master document assembles the Phase-1 report. Each section is maintained in its own file in this folder and should be concatenated (or `\input{}` in Overleaf) in the order below. The report is original academic writing prepared for Turnitin/faculty/viva review; results are not fabricated, and every quantitative figure is an explicitly-labelled target/hypothesis.

---

## Front matter (to add in Overleaf)
- Title page (with guide + HoD signature block) — [PES] R4-4.
- Declaration of originality.
- Certificate from guide.
- Acknowledgements.
- Table of contents, list of figures, list of tables.

## Report sections (assembly order)

| § | Section | File |
|---|---|---|
| — | Abstract | [`abstract.md`](abstract.md) |
| 1 | Introduction | [`introduction.md`](introduction.md) |
| 2 | Literature Survey | [`literature-survey.md`](literature-survey.md) |
| 3 | Research Gap Analysis | [`research-gap.md`](research-gap.md) |
| 4 | Proposed System (incl. Existing System Analysis) | [`proposed-system.md`](proposed-system.md) |
| 5 | Architectural Design | [`architecture.md`](architecture.md) |
| 6 | Algorithm Design & Formal Contribution | [`algorithms.md`](algorithms.md) |
| 7 | Expected Outcomes | [`expected-outcomes.md`](expected-outcomes.md) |
| 8 | Project Timeline | see below (§8) |
| — | References | [`references.md`](references.md) |

## §8 Project Timeline (Phase-1, aligned to PES reviews)

| PES milestone | Weeks | Deliverables |
|---|---|---|
| Zeroth Review (done) | — | Title/abstract, intro, lit survey, proposed system, timeline, references |
| Foundation | 1–4 | Reading; related-work table; RBI §6 clause; **schema locked**; architecture; paper outline |
| First Review | ~5–6 | Title/abstract, architectural design, algorithms, expected outcomes, references; vertical-slice code (target 30%) |
| Build core | 5–12 | Synthetic dataset; monotone XGBoost; Pydantic schema; DiCE adapter; Rego bundle; derivation tree; appeal composer; re-decisioning runtime; §6 wired |
| Second Review | ~13–14 | Detailed algorithm design; candidate contribution; intermediate results (E1/E3a/E5); references; target 80% code |
| Evaluate + write | 13–20 | E1–E6; soundness eval (E3+E4); CAS baseline; arXiv preprint; full draft |
| Third Review | ~19–20 | Overall design; experimental results; performance evaluation; model comparison; references; 100% code + demo; journal draft |
| Phase-1 ESA | post-internal | Olympus-template PPT + code walkthrough/demo + Q&A |

## Companion documents (not part of the report body, but referenced)
- Detailed algorithm design: `../second-review/detailed-algorithm-design.md`
- Evaluation frameworks: `../third-review/experimental-results-framework.md`, `../third-review/performance-evaluation-framework.md`, `../third-review/model-comparison-framework.md`
- Reviewer preparation: `../reviewer-preparation/`
- Compliance & gaps: `../review-analysis/`

## Academic-integrity statement
This report is original work. Literature is paraphrased and cited, not copied. No experimental result, dataset statistic, or model metric is fabricated; quantitative figures are labelled as targets or hypotheses until measured. Synthetic data is a disclosed methodology, not fabricated evidence. Facts, assumptions, hypotheses, and future work are separated throughout.

## Pre-submission checklist (guideline-driven)
- [ ] Ported into Overleaf ([GL] R3-5).
- [ ] Guide + HoD signatures ([PES] R4-4).
- [ ] References verified and in department style.
- [ ] Soundness wording is the region-based form everywhere (no circular phrasing).
- [ ] "Agentic" reframed to "agentic-ready."
- [ ] Demo reproducible from a fresh clone ([PES] R4-6).
- [ ] ≥50% internal marks secured across reviews ([PES] R4-3).
