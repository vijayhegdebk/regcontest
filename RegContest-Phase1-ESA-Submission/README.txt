================================================================================
RegContest — Project Phase-1 End-Semester Assessment (ESA) Submission
================================================================================
Student : Vijay Hegde
SRN     : PES2PGE24DS217
Program : M.Tech (Data Science), PES University + Great Learning
Guide   : Dr. Pulkit Dwedi
Title   : RegContest: Contestability-by-Construction for Regulated Banking AI —
          A Decision-Time Artifact with Provably Sound, Model-Free Re-Decisioning
Period  : January – June 2026

CONTENTS
--------------------------------------------------------------------------------
1. PES2PGE24DS217_Phase1_Final_Report_PES.pdf
   Final Phase-1 report, typeset with LaTeX from the official PES dissertation
   template (main.tex): logo title page, Certificate, Declaration,
   Acknowledgement, Abstract, TOC / List of Figures / List of Tables, chapters
   1-7, Bibliography. The LaTeX source is in overleaf-phase1-report/ and as an
   upload-ready zip:

2. PES2PGE24DS217_Phase1_Final_Report_PES.docx
   The same final report as an editable Word document (same title page,
   certificate, declaration, abstract, chapters 1-7, tables, figures and
   bibliography as the PDF), for reviewers who prefer Word.

3. PES2PGE24DS217_Phase1_Report_Overleaf_PES.zip
   The same report as an Overleaf project (main.tex + pes_logo.png + figures).
   Upload on overleaf.com via New Project -> Upload Project; compiler pdfLaTeX;
   main document main.tex.

4. PES2PGE24DS217_Phase1_ESA_Review_PPT_PES.pptx
   Phase-1 ESA review presentation: problem, research gap, artifact schema,
   architecture, soundness theorems, vertical-slice demo plan, measured results
   (E1/E3/E4/E5), limitations and Phase-2 scope.

5. PES2PGE24DS217_RegContest_Phase1_Implementation_PES.ipynb
   Jupyter notebook containing the COMPLETE code implementation - every source
   file embedded as executable cells - followed by an executed Phase-1 run:
   monotone XGBoost training, the Phase-1 walkthrough (decision -> signed
   artifact -> tamper detection -> witness-mode re-decision with no model call
   -> escalations), the evaluation harness, and the 10 Phase-1 tests (all
   passing). To re-run: open in Jupyter, run all cells top-to-bottom in an
   empty folder (Python 3.10+).

6. PES2PGE24DS217_Phase1_Journal_Paper_Overleaf_PES.zip
   Journal paper version (DRAFT) - the Phase-1 third-review deliverable - as an
   Overleaf-ready IEEEtran project, with a compiled preview:
   PES2PGE24DS217_Phase1_Journal_Paper_Draft_PES.pdf

INTEGRITY NOTE
--------------------------------------------------------------------------------
Every quantitative figure across all deliverables is a real measurement
produced by the reference implementation on a disclosed synthetic dataset
(seeded generator; single-process evaluation): overhead 79.795 ms p95 (budget
100 ms), 453/453 in-region oracle agreement, 0 unsound automatic decisions
across 654 random contestations, 100% RBI §6 coverage. Nothing is presented as
production performance. The Phase-1 escalation rate (478/654) is stated openly;
enlarging the region soundly is Phase-2 scope.
================================================================================
