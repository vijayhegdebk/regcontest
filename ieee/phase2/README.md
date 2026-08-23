# RegContest — IEEE Track, Phase-2 Deliverables

Academic deliverable package for the IEEE research track, in the same shape as
the M.Tech Phase-2 submission (report · decks · notebook · claims ledger).

**This is IEEE-track work.** It lives entirely inside `ieee/` and does not
modify the submitted M.Tech record. The M.Tech Phase-1/2 packages at the repo
root remain the graded academic record and are untouched.

## Contents

| Deliverable | File | Build command |
|---|---|---|
| Technical report — **concise format** | [`report/RegContest_Phase2_Report_Concise_IEEE.docx`](report/RegContest_Phase2_Report_Concise_IEEE.docx) | `ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report.py` |
| Technical report — **detailed, PES layout** | [`report/RegContest_Phase2_Report_Detailed_IEEE.docx`](report/RegContest_Phase2_Report_Detailed_IEEE.docx) | `ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pes.py` |
| First review deck | [`presentations/RegContest_Phase2_First_Review_IEEE.pptx`](presentations/) | `node ieee/phase2/presentations/build_decks.js` |
| Second review deck | [`presentations/RegContest_Phase2_Second_Review_IEEE.pptx`](presentations/) | (same command) |
| Third / final review deck | [`presentations/RegContest_Phase2_Third_Review_IEEE.pptx`](presentations/) | (same command) |
| Implementation notebook | [`notebook/RegContest_Phase2_Implementation_IEEE.ipynb`](notebook/) | `ieee/.venv/Scripts/python.exe ieee/phase2/notebook/build_notebook.py` |
| **Claims ledger** | [`docs/claims-status.md`](docs/claims-status.md) | maintained by hand; every claim → its run |
| Viva / defence Q&A | [`docs/viva-qa.md`](docs/viva-qa.md) | — |

Related, outside this folder: the conference paper (`ieee/paper/RegContest_Conference_Paper_IEEE.pdf`),
the mechanised proof (`ieee/theory/BoxSoundness.lean`), the reproduction
artifact (`ieee/artifact/`), the roadmap (`ieee/ROADMAP.md`), and the
pre-submission blockers (`ieee/SUBMISSION_CHECKLIST.md`).

## Rebuild everything

```bash
bash ieee/artifact/reproduce.sh                                       # regenerate all runs
ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report.py      # concise report
ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pes.py  # PES-format report
node ieee/phase2/presentations/build_decks.js                         # 3 decks
ieee/.venv/Scripts/python.exe ieee/phase2/notebook/build_notebook.py
```

## 📄 PDFs — [`pdf/`](pdf/)

Every deliverable as PDF, ready to hand over.

| File | Pages |
|---|---|
| `RegContest_Phase2_Report_Detailed_IEEE.pdf` | **70** — the detailed research record |
| `RegContest_Conference_Paper_IEEE.pdf` | 8 — the brief paper |
| `RegContest_Phase2_Report_Concise_IEEE.pdf` | 8 — middle summary |
| `RegContest_Phase2_First_Review_IEEE.pdf` | 6 |
| `RegContest_Phase2_Second_Review_IEEE.pdf` | 6 |
| `RegContest_Phase2_Third_Review_IEEE.pdf` | 7 |

Regenerate:

```bash
# detailed report — typeset directly with XeLaTeX (contents pages auto-populate)
ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pdf.py
# decks + concise report + paper copy
powershell -ExecutionPolicy Bypass -File ieee/phase2/export_pdf.ps1
```

The detailed report goes through LaTeX rather than Word for two reasons that
both showed up in practice: its table of contents and list of figures populate
automatically (no "right-click → Update Field" step), and the Lean/Python
listings keep their Unicode operators — `∀`, `≤`, `∧`, `⟨⟩` — which every
monospace font installed on this machine lacks and which Word therefore drops
silently from the PDF.

### The deliverable split

| Document | Length | Role |
|---|---|---|
| **Conference paper** — `ieee/paper/RegContest_Conference_Paper_IEEE.pdf` | 8 pp | **Brief.** Methodology + a summary of the results. What goes to the venue. |
| **Phase-2 report (detailed)** — `report/RegContest_Phase2_Report_Detailed_IEEE.docx` | ~64 pp | **Everything.** Full formal development with complete proofs, all results, all per-seed data, negative results, source listings. The research record. |
| **Phase-2 report (concise)** — `report/RegContest_Phase2_Report_Concise_IEEE.docx` | ~20 pp | Middle summary, kept for readers who want the content without ceremony. |

