# Pre-Submission Checklist — IEEE track (`ieee/paper/main.pdf`)

Blockers are listed first because they cannot be cleared by tooling. Nothing here
may be waved through: a wrong author name or a missing co-author is a harm to a
real person and an integrity problem for the venue, not a formatting nit.

## 🔴 BLOCKERS — human decision required

### B-1. Second author — spelling set, AFFILIATION still unverified
- **2026-07-29:** author instructed the spelling be changed to **"Pulkit Dwivedi"**.
  Applied in `ieee/paper/main.tex` (IEEE track only).
- **Still open:** the **affiliation** is externally unverified. A web check found two
  academics named Dr. Pulkit Dwivedi — Bennett University and IIIT Lucknow — and
  **no public record linking the name to Great Learning Bengaluru**.
- **Action before submission:** confirm with the guide directly (a) affiliation and
  title as they wish to be credited, and (b) that they consent to authorship on
  this paper. Neither can be settled from the repo or the open web.
- **Blast radius (12 files, both tracks).** If the spelling is wrong it is wrong
  everywhere:
  - *IEEE track (safe to fix now):* `ieee/paper/main.tex`, `ieee/paper/README.md`.
  - *M.Tech track (already submitted — see note):* `conference-paper/regcontest-ieee/{main.tex,README.md}`,
    `paper/overleaf/{main.tex,README.md}`, `paper/overleaf-phase1/{main.tex,README.md}`,
    `RegContest-Phase1/phase1-report/overleaf/main.tex`,
    `RegContest-Phase1-ESA-Submission/overleaf-phase1-report/main.tex`,
    `RegContest-Phase2-ESA-Submission/overleaf-journal-paper/{main.tex,README.md}`.
  - **Note:** the Phase-1/Phase-2 ESA packages were already submitted (zips at repo
    root). Retroactively editing a graded submission is a separate decision — raise
    the correction with the guide/institute rather than silently rewriting the
    academic record.

### B-2. Great Learning mentor co-authorship — DECIDED (two authors)
- **2026-07-29:** author decided **not** to add the GL programme mentors
  (Darapaneni, Paduri); the paper ships with two authors.
- Retained here as a record of the decision. If the programme later asserts a
  co-authorship requirement, resolve it **before** submission — adding or removing
  an author afterwards is far worse than getting it right now.

## 🟡 Should-fix before submission

- [ ] Venue metadata for the two remaining preprint citations if archival
      versions appear (`gaurav2025gaas` is now arXiv:2508.18765; `sudjianto2026`
      is SSRN 6567199, first author **L. Szpruch** — corrected 2026-07-29).
- [ ] Confirm the target venue's page limit (paper is 7 pp; many Tier-1 CFPs
      allow 8–10 with references excluded — check before trimming).
- [ ] Anonymise for double-blind venues (author block, acknowledgment section,
      and the repo URL in the reproducibility section all de-anonymise).
- [ ] Zenodo DOI minted for the artifact and cited in the paper.

## 🟢 Verified complete (2026-07-29)

- [x] Every number traces to a committed run (`experiments/*.json`); no claim
      exceeds its evidence.
- [x] 32 tests green; statement coverage 80% (re-decision core 82%).
- [x] Bibliography source-verified; known author errors fixed.
- [x] Unrun work (E7 panel, pilot, Lean, CatBoost, Kaggle-gated datasets)
      disclosed as unrun in Limitations and Threats to Validity.
- [x] Clean 7-page compile, no undefined references.

## ⛔ Never submit

`RegContest_Final_9.7plus.pdf` (root, user-supplied) contains fabricated results
— see ROADMAP v1.2. It must not be submitted anywhere under any circumstances.
