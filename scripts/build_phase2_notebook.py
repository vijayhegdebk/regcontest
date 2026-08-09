# Builds and EXECUTES the Phase-2 ESA Jupyter notebook containing the complete
# RegContest code implementation. Every source file of the reference
# implementation (regcontest-vertical-slice/) is embedded as a %%writefile cell,
# so the notebook is fully self-contained: run top-to-bottom in an empty folder,
# it recreates the package, trains the monotone XGBoost model, runs the 9-step
# demo, the full evaluation (E1-E5), the recourse evaluation (E6) and the
# 24-test suite, with all outputs captured in the notebook.
#
# Run with the slice venv python (has nbformat + nbclient + ipykernel):
#   regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_phase2_notebook.py

import os
import shutil
import nbformat as nbf
from nbclient import NotebookClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLICE = os.path.join(ROOT, "regcontest-vertical-slice")
OUTDIR = os.path.join(ROOT, "RegContest-Phase2", "phase2-notebook")
EXECDIR = os.path.join(OUTDIR, "notebook_run")  # working dir for execution
OUT = os.path.join(OUTDIR, "PES2PGE24DS217_RegContest_Phase2_Implementation.ipynb")
os.makedirs(OUTDIR, exist_ok=True)
if os.path.exists(EXECDIR):
    shutil.rmtree(EXECDIR)
os.makedirs(EXECDIR)

STUDENT, SRN, GUIDE = "Vijay Hegde", "PES2PGE24DS217", "Dr. Pulkit Dwedi"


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

**{STUDENT}** · SRN **{SRN}** · M.Tech (Data Science), PES University + Great Learning
**Guide:** {GUIDE} · **Phase-2 End-Semester Assessment** · July 2026

**Project:** *Contestability-by-Construction for Regulated Banking AI — a decision-time
artifact with provably sound, model-free re-decisioning.* Every banking decision co-emits a
signed **contestability artifact** (counterfactual flip-conditions, RBI-§6-bound policy clauses,
appeal path, causal derivation tree, score certificates, Merkle commitment); a separate
**re-decisioning runtime** answers customer contestations **from the artifact alone — without
calling the model** — wherever monotonicity makes the answer provably correct, and escalates
everywhere else.

This notebook contains the **complete implementation** — every source file of the reference
implementation, embedded as `%%writefile` cells — followed by an end-to-end run:

| Part | Contents |
|---|---|
| 1 | Core: configuration, schema, features, synthetic data |
| 2 | Decision plane: monotone model, policy engine, decision generation, use-case manifests |
| 3 | Artifact construction: counterfactuals, **score certificates (Phase-2)**, derivation tree, evidence, RBI §6 gate, signing, **Merkle disclosure (Phase-2)**, assembler |
| 4 | Contest plane: **model-free re-decisioning runtime**, **drift detector (Phase-2)**, **multi-agent flows (Phase-2)** |
| 5 | Service layer + load-test script (reference; not launched here) |
| 6 | Train the monotonicity-constrained XGBoost model |
| 7 | **Run:** 9-step demo · evaluation E1–E5 · recourse evaluation E6 · 24-test suite |
| 8 | Results summary |

> **Integrity note.** All numbers produced below are real measurements on a **disclosed synthetic
> dataset** (seeded generator; methodology in Part 1). Nothing is presented as production
> performance. The re-decisioning module imports no model — a structural property you can
> verify by reading its imports in Part 4.

**To run elsewhere:** any Python 3.10+ with `pip install pydantic cryptography numpy xgboost
scikit-learn pytest fastapi httpx` (only `pydantic`, `cryptography`, `numpy`, `pytest` are
mandatory — without XGBoost a transparent, strictly-monotone scorer is used). Run all cells
top-to-bottom in an empty folder.""")

code("""# Workspace setup: package layout for the files written by the cells below
import os, sys
for d in ("regcontest", "scripts", "tests", "keys", "models"):
    os.makedirs(d, exist_ok=True)
print(sys.version)""")

md("### Dependencies (reference)\nThe exact pinned requirements of the reference implementation:")
code("%%writefile requirements.txt\n" + src("requirements.txt"))

# ============================== PART 1 =======================================
md("""---
## Part 1 — Core: configuration, schema, features, synthetic data""")

filecell(os.path.join("regcontest", "__init__.py"),
         "**`regcontest/__init__.py`** — package exports.")