**PES-layout detailed report** (`RegContest_Phase2_Report_Detailed_IEEE.docx`) follows the official
exemplar: title page, certificate with signature block and examiner lines,
declaration, acknowledgement, abstract, Word-field TOC + lists of
tables/figures, chapters 1–8, bibliography, appendices A–J. In Word,
right-click each field → *Update Field* to populate the contents pages.

Contents: 19 chapters/appendices, 56 sections, 36 tables (299 rows), 5 figures,
~985 lines of source and proof listings.

- **Ch. 4** — full formal development: every theorem stated and *proved* in
  steps (box soundness, equal decision power, leakage upper and lower bounds,
  submodular coverage, the O(1/k) gap law, the mixture guarantee), plus the
  algorithms in pseudocode and the refuted robustness bound with its
  counterexample.
- **Ch. 6** — all results including the four contestation distributions, the
  full 60-cell sensitivity grid, and both negative studies in detail.
- **Appendices** — A artifact schema · B the complete Lean proof source ·
  **C per-seed tables** (every aggregate re-derivable by hand) · D data cards
  with the HELOC exclusion analysis · E the unrun pre-registration verbatim ·
  F claims ledger · G reproduction commands · H threat model · I test suite ·
  **J full source of the five soundness-critical modules**.

**Front-matter honesty:** the certificate and declaration state that this
documents IEEE-track research *extending* Phase-2, and that the graded Phase-2
dissertation was submitted separately and is unmodified. It must not be
presented as the graded submission.

Builders read from `ieee/experiments/*.json` and `ieee/slice/eval_results.json`.
**No number is typed by hand in any builder** — a missing run causes a loud
failure rather than a stale or invented figure.

### Consistency check (run before submitting anything)

```bash
ieee/.venv/Scripts/python.exe ieee/phase2/docs/check_consistency.py
```

The paper hard-codes its numbers (LaTeX cannot read JSON); the Phase-2 builders
read them live. That asymmetry is how the two drift apart, so this script
compares every figure the paper cites against the committed runs and exits
non-zero on any mismatch. It has already caught one real drift.

Timing figures (`experiments/timing.json`) are the **median of five runs** with
the observed range reported — a single-process p95 varies with machine load, so
one draw is not a defensible number.

## Headline results (all from committed runs)

| Result | Value |
|---|---|
| Unsound automatic decisions | **0 / 309,600** evaluations (Wilson 95% upper bound 0.213%) |
| Escalation, band+box artifact (random battery) | 16.8 / 18.6 / 8.8 / 7.1% (synthetic / German / HELOC / Taiwan) |
| Mixed-feature escalation, box certificates vs dominance only | 17.7–28.3% vs 36.2–82.3% |
| Datasets | 4 (3 real public credit datasets, AUC 0.736–0.797), 10 seeds, 95% CIs |
| Statistical strength | Holm-adjusted p < 10⁻⁷, Cohen's d 5.0–13.8 |
| Box soundness | proved **and machine-checked in Lean 4** |
| Products at portfolio scale | 3 products, 9,000 applications → 8,342 artifacts, 100% clause coverage, 0 unsound |
| Systems | re-decision ≤ 0.73 ms p95; artifact overhead 85.8 → 22.3 ms p95; 500-client decide p95 10.2 s → 3.79 s |
| Test suite / coverage | 34 tests pass; 80% statements (re-decision core 82%) |

## Explicitly NOT claimed

- **No human-subject evidence.** The expert panel (E7) is pre-registered and
  **not run** — `ieee/study/PREREGISTRATION.md`.
- **No deployment.** No bank pilot, sandbox, or production figures.
- Mechanisation covers box soundness only, over ℤ.
- Zero-knowledge certificate verification: designed, not built.
- CatBoost and Kaggle-gated datasets: unevaluated.

Negative results are published rather than buried: a global KD-box mesh that
does not scale, a grid witness index that does not hit, a proposed robustness
bound that is false, and the thin-file population the monotone region excludes.
See `docs/claims-status.md` §E.

**The paper for this work is `ieee/paper/RegContest_Conference_Paper_IEEE.pdf`.** Before submitting
anything, read `ieee/SUBMISSION_CHECKLIST.md` — it lists the open blockers.
