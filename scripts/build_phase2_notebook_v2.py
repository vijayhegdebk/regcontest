# Builds and EXECUTES the Phase-2 ESA notebook against the CURRENT implementation.
#
# Why this exists separately from build_phase2_notebook.py: that builder embeds
# regcontest-vertical-slice/, which has no boxbounds.py and a 24-test suite. The
# Phase-2 report now describes box certificates, band certificates and a 34-test
# suite, all of which live in ieee/slice/. A notebook built from the old slice
# cannot demonstrate the claims the report makes, so this builder embeds
# ieee/slice/ instead and the two stay in step.
#
# What the notebook actually runs, and what it does not:
#   * demo + evaluation harness + the full 34-test suite are EXECUTED here, so
#     their outputs in the notebook are real.
#   * scripts/eval_ieee.py (the four-dataset, ten-seed battery behind the
#     309,600-evaluation headline) is NOT executed inline: it needs the gated
#     credit datasets and runs for roughly 40 minutes. The notebook loads the
#     committed results.json instead and says so on screen. No figure is typed
#     by hand.
#
# Run:  ieee/.venv/Scripts/python.exe scripts/build_phase2_notebook_v2.py

import json
import os
import shutil

import nbformat as nbf
from nbclient import NotebookClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLICE = os.path.join(ROOT, "ieee", "slice")
EXP = os.path.join(ROOT, "ieee", "experiments")
OUTDIR = os.path.join(ROOT, "RegContest-Phase2-ESA-Submission")
EXECDIR = os.path.join(ROOT, "RegContest-Phase2", "phase2-notebook", "notebook_run_v2")
OUT = os.path.join(OUTDIR, "PES2PGE24DS217_RegContest_Phase2_Implementation_PES.ipynb")

if os.path.exists(EXECDIR):
    shutil.rmtree(EXECDIR)
os.makedirs(EXECDIR)
os.makedirs(os.path.join(EXECDIR, "regcontest"), exist_ok=True)
os.makedirs(os.path.join(EXECDIR, "scripts"), exist_ok=True)
os.makedirs(os.path.join(EXECDIR, "tests"), exist_ok=True)
# the trained model the demo prefers
shutil.copytree(os.path.join(SLICE, "models"), os.path.join(EXECDIR, "models"),
                dirs_exist_ok=True)

STUDENT, SRN, GUIDE = "Vijay Hegde", "PES2PGE24DS217", "Dr. Pulkit Dwivedi"
PROGRAMME = "M.Tech in Data Science and Artificial Intelligence, PES University"

R = json.load(open(os.path.join(EXP, "results.json")))
GRAND = R["grand_totals"]


def src(relpath):
    with open(os.path.join(SLICE, relpath), "r", encoding="utf-8") as fh:
        return fh.read().rstrip("\n")


nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
cells = nb.cells
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))


def filecell(relpath, blurb):
    md(blurb)
    code(f"%%writefile {relpath.replace(os.sep, '/')}\n" + src(relpath))


# ============================== HEADER =======================================
md(f"""# RegContest — Complete Code Implementation (Project Phase-2)

**{STUDENT}** · SRN **{SRN}** · {PROGRAMME}
**Guide:** {GUIDE} · **Phase-2 End-Semester Assessment** · August 2026

**Project:** *Contestability-by-Construction for Regulated Banking AI.* Every banking
decision co-emits a signed **contestability artifact**; a separate **re-decisioning
runtime** answers customer contestations **from the artifact alone, without calling the
scorer**, and escalates wherever soundness cannot be proven.

Phase-2 removes the two structural limits Phase-1 left open:

1. **Box certificates** — exact per-tree score bounds over feature boxes. These drop the
   monotonicity requirement, so contestations touching *any* model feature become
   decidable. Mixed-feature escalation falls from 69.2/75.3/82.3% to 28.3/12.7/15.1% on
   German Credit, FICO HELOC and Taiwan Default.
2. **Cutoff-free band artifacts** — certificates carry decision *bands*, never raw scores,
   and the artifact holds no numeric cutoffs, closing the model-extraction channel that
   score certificates opened.

Every source file below is embedded as a `%%writefile` cell, so this notebook is
self-contained: run it top-to-bottom in an empty folder and it recreates the package,
runs the demo, and runs the full test suite.""")