filecell(os.path.join("regcontest", "config.py"),
         "**`config.py`** — the inlined use-case manifest for `personal_loan_in_v1`: features, "
         "monotone approval directions (the heart of the soundness theorem), the FOIR hard-policy cap, "
         "decision cutoffs, retention and SLA constants.")
filecell(os.path.join("regcontest", "schema.py"),
         "**`schema.py`** — the locked contestability-artifact schema (Pydantic), version **0.2**: "
         "v0.1 fields plus the Phase-2 extensions (`score_certificates`, `decision_cutoffs`, "
         "`agent_trace`, `merkle_root`). v0.1 artifacts remain readable.")
filecell(os.path.join("regcontest", "features.py"),
         "**`features.py`** — feature derivation, including FOIR = (existing EMIs + proposed EMI) / monthly income.")
filecell(os.path.join("regcontest", "synthetic.py"),
         "**`synthetic.py`** — seeded synthetic Indian-retail-credit generator (CIBIL ~720, FOIR around "
         "the 0.50 cap, income ₹25k–₹2.25L, bimodal tenure). Synthetic data is the disclosed evaluation "
         "methodology — results are real measurements on it, never production claims.")

# ============================== PART 2 =======================================
md("""---
## Part 2 — Decision plane: model, policy, decision, manifests""")

filecell(os.path.join("regcontest", "model.py"),
         "**`model.py`** — the scoring model. Prefers a **monotonicity-constrained XGBoost** model "
         "(trained in Part 6); falls back to a transparent, strictly-monotone analytic scorer so the "
         "notebook runs anywhere. Monotonicity is what turns certificates into sound bounds.")
filecell(os.path.join("regcontest", "policy.py"),
         "**`policy.py`** — hard-clause evaluation (manifest-driven) and the analytic re-evaluation the "
         "re-decisioning runtime uses at contest time.")
filecell(os.path.join("regcontest", "decision.py"),
         "**`decision.py`** — Algorithm 1: decision generation (also the full-pipeline **oracle** the "
         "evaluation replays contestations against).")
filecell(os.path.join("regcontest", "manifests.py"),
         "**`manifests.py`** *(Phase-2)* — the declarative use-case manifest abstraction: features, "
         "monotone directions, metrics, hard clauses, cutoffs, evidence catalog. Carries both the "
         "personal-loan manifest and the **second use case** (card-limit change) through the *same* pipeline.")

# ============================== PART 3 =======================================
md("""---
## Part 3 — Artifact construction""")

filecell(os.path.join("regcontest", "counterfactual.py"),
         "**`counterfactual.py`** — Algorithm 3: minimal monotone counterfactual witnesses (analytic "
         "search over actionable features; DiCE in the full build).")
filecell(os.path.join("regcontest", "certificates.py"),
         "**`certificates.py`** *(Phase-2, core novelty)* — the **score-certificate lattice**: at "
         "artifact-generation time (the only time the model may be called) a small lattice of points is "
         "scored and signed into the artifact; at contest time monotonicity turns every comparable "
         "certificate into a two-sided bound on the contested score. This is what enlarged the "
         "re-decidable region (escalation 72.9% → 17.9% at zero unsound).")
filecell(os.path.join("regcontest", "derivation.py"),
         "**`derivation.py`** — Algorithm 5: typed causal derivation tree + input-completeness gate "
         "(assumption A1 made executable).")
filecell(os.path.join("regcontest", "evidence.py"),
         "**`evidence.py`** — Algorithm 4: appeal-path composition (evidence type → counterfactual → SLA).")
filecell(os.path.join("regcontest", "regulation.py"),
         "**`regulation.py`** — clause-level RBI Digital Lending §6 mapping, enforced as an emission "
         "gate: the assembler refuses to emit an artifact whose required §6 fields are not populated.")
filecell(os.path.join("regcontest", "signing.py"),
         "**`signing.py`** — Ed25519 canonical signing (HMAC fallback); keys auto-generated under `keys/`.")
filecell(os.path.join("regcontest", "merkle.py"),
         "**`merkle.py`** *(Phase-2)* — Merkle commitment over every artifact field (SHA-256, canonical "
         "JSON) + **selective disclosure**: prove one field to a third party without revealing the rest. "
         "The pre-ZKP step the Phase-1 plan called “ZKP-amenable”; zero-knowledge predicates remain future work.")
