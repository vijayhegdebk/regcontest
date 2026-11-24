================================================================================
RegContest — Project Phase-2 End-Semester Assessment (ESA) Submission
================================================================================
Student : Vijay Hegde BK
SRN     : PES2PGE24DS217
Program : M.Tech in Data Science and Artificial Intelligence, PES University
Guide   : Dr. Pulkit Dwivedi
Title   : RegContest: Contestability-by-Construction for Regulated Banking AI —
          Leakage-Minimal Artifacts with Certified Box Bounds: Sound Model-Free
          Re-Decisioning on Four Credit Datasets
Period  : May 2026 – October 2026

CONTENTS
--------------------------------------------------------------------------------
1. PES2PGE24DS217_Phase2_Final_Report_PES.pdf
   Phase-2 ESA report in PES final-report format: title page, certificate,
   declaration, acknowledgement, abstract, TOC and lists of tables/figures,
   chapters 1-8, bibliography, and appendices A-J. The .docx source is included
   alongside for any corrections indicated during assessment.

   A second edition is provided: *_PES_v2.pdf / *_PES_v2.docx. The two are the
   same document — identical results, tables, theorems and appendices — and
   differ only in prose style. v2 is a language-edited pass. Submit whichever
   reads better; do not submit both as separate works.

2. PES2PGE24DS217_Phase2_ESA_Review_PPT_PES.pptx
   Phase-2 ESA review presentation (16 slides): the problem and the Phase-1
   coverage gap, box certificates and the four-dataset result, the leakage
   treatment, drift guard, Merkle selective disclosure, the measured results
   table, demonstration plan, and limitations. Figures match item 1.

3. PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb
   Jupyter notebook containing the complete code implementation as executable
   cells, followed by an end-to-end EXECUTED run with all outputs captured:
   model training with monotone constraints, the demo walkthrough (watch for
   model_invoked: false on every re-decision), the evaluation harness, and the
   full test suite (32 passed, 2 skipped where LightGBM is absent).

   Every module behind the report's claims is embedded, including boxbounds.py
   (exact tree bounds over boxes), placement.py (band certificates), and the
   four-dataset harness eval_ieee.py.

   To re-run: open in Jupyter and run all cells top-to-bottom in an empty
   folder (Python 3.10+; pip install pydantic cryptography numpy scipy xgboost
   scikit-learn pytest).

   One deliberate exception: eval_ieee.py is embedded and readable but NOT run
   inline, because it needs the gated credit datasets and takes roughly forty
   minutes. The notebook loads the committed results.json instead and prints
   the four-dataset table from it, with the reproduction command shown on
   screen. No figure in the notebook is typed by hand.

4. PES2PGE24DS217_Journal_Paper_Overleaf_PES.zip
   Overleaf-ready paper in the PES-provided Springer sn-article template
   (Springer_Latex_Package), with figures; sn-jnl.cls included.
   Upload the zip on overleaf.com via
   New Project -> Upload Project; compiler pdfLaTeX; main document main.tex.
   The same files are in overleaf-journal-paper/ for direct reading, with a
   compiled preview at PES2PGE24DS217_Journal_Paper_Preview_PES.pdf.

   As with the report, a language-edited edition is provided:
   overleaf-journal-paper-v2/ and PES2PGE24DS217_Journal_Paper_Preview_PES_v2.pdf.
   Same results and citations; prose differs only.

5. PROVENANCE.md · hashes.json · requirements.lock.txt
   The reproduction evidence package. PROVENANCE.md records the source commit
   and whether the working tree was clean, the Python version and platform, and
   SHA-256 digests of every input dataset and every committed results file, plus
   the exact command that regenerates the headline run. hashes.json holds the
   full digests; requirements.lock.txt pins the environment.

   No figure in items 1-4 is typed by hand: the builders read the committed
   runs listed here and fail loudly if one is missing.

HEADLINE RESULTS (item 1 and item 4)
--------------------------------------------------------------------------------
Four credit datasets — FICO HELOC, UCI German Credit, UCI Taiwan Default, and a
disclosed synthetic condition — with monotonicity-constrained XGBoost (AUC
0.736-0.797 on the real data) and a LightGBM replication. Ten seeds throughout.

  * Box certificates cut mixed-feature escalation from 69.2/75.3/82.3% to
    28.3/12.7/15.1% on German Credit, HELOC and Taiwan Default.
  * No unsound automatic decision was observed in 309,600 tested evaluations
    (per-battery Wilson 95% upper bound 0.21%).
  * Box soundness is machine-checked in Lean 4; scorer monotonicity is proven
    statically for all 80 shipped models.
  * Artifact-generation overhead 22.0 ms at p95; contest-time re-decision is
    sub-millisecond.

INTEGRITY NOTE
--------------------------------------------------------------------------------
Every quantitative figure in items 1 and 4 traces to a committed, seeded
experimental run. Nothing is presented as production performance.

Stated limits, repeated in the documents themselves:
  * "No unsound decision was observed" reports zero observed failures in the
    tested battery. It bounds, but does not establish, the failure rate over all
    inputs; the guarantee for untested inputs rests on the box-soundness theorem
    under its stated assumptions.
  * The Lean proof covers the idealised integer/order-theoretic theorem. The
    deployed accumulator is float64 and is handled by conservative outward
    rounding, verified empirically rather than formally.
  * HELOC figures describe the retained 7,087-row population only: 3,372 rows
    (32.2%) are excluded for special codes inside the monotone feature set.
  * The three-product run is a portfolio-scale SIMULATION, not a deployment.
  * The E7 expert-panel study is pre-registered and NOT RUN. There is no bank
    pilot, sandbox or production deployment, and none is claimed.
  * Contestation distributions are simulated even on real data, so these are
    technical coverage and soundness results, not evidence of improved customer
    outcomes.

All four items are built from the same committed runs and are consistent with
each other.
================================================================================