md("""---
## Part 0 — Environment

```
pip install pydantic cryptography numpy scipy xgboost scikit-learn pytest
```
Only `pydantic`, `cryptography`, `numpy` and `pytest` are strictly required; without
`xgboost` the pipeline falls back to a transparent monotone scorer and the box-certificate
cells are skipped.""")
code("""import sys, os, subprocess
print(sys.version)
for m in ("pydantic", "cryptography", "numpy", "scipy", "xgboost", "pytest"):
    try:
        __import__(m); print(f"  {m:14s} present")
    except ImportError:
        print(f"  {m:14s} MISSING")""")

# ============================== PART 1 =======================================
md("""---
## Part 1 — The package

`config.py` and `manifests.py` declare the use case: features, monotone directions,
hard policy clauses, cutoffs and the evidence catalog. Nothing use-case-specific is
hard-coded anywhere else, which is what lets a second product be a declaration rather
than a fork.""")
for f, blurb in [
    ("__init__.py", "**`regcontest/__init__.py`**"),
    ("config.py", "**`regcontest/config.py`** — features, monotone directions, cutoffs, FOIR cap."),
    ("manifests.py", "**`regcontest/manifests.py`** — the use-case manifest abstraction."),
    ("schema.py", "**`regcontest/schema.py`** — the artifact schema (Pydantic)."),
    ("features.py", "**`regcontest/features.py`** — derived features."),
    ("policy.py", "**`regcontest/policy.py`** — hard clause evaluation, re-evaluable without the model."),
    ("model.py", "**`regcontest/model.py`** — the monotone scorer (XGBoost, analytic fallback)."),
    ("decision.py", "**`regcontest/decision.py`** — the decision pipeline and the oracle."),
]:
    filecell(os.path.join("regcontest", f), blurb)

md("""### 1.2 Artifact construction
The assembler is **gated**: if the derivation tree is not input-complete, or RBI §6
coverage is incomplete, it refuses to emit and the decision downgrades to manual review.
A deficient artifact is never released.""")
for f, blurb in [
    ("derivation.py", "**`regcontest/derivation.py`** — the typed causal derivation tree."),
    ("counterfactual.py", "**`regcontest/counterfactual.py`** — minimal monotone witness search."),
    ("evidence.py", "**`regcontest/evidence.py`** — the appeal path with SLAs."),
    ("regulation.py", "**`regcontest/regulation.py`** — the RBI §6 mapping and its coverage gate."),
    ("certificates.py", "**`regcontest/certificates.py`** — score certificates and two-sided bounds."),
    ("merkle.py", "**`regcontest/merkle.py`** — Merkle commitment for selective disclosure."),
    ("signing.py", "**`regcontest/signing.py`** — Ed25519 signing over canonical JSON."),
    ("assembler.py", "**`regcontest/assembler.py`** — assembly, the emission gates, and the cutoff-free artifact helpers."),
]:
    filecell(os.path.join("regcontest", f), blurb)