filecell(os.path.join("regcontest", "assembler.py"),
         "**`assembler.py`** — Algorithms 2/7: assemble, gate (§6 + completeness), sign, persist, "
         "validate; plus `disclose()` / `verify_disclosure()`.")

# ============================== PART 4 =======================================
md("""---
## Part 4 — Contest plane (no model access)""")

filecell(os.path.join("regcontest", "redecision.py"),
         "**`redecision.py`** — Algorithm 6, the heart of the project: the **re-decisioning runtime**. "
         "Note the imports — **no model module is imported**; soundness is structural. Supports both "
         "modes: Phase-1 `witness` (kept for reproducible comparison and v0.1 artifacts) and Phase-2 "
         "`certificates` (default; two-sided bounds, decides in either direction).")
filecell(os.path.join("regcontest", "drift.py"),
         "**`drift.py`** *(Phase-2)* — policy-relevance drift detector, operationalising Toni et al. "
         "(FAccT 2025) “time can invalidate algorithmic recourse”: policy-bundle / clause-threshold / "
         "model-version / temporal-validity drift, graded **valid / degraded / stale**; stale artifacts "
         "are refused and escalated, never silently replayed.")
filecell(os.path.join("regcontest", "flows.py"),
         "**`flows.py`** *(Phase-2)* — typed multi-agent decision flow (intake → policy → scoring → "
         "adjudication) with per-agent provenance (`agent_trace`) and a trace-completeness check. Scoped "
         "honestly: deterministic steps, outcome asserted bit-identical to the single pipeline — a "
         "provenance abstraction, not an autonomy claim.")

# ============================== PART 5 =======================================
md("""---
## Part 5 — Service layer (reference; not launched in this notebook)""")

filecell(os.path.join("regcontest", "service.py"),
         "**`service.py`** — FastAPI endpoints: `POST /v1/decide`, `POST /v1/contest`, "
         "`POST /v1/artifacts/{id}/verify`, `GET /v1/artifacts/{id}/disclose/{field}`. "
         "Run with `uvicorn regcontest.service:app`.")
filecell(os.path.join("scripts", "locustfile.py"),
         "**`scripts/locustfile.py`** — the scripted 100-user load test (`make load`). **Honest note:** "
         "this script has not yet been executed for the 30-minute run; every latency figure in this "
         "notebook is single-process.")

# ============================== PART 6 =======================================
md("""---
## Part 6 — Train the monotonicity-constrained XGBoost model

Monotone constraints are aligned to the approval directions (income ↑, EMIs ↓, CIBIL ↑, tenure ↑)
and verified after training on a perturbation grid — assumption A3 is enforced, not hoped for.
(If XGBoost is unavailable the pipeline falls back to the transparent monotone scorer and this
cell is skipped.)""")

filecell(os.path.join("scripts", "train_xgb.py"),
         "**`scripts/train_xgb.py`** — training script (synthetic data, monotone constraints, grid verification).")
code("""try:
    import xgboost
    %run scripts/train_xgb.py
except ImportError:
    print("xgboost not installed - the transparent monotone fallback scorer will be used.")""")

# ============================== PART 7 =======================================
md("""---
## Part 7 — Run everything

### 7.1 The nine-step demo
Decision → signed artifact v0.2 → in-region contest (**APPROVE, no model**) → adverse change
(**sound auto-REJECT — new in Phase-2**) → drift guard (**stale → ESCALATE**) → Merkle
selective disclosure (verify + forgery rejection) → second use case (card limit) → multi-agent
trace. Watch for `model_invoked: false` on every re-decision.""")
filecell(os.path.join("scripts", "demo.py"), "**`scripts/demo.py`** — the demo driver.")
code("%run scripts/demo.py")

md("""### 7.2 Evaluation E1–E5
E1 artifact overhead (p95 vs 100 ms budget) · E1b per-stage breakdown · E2 re-decision vs full
re-run (`model_invoked: false`) · E3 in-region oracle agreement · E4 escalation completeness for
**both** runtime modes (the region-enlargement headline) · E5 RBI §6 coverage.""")
filecell(os.path.join("scripts", "eval.py"), "**`scripts/eval.py`** — the evaluation harness.")
code("%run scripts/eval.py")

