# Changelog

All notable changes to RegContest will be recorded here. The format loosely follows [Keep a Changelog](https://keepachangelog.com).

## [Unreleased]

### Added — 2026-07-05 · Phase-2 ESA deck + interactive demo (ESA-1 format)
- `presentations/esa2/RegContest_Phase2_ESA.pptx` (16 slides, built by `scripts/build_esa2_deck.js`,
  same Midnight-Executive style system): Phase-1 recap → ESA slide-13 mandate → item-by-item
  implementation with measured evidence (E4 72.9%→17.9% at 0 unsound, E1 87.4 ms p95, E6 100% vs
  baseline 0%) → demo map → honest limitations → conclusion → references.
- `presentations/esa2/RegContest_ESA2_Demo.html` — self-contained interactive walkthrough
  (7 pages × Problem/Theory/Code/Demo facets, same shell as the Phase-1 ESA demo): side-by-side
  witness-vs-certificates contest lab with score-bound visualisation, drift-guard toggles,
  Merkle disclose/verify/forge, card-limit second use case, animated agent trace, results board.
  The in-browser mirror engine was verified before shipping (0 unsound auto-decisions over a
  3,000-case sweep; every preset's auto-decision matches the embedded oracle; witness point is
  genuinely score-verified — fixing an internal inconsistency the ESA-1 demo engine had).
- `presentations/README.md` rewritten: full deck inventory, requirement mapping, Olympus-template
  and numbers-consistency notes.

### Added — 2026-07-04 · Phase-2 implementation (per ESA slide 13) + Phase-1 claims-audit closures
- Phase-2 traceability document `RegContest-Phase2/PHASE2.md` (ESA item → code → measured evidence).
- **Region enlargement** (ESA #1): score-certificate lattice (`certificates.py`) + two-sided bounds in the
  re-decisioning runtime; E4 escalation rate **72.9% → 17.9%** with **0** unsound auto-decisions in both modes.
  Phase-1 witness semantics kept as `mode="witness"` for comparison and v0.1-artifact fallback.
- **Policy-relevance drift detector** (ESA #2): `drift.py` (policy-bundle / clause-threshold / model /
  temporal-validity drift; `valid/degraded/stale`); `redecide(..., current=...)` escalates stale artifacts.
- **Multi-agent decision flow** (ESA #3, honestly scoped): `flows.py` — typed agent pipeline with per-agent
  provenance (`agent_trace`) and trace-completeness check; outcome bit-identical to the single pipeline.
- **Cryptographic verifiability, pre-ZKP step** (ESA #4): `merkle.py` — Merkle commitment over artifact fields,
  signed root, selective disclosure (`assembler.disclose`/`verify_disclosure`, `GET .../disclose/{field}`).
- **Second use case** (ESA #5): manifest abstraction `manifests.py`; card-limit-change manifest end-to-end
  through the same pipeline (decision → gated artifact → sound model-free re-decision).
- **E7 protocol** (ESA #6a): pre-registered user-study protocol `RegContest-Phase2/e7_user_study_protocol.md` (no human data yet).
- Artifact schema v0.2: `score_certificates`, `decision_cutoffs`, `agent_trace`, `merkle_root(+signature)`,
  `Clause.metric_id/op` — all optional; v0.1 artifacts stay readable.
- Phase-1 claims-audit closures: E6 recourse-quality harness (`scripts/eval_recourse.py` — 100% quantified /
  oracle-verified / evidence-mapped vs 0/0/0 for the reason-code baseline), per-stage latency (E1b),
  E2 re-decision vs full-re-run comparison, `Makefile` (`make demo`/`make eval`), `scripts/locustfile.py`
  (load run itself still pending — deck wording must stay "single-process eval" until executed).
- Tests: 24 total (10 Phase-1 + 14 Phase-2), including randomized oracle checks for the enlarged region
  and the card-limit manifest.

### Added — 2026-06-21 · Dataset enhancement, real-data backbone, fidelity validation, claims audit
- `data/` folder consolidating the dataset work; entry point `data/INDEX.md`.
- Dataset decision + plan (`data/README.md`): base-vs-enhanced layering, gaps G1–G4, 6-step plan.
- Enhanced synthetic generator `data/generate.py` (5 monotone features kept + 10 Indian-realistic context
  features + context-driven noisy label); sample `data/samples/applications_v2.csv` + `datacard.json`.
- Data card `data/datacard.md` with calibration table and known limitations.
- Real Indian dataset backbone: Kaggle `loan-approval-prediction-dataset` (numeric CIBIL + real labels) in
  `data/kaggle/`; schema-mapping adapter `data/external/adapter_kaggle_loan.py` that enhances only the 2
  missing fields; rationale + source comparison in `data/external/README.md`.
- Statistical fidelity validation: `data/validate_fidelity.py` (moments, SMD, KS, Wasserstein, KL/JS
  divergence) and `data/recalibrate.py` (fit-to-real + re-measure); write-up `data/fidelity_report.md`.
- Third-Review claims audit `RegContest-Phase1/review-analysis/claims-status.md` (done vs pending vs overclaim).

### Added
- Repository scaffolding: top-level structure, per-directory READMEs, gitignore.
- Project brief, 24-week plan, premortem in `planning/`.
- Architecture diagram (HTML + draw.io) in `design/architecture/`.
- Contestability artifact schema v0.1 in `design/schemas/`.
- RBI Digital Lending §6 mapping in `design/regulatory/`.
- Related work positioning in `paper/references/related_work.md`.
- Zeroth review deck (PowerPoint + PDF) in `presentations/zeroth_review/`.

### In progress
- Workspace UI demo in `ui/` — self-contained HTML build.

### Planned
- Reference implementation in `code/regcontest/` (Phase 2).
- Synthetic Indian retail credit dataset in `code/datasets/` (Phase 2).
- Workshop paper draft in `paper/` (Phase 3).