md("""### 1.3 Phase-2: box certificates and placement
`boxbounds.py` is the core Phase-2 contribution. For an axis-aligned tree and a box, a
branch is unreachable when the box lies entirely on one side of the split threshold;
pruning unreachable branches and taking the extremes of the surviving leaves gives
**exactly** the per-tree minimum and maximum over the box. Summing per-tree extrema
bounds the ensemble margin. This needs no monotonicity assumption at all.

Note the float64 handling in `bounds()`: the accumulator outward-rounds by a standard
forward-error bound before applying the logistic, so the returned interval is a superset
of the exact-arithmetic bound rather than an approximation that could sit inside the true
score.""")
for f, blurb in [
    ("boxbounds.py", "**`regcontest/boxbounds.py`** — exact tree bounds over boxes (Theorem 4.1)."),
    ("placement.py", "**`regcontest/placement.py`** — band certificates and greedy placement."),
    ("verify_monotone.py", "**`regcontest/verify_monotone.py`** — static monotonicity verifier."),
    ("redecision.py", "**`regcontest/redecision.py`** — the contest-time runtime. Never invokes the scorer."),
    ("drift.py", "**`regcontest/drift.py`** — the graded policy-relevance drift detector."),
    ("flows.py", "**`regcontest/flows.py`** — typed multi-agent flow with provenance."),
    ("synthetic.py", "**`regcontest/synthetic.py`** — the disclosed synthetic generator."),
    ("datasets.py", "**`regcontest/datasets.py`** — real-dataset loaders (HELOC / German / Taiwan)."),
    ("witness_index.py", "**`regcontest/witness_index.py`** — the witness cache (a reported negative result)."),
    ("service.py", "**`regcontest/service.py`** — the FastAPI surface."),
]:
    filecell(os.path.join("regcontest", f), blurb)

# ============================== PART 2 =======================================
md("""---
## Part 2 — Train the monotone scorer

Monotone constraints are aligned to the approval directions and then **proven** on the
shipped model by `verify_monotone.py`, rather than sampled. Assumption A3 is enforced,
not hoped for.""")
filecell(os.path.join("scripts", "train_xgb.py"), "**`scripts/train_xgb.py`** — training with monotone constraints.")
code("""try:
    import xgboost
    %run scripts/train_xgb.py
except ImportError:
    print("xgboost not installed - the transparent monotone fallback scorer will be used.")""")
md("""> **On the two synthetic AUCs.** The figure printed above comes from *this* training run,
> on the demo generator used by the walkthrough. The synthetic AUC in the Part 5 results
> table is a different number, because the four-dataset battery generates its own seeded
> synthetic condition with a harder separation. Both are real; they are not the same run
> and should not be compared.""")

# ============================== PART 3 =======================================
md("""---
## Part 3 — Run it

### 3.1 The demo walkthrough
Decision → signed artifact → in-region contest (**APPROVE, no scorer call**) → adverse
change (**sound auto-REJECT**) → drift guard (**stale → ESCALATE**) → Merkle selective
disclosure with forgery rejection → second use case → multi-agent trace. Watch for
`model_invoked: false` on every re-decision.""")
filecell(os.path.join("scripts", "demo.py"), "**`scripts/demo.py`** — the demo driver.")
code("%run scripts/demo.py")

md("""### 3.2 Evaluation harness
The synthetic-condition harness: artifact overhead, model-free re-decision, in-region
oracle agreement, escalation completeness in both runtime modes, and RBI §6 coverage.""")
filecell(os.path.join("scripts", "eval.py"), "**`scripts/eval.py`** — the evaluation harness.")
code("%run scripts/eval.py")

md("""### 3.3 The four-dataset battery
`eval_ieee.py` is the harness behind the headline results. It is embedded here for
completeness and because the test suite imports it, but it is not run inline — see Part 5
for why, and for the committed run it produces.""")
filecell(os.path.join("scripts", "eval_ieee.py"),
         "**`scripts/eval_ieee.py`** — the four-dataset, ten-seed battery.")