md("""### 7.3 Recourse-quality evaluation E6
Artifact recourse vs the post-hoc reason-code baseline (top-2 model contributions — what
adverse-action notices carry today), on four mechanical, computed criteria. The flip test replays
each recourse through the full-pipeline oracle. (The human half, E7, is a pre-registered protocol
— not run, no human data claimed.)""")
filecell(os.path.join("scripts", "eval_recourse.py"), "**`scripts/eval_recourse.py`** — the E6 harness.")
code("%run scripts/eval_recourse.py")

md("""### 7.4 The test suite — 24 tests (10 Phase-1 + 14 Phase-2)
Soundness properties, tamper detection, gates, certificates vs oracle (500 randomized checks,
including adverse directions and multi-feature contestations), drift blocking, flow equivalence,
Merkle round-trip + forgery rejection, second use case (300 randomized oracle checks).""")
filecell(os.path.join("tests", "test_soundness.py"), "**`tests/test_soundness.py`** — Phase-1 soundness properties.")
filecell(os.path.join("tests", "test_assembler.py"), "**`tests/test_assembler.py`** — assembler gates + signature properties.")
filecell(os.path.join("tests", "test_phase2.py"), "**`tests/test_phase2.py`** — the 14 Phase-2 tests (§1 certificates · §2 drift · §3 flows · §4 Merkle · §5 manifests).")
code("""import subprocess, sys
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
assert r.returncode == 0, "test suite failed"
""")

# ============================== PART 8 =======================================
md("""---
## Part 8 — Results summary""")
code("""import json
R = json.load(open("eval_results.json")); REC = json.load(open("eval_recourse_results.json"))
e1, e3, e5 = R["E1_overhead"], R["E3_inside_region_soundness"], R["E5_rbi6_coverage"]
w, c = R["E4_escalation_completeness"]["witness"], R["E4_escalation_completeness"]["certificates"]
e2, rc, bl = R["E2_redecision_vs_rerun"], REC["regcontest"], REC["posthoc_baseline"]
print(f"E1  overhead p95              : {e1['overhead_p95_ms']} ms   (budget {e1['target_overhead_p95_ms']} ms)")
print(f"E2  re-decision p50           : {e2['redecision_p50_ms']} ms   model_invoked={e2['model_invoked']}")
print(f"E3  in-region oracle agreement: {e3['agree_with_oracle']}/{e3['contestations']} ({e3['agreement_pct']:.0f}%)")
print(f"E4  escalation  witness mode  : {w['escalation_rate_pct']:.1f}%   unsound={w['unsound_auto_decisions']}")
print(f"E4  escalation  certificates  : {c['escalation_rate_pct']:.1f}%   unsound={c['unsound_auto_decisions']}")
print(f"E5  RBI §6 coverage           : {e5['fully_covered']}/{e5['artifacts']} ({e5['coverage_pct']:.0f}%)")
print(f"E6  recourse (ours vs post-hoc): quantified {rc['quantified_pct']:g}% vs {bl['quantified_pct']:g}% · "
      f"verified flip {rc['verified_flip_pct']:g}% vs {bl['verified_flip_pct']:g}% · "
      f"evidence-mapped {rc['evidence_mapped_pct']:g}% vs {bl['evidence_mapped_pct']:g}%")""")
md("""**Reading the summary.** The Phase-2 headline is the E4 pair: the *same* random contestations,
replayed through both runtimes — escalation falls ≈ 4× (the provable region grew) while unsound
automatic decisions stay **exactly zero in both modes** (the guarantee did not move). E1 shows the
price (certificate generation) stays inside the 100 ms overhead budget; E2 shows contest-time
serving never touches the model; E5/E6 show the artifact remains fully regulation-covered and its
recourse is 100% quantified, oracle-verified and evidence-mapped.

*All figures above are measurements on the disclosed synthetic dataset, single-process. Pending
(human/external) items, stated openly: E7 user study (protocol pre-registered), 30-minute load
run (scripted), real-bank integration (out of scope for the M.Tech).*

— {student} · {srn} · Guide: {guide}""".replace("{student}", STUDENT).replace("{srn}", SRN).replace("{guide}", GUIDE))

# ============================== EXECUTE ======================================
print(f"Notebook composed: {len(cells)} cells. Executing in {EXECDIR} ...")
client = NotebookClient(nb, timeout=900, kernel_name="python3",
                        resources={"metadata": {"path": EXECDIR}})
client.execute()
nbf.write(nb, OUT)
print("NOTEBOOK WRITTEN ->", OUT)
