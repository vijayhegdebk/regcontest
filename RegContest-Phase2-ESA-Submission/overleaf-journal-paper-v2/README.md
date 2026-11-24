# RegContest — Paper (Overleaf project, Springer sn-article template)

**Vijay Hegde BK · SRN PES2PGE24DS217 · Guide: Dr. Pulkit Dwivedi**
M.Tech (Data Science), PES University + Great Learning — Project Phase-2

## How to use on Overleaf

1. Go to overleaf.com → **New Project → Upload Project** and upload the zip
   containing this folder (or add these files to the existing shared project).
2. Compiler: **pdfLaTeX** · Main document: **`main.tex`** (Springer Nature
   sn-article template, as provided in the programme's Springer_Latex_Package;
   `sn-jnl.cls` is included in this folder). Upload `sn-jnl.cls` and the four
   PNG figures alongside `main.tex`.
3. Recompile. The bibliography is inlined (`thebibliography`), so no `.bib`
   run is needed.

## Contents

- `main.tex` — the complete paper: abstract, introduction, related work,
  framework, formal results (Theorems 1–2), certificate-based region
  enlargement, drift/disclosure/flows/manifests, evaluation (E1–E6),
  discussion, limitations, conclusion, 23 references.

## Integrity notes

- Every quantitative figure in the paper is a real measurement from the
  reference implementation (`regcontest-vertical-slice/`, eval run of
  2026-07-04) on a **disclosed synthetic dataset** — none are targets,
  none are production claims.
- Pending items are stated in the paper as pending: E7 user study
  (pre-registered, not run), 30-minute load test (scripted, not run),
  real-bank integration (out of scope).
- Target venues (from the Phase-1 plan): FAccT / AIES / ICAIF. For
  double-blind submission, strip the author block and the two `\thanks`
  notes in `main.tex`.
