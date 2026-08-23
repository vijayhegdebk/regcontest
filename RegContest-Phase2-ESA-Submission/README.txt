================================================================================
RegContest — Project Phase-2 End-Semester Assessment (ESA) Submission
================================================================================
Student : Vijay Hegde
SRN     : PES2PGE24DS217
Program : M.Tech (Data Science), PES University + Great Learning
Guide   : Dr. Pulkit Dwedi
Title   : RegContest: Contestability-by-Construction for Regulated Banking AI —
          A Decision-Time Artifact with Provably Sound, Model-Free
          Re-Decisioning and a Certificate-Enlarged Re-Decidable Region
Date    : July 2026

CONTENTS
--------------------------------------------------------------------------------
1. PES2PGE24DS217_Phase2_Final_Report_PES.pdf
   Final Phase-2 ESA report (PES final-report format: certificate, declaration,
   abstract, chapters 1-7, bibliography). The .docx source is included alongside
   for any corrections indicated during assessment.

2. PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx
   Phase-2 ESA review presentation (16 slides): Phase-1 recap, the Phase-2
   mandate item by item, the region-enlargement result (escalation 72.9% ->
   17.9% at zero unsound decisions), drift guard, Merkle selective disclosure,
   second use case, measured results E1-E6, demonstration plan, limitations.

3. PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb
   Jupyter notebook containing the COMPLETE code implementation - every source
   file of the reference implementation embedded as executable cells - followed
   by an end-to-end executed run: model training (monotone XGBoost), the 9-step
   demo, evaluations E1-E5 and E6, and the 24-test suite (all passing). All
   outputs are captured in the notebook. To re-run: open in Jupyter, run all
   cells top-to-bottom in an empty folder (Python 3.10+; pip install pydantic
   cryptography numpy xgboost scikit-learn pytest).

4. PES2PGE24DS217_Journal_Paper_Overleaf_PES.zip
   Overleaf-ready journal paper (IEEEtran). Upload the zip on overleaf.com via
   New Project -> Upload Project; compiler pdfLaTeX; main document main.tex.
   The same files are in the overleaf-journal-paper/ folder for direct reading,
   and a compiled preview is included: PES2PGE24DS217_Journal_Paper_Preview_PES.pdf

INTEGRITY NOTE
--------------------------------------------------------------------------------
Every quantitative figure across all four deliverables is a real measurement
produced by the reference implementation on a disclosed synthetic dataset
(seeded generator; single-process evaluation). Nothing is presented as
production performance. Items pending human/external execution are stated as
such in every document: the E7 user study (protocol pre-registered), the
30-minute load test (scripted), and real-bank integration (out of scope).
================================================================================