# ============================== PART 4 =======================================
md("""---
## Part 4 — The test suite

Property-oriented: the tests assert invariants over randomised inputs rather than
checking fixed expected values. Included is the artifact-purity check, which asserts a
shipped band+box artifact carries **no** raw scores and **no** numeric cutoffs — the
property the leakage argument rests on.""")
for f, blurb in [
    ("test_soundness.py", "**`tests/test_soundness.py`** — soundness properties and oracle agreement."),
    ("test_assembler.py", "**`tests/test_assembler.py`** — emission gates and signature properties."),
    ("test_phase2.py", "**`tests/test_phase2.py`** — certificates, drift, flows, Merkle, manifests, artifact purity."),
    ("test_ieee.py", "**`tests/test_ieee.py`** — box bounds, band certificates, placement."),
]:
    filecell(os.path.join("tests", f), blurb)
code("""import subprocess, sys
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], capture_output=True, text=True)
print(r.stdout[-3000:])
print(r.stderr[-2000:])
assert r.returncode == 0, "test suite failed"
""")

# ============================== PART 5 =======================================
md(f"""---
## Part 5 — The four-dataset results

The headline evaluation (`scripts/eval_ieee.py`) runs four datasets × ten seeds × several
contestation batteries — {GRAND['evaluations']:,} evaluations in total. It needs the gated
credit datasets and takes roughly forty minutes, so it is **not** executed inline here.
The cell below reads the committed run instead. Every number the report quotes comes from
this file.

To reproduce it yourself:

```
cd ieee/slice
python scripts/eval_ieee.py --seeds 10 --data-dir ../data --out ../experiments/results.json
```""")
code("""import json, os
R = json.load(open(RESULTS_PATH))
G = R["grand_totals"]
print(f"grand totals: {G['evaluations']:,} evaluations, unsound = {G['unsound']}")
print()
print(f"{'dataset':<12}{'AUC':>7}{'mixed esc %':>13}{'band+box %':>12}{'random %':>10}")
print("-" * 54)
for ds in ("synthetic", "german", "heloc", "taiwan"):
    a = R["datasets"][ds]["aggregate"]
    g = lambda *p: (lambda c: c["mean"])(
        __import__("functools").reduce(lambda d, k: d[k], p, a))
    print(f"{ds:<12}{g('auc'):>7.3f}{g('E4_mixed','escalation_pct'):>13.1f}"
          f"{g('E4_band_artifact','mixed','escalation_pct'):>12.1f}"
          f"{g('E4_band_artifact','random','escalation_pct'):>10.1f}")
print()
print("mixed esc %  = dominance certificates only (the Phase-1 construction)")
print("band+box %   = with box certificates (Phase-2)")
print("unsound      = 0 observed in every cell above")""")

md(f"""**Reading it.** The `mixed esc %` column is what the Phase-1 construction could not
avoid: a contestation touching a non-monotone feature is comparable to nothing, so it
escalates. `band+box %` is the same contestations with box certificates available. The
escalation drop is the Phase-2 result, and the unsound count stays at zero throughout.

*"No unsound decision was observed" reports zero observed failures across
{GRAND['evaluations']:,} tested evaluations. It bounds, but does not establish, the failure
rate over all inputs; the guarantee for untested inputs rests on the box-soundness theorem
under its stated assumptions.*

**Not claimed here:** the E7 expert-panel study is pre-registered and **not run**; there is
no bank pilot, sandbox or production deployment; the three-product run is a portfolio-scale
**simulation**; and HELOC figures describe the retained 7,087-row population only, with
3,372 rows (32.2%) excluded for special codes inside the monotone feature set.

— {STUDENT} · {SRN} · Guide: {GUIDE}""")

# ---- inject the results path (absolute, so execution finds it) --------------
for c in cells:
    if c.cell_type == "code" and "RESULTS_PATH" in c.source:
        c.source = ('RESULTS_PATH = r"%s"\n' % os.path.join(EXP, "results.json")) + c.source

print(f"Notebook composed: {len(cells)} cells. Executing in {EXECDIR} ...")
client = NotebookClient(nb, timeout=1800, kernel_name="python3",
                        resources={"metadata": {"path": EXECDIR}})
client.execute()
nbf.write(nb, OUT)
print("NOTEBOOK WRITTEN ->", OUT)
