# Reproduction provenance

Generated 2026-08-25 21:51 for the RegContest Phase-2
evidence package. This file exists so a reviewer can tie every reported number to a
specific tree state, environment and input file, rather than taking the report's word for
it.

## Source state

| | |
|---|---|
| Commit | `54215a445e6a2611ac616b6988947cd30373a4cb` (`54215a4`) |
| Branch | `main` |
| Working tree | **DIRTY — 53 uncommitted paths** |

> **Read this before citing the commit.** The working tree is not clean, so the
> commit hash above does **not** by itself pin the state that produced these
> results. Commit the tree and regenerate this file before submitting it as
> evidence. The uncommitted paths are listed at the end.

## Environment

| | |
|---|---|
| Python | 3.10.6 |
| Platform | Windows 10 |
| Package lockfile | [`requirements.lock.txt`](requirements.lock.txt) (87 pinned) |

## Input and output hashes (SHA-256)

Datasets are inputs; `experiments/*.json` are the committed runs every reported figure is
read from. No number in the report or papers is typed by hand — the builders read these
files and fail loudly if one is missing.

| File | Bytes | SHA-256 (first 32) |
|---|---:|---|
| `download.sh` | 914 | `5df1c14ece9567c2b52a905c241be0f0` |
| `german.data` | 79,793 | `b21f3d81db8071257d5ff1deaeba1fd4` |
| `heloc.csv` | 642,103 | `d08177838e0fd20c071702106787f026` |
| `taiwan.csv` | 2,728,312 | `303cf916663273a345671688c96e9be7` |
| `taiwan.xls` | 5,539,328 | `30c6be3abd8dcfd3e6096c828bad8c2f` |
| `experiments/heloc_drops.json` | 718 | `fba04e5a44bfabefbab9f4b60dafe935` |
| `experiments/index.json` | 1,812 | `9287c1f70a36a92850436d7a764b84a1` |
| `experiments/load_test.json` | 712 | `e249dda5ec36d7a600facd67080947e5` |
| `experiments/mesh.json` | 1,207 | `07b419e83370f612f81f38780e085afc` |
| `experiments/multiproduct.json` | 1,521 | `6ab28300d6d3b422d84b264c0a10dc69` |
| `experiments/results.json` | 259,752 | `88a31c0c6ef956ad939ec25876526514` |
| `experiments/timing.json` | 354 | `077778e0a16b0ce9bdee601954111f0e` |

Full digests: [`hashes.json`](hashes.json).

## Headline run

`experiments/results.json` records **309,600 evaluations** with
**unsound = 0**.

To regenerate it:

```bash
cd ieee/slice
python scripts/eval_ieee.py --seeds 10 --data-dir ../data --out ../experiments/results.json
```

This takes roughly forty minutes and requires the credit datasets. `data/heloc.csv` is not
redistributable under the FICO data-usage agreement; `data/download.sh` fetches it. See
`ieee/data/DATA_CARD.md` for provenance and licensing of each dataset.

## What the numbers do and do not establish

* "No unsound automatic decision was observed" reports **zero observed failures** across
  the tested battery. It bounds, but does not establish, the failure rate over all inputs.
  The guarantee for untested inputs rests on the box-soundness theorem under its stated
  assumptions.
* The Lean development machine-checks the idealised integer/order-theoretic theorem. The
  deployed accumulator is IEEE-754 float64 and is handled by conservative outward
  rounding, verified empirically rather than formally.
* HELOC figures describe the retained 7,087-row population only; 3,372 rows (32.2%) are
  excluded for special codes inside the monotone feature set.
* The three-product run is a portfolio-scale **simulation**. There is no deployment.
* The expert-panel study (E7) is pre-registered and **not run**.

## Uncommitted paths at generation time

```
M PES2PGE24DS217_Phase1_ESA_Submission_PES.zip
 M PES2PGE24DS217_Phase2_ESA_Submission_PES.zip
 M RegContest-Phase1-ESA-Submission/PES2PGE24DS217_Phase1_Journal_Paper_Draft_PES.pdf
 M RegContest-Phase1-ESA-Submission/PES2PGE24DS217_Phase1_Journal_Paper_Overleaf_PES.zip
R  RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_Phase1_ESA_Review_PPT.pptx -> RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_Phase1_ESA_Review_PPT_PES.pptx
R  RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_Phase1_Final_Report.pdf -> RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_Phase1_Final_Report_PES.pdf
R  RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_RegContest_Phase1_Implementation.ipynb -> RegContest-Phase1-ESA-Submission/RegContest-Phase1-ESA/PES2PGE24DS217_RegContest_Phase1_Implementation_PES.ipynb
 M RegContest-Phase1-ESA-Submission/overleaf-phase1-report/main.tex
 M RegContest-Phase1/phase1-report/overleaf/main.tex
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Journal_Paper_Overleaf_PES.zip
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Journal_Paper_Preview_PES.pdf
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Phase2_Final_Report_PES.docx
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Phase2_Final_Report_PES.pdf
 M RegContest-Phase2-ESA-Submission/PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb
 M RegContest-Phase2-ESA-Submission/README.txt
 M RegContest-Phase2-ESA-Submission/overleaf-journal-paper/main.tex
 M ieee/DELIVERABLES.md
 M ieee/paper/RegContest_Conference_Paper_IEEE.pdf
 M ieee/paper/RegContest_Conference_Paper_IEEE.tex
 M ieee/phase2/pdf/RegContest_Conference_Paper_IEEE.pdf
 M ieee/phase2/pdf/RegContest_Phase2_Report_Detailed_IEEE.pdf
 M ieee/phase2/report/RegContest_Phase2_Report_Detailed_IEEE.docx
 M ieee/phase2/report/_latex/report.aux
 M ieee/phase2/report/_latex/report.out
 M ieee/phase2/report/_latex/report.pdf
 M ieee/phase2/report/_latex/report.tex
 M ieee/phase2/report/_latex/report.toc
 M ieee/phase2/report/build_report_pdf.py
 M ieee/phase2/report/build_report_pes.py
 M ieee/phase2/report/latex_backend.py
 M ieee/phase2/report/sections.py
 D paper/overleaf-phase1/main.aux
 M paper/overleaf-phase1/main.pdf
 M paper/overleaf-phase1/main.tex
 D paper/overleaf/main.aux
 M paper/overleaf/main.pdf
 M paper/overleaf/main.tex
 M presentations/esa2/RegContest_Phase2_ESA.pptx
 M scripts/build_esa2_deck.js
 M scripts/build_phase1_final_report_docx.py
?? RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Journal_Paper_Preview_PES_v2.pdf
?? RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Phase2_Final_Report_PES_v2.docx
?? RegContest-Phase2-ESA-Submission/PES2PGE24DS217_Phase2_Final_Report_PES_v2.pdf
?? RegContest-Phase2-ESA-Submission/overleaf-journal-paper-v2/
?? RegContest-Phase2-ESA-Submission/overleaf-journal-paper/main.tex.v1-july-backup
?? ieee/artifact/hashes.json
?? ieee/artifact/requirements.lock.txt
?? ieee/phase2/report/_latex_v2/
?? ieee/phase2/report/build_report_pdf_v2.py
?? ieee/phase2/report/build_report_pes_v2.py
?? ieee/phase2/report/sections_v2.py
?? scripts/build_phase2_notebook_v2.py
```
