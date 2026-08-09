# Builds and EXECUTES the Phase-1 ESA Jupyter notebook: the complete RegContest
# implementation embedded as %%writefile cells, then a Phase-1 walkthrough
# (decision -> signed artifact -> tamper check -> witness-mode re-decision ->
# escalations), the evaluation harness, and the Phase-1 test files.
#
# Run with the slice venv python:
#   regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_phase1_notebook.py

import os
import shutil
import nbformat as nbf
from nbclient import NotebookClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLICE = os.path.join(ROOT, "regcontest-vertical-slice")
OUTDIR = os.path.join(ROOT, "RegContest-Phase1", "phase1-notebook")
EXECDIR = os.path.join(OUTDIR, "notebook_run")
OUT = os.path.join(OUTDIR, "PES2PGE24DS217_RegContest_Phase1_Implementation.ipynb")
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


md(f"""# RegContest — Complete Code Implementation (Project Phase-1)

**{STUDENT}** · SRN **{SRN}** · M.Tech (Data Science), PES University + Great Learning
**Guide:** {GUIDE} · **Phase-1 End-Semester Assessment**

**Project:** *Contestability-by-Construction for Regulated Banking AI.* Every banking decision
co-emits a signed **contestability artifact** (minimal counterfactual flip-conditions,
RBI-§6-bound policy clauses, a pre-computed appeal path with SLAs, a typed causal derivation
tree); a separate **re-decisioning runtime** answers customer contestations **from the artifact
alone — without calling the model** — inside a formally characterised re-decidable region
$R(A)$, and escalates everything else (Theorems 1 and 2).

This notebook contains the complete implementation, embedded file-by-file as `%%writefile`
cells, followed by an executed Phase-1 demonstration:

| Part | Contents |
|---|---|
| 1 | Core: configuration, artifact schema, features, synthetic data |
| 2 | Decision plane: monotone model, policy engine, decision generation |
| 3 | Artifact construction: counterfactuals, derivation tree, evidence, RBI §6 gate, signing, assembler |
| 4 | Contest plane: the **model-free re-decisioning runtime** (Algorithm 6) |
| 5 | Service layer + remaining package files (reference) |
| 6 | Train the monotonicity-constrained XGBoost model |
| 7 | **Run:** Phase-1 walkthrough · evaluation harness (E1, E3, E4, E5) · Phase-1 test suite |
| 8 | Results summary |

> **Integrity note.** All numbers below are real measurements on a **disclosed synthetic
> dataset** (seeded generator) — never production claims. The re-decisioning module imports no
> model; verify by reading its imports in Part 4.
>
> **Codebase note.** This is the project's reference implementation. A few files marked
> *(Phase-2)* implement the follow-on scope (score certificates, drift detection, Merkle
> disclosure, multi-agent flows, second-use-case manifests); they are embedded so the package is
> complete and importable, and the Phase-1 mechanism demonstrated here — witness-based
> re-decision, `mode="witness"` — does not depend on them.

**To run elsewhere:** Python 3.10+, `pip install pydantic cryptography numpy pytest` (plus
`xgboost scikit-learn` for the real model — otherwise a transparent, strictly-monotone scorer
is used). Run all cells top-to-bottom in an empty folder.""")

code("""# Workspace setup
import os, sys
for d in ("regcontest", "scripts", "tests", "keys", "models"):
    os.makedirs(d, exist_ok=True)
print(sys.version)""")

md("### Dependencies (reference)")
code("%%writefile requirements.txt\n" + src("requirements.txt"))

md("""---
## Part 1 — Core: configuration, schema, features, synthetic data""")
filecell(os.path.join("regcontest", "__init__.py"), "**`regcontest/__init__.py`** — package exports.")
filecell(os.path.join("regcontest", "config.py"),
         "**`config.py`** — the use-case constants: features, **monotone approval directions** (the heart "
         "of the soundness theorem), the FOIR hard-policy cap (RBI norm), decision cutoffs, retention and SLA.")
filecell(os.path.join("regcontest", "schema.py"),
         "**`schema.py`** — the locked contestability-artifact schema (Pydantic). Phase-1 fields: inputs, "
         "decision, bound policy clauses, minimal counterfactuals, appeal path, causal derivation tree, "
         "signature. (Optional v0.2 fields belong to Phase-2 scope.)")
filecell(os.path.join("regcontest", "features.py"),
         "**`features.py`** — feature derivation, including FOIR = (existing EMIs + proposed EMI) / monthly income.")
filecell(os.path.join("regcontest", "synthetic.py"),
         "**`synthetic.py`** — seeded synthetic Indian-retail-credit generator (CIBIL ~720, FOIR around the "
         "0.50 cap, income ₹25k–₹2.25L, bimodal tenure). The disclosed evaluation methodology.")

md("""---
## Part 2 — Decision plane""")
filecell(os.path.join("regcontest", "model.py"),
         "**`model.py`** — the scoring model: monotonicity-constrained XGBoost when trained (Part 6), else a "
         "transparent, strictly-monotone analytic scorer. Assumption A3 is enforced, not hoped for.")
filecell(os.path.join("regcontest", "policy.py"),
         "**`policy.py`** — hard-clause evaluation and the analytic re-evaluation used at contest time.")
filecell(os.path.join("regcontest", "decision.py"),
         "**`decision.py`** — Algorithm 1: decision generation (also the full-pipeline **oracle** used by the evaluation).")
filecell(os.path.join("regcontest", "manifests.py"),
         "**`manifests.py`** *(Phase-2)* — declarative use-case manifests; included for package completeness. "
         "Phase-1 behaviour is the personal-loan manifest.")

md("""---
## Part 3 — Artifact construction""")
filecell(os.path.join("regcontest", "counterfactual.py"),
         "**`counterfactual.py`** — Algorithm 3: minimal monotone counterfactual witnesses over actionable features.")
filecell(os.path.join("regcontest", "derivation.py"),
         "**`derivation.py`** — Algorithm 5: typed causal derivation tree + input-completeness gate (assumption A1, executable).")
filecell(os.path.join("regcontest", "evidence.py"),
         "**`evidence.py`** — Algorithm 4: appeal-path composition (evidence type → counterfactual → SLA).")
filecell(os.path.join("regcontest", "regulation.py"),
         "**`regulation.py`** — clause-level RBI §6 mapping enforced as an emission gate: artifacts that fail "
         "coverage are refused, not emitted.")
filecell(os.path.join("regcontest", "signing.py"),
         "**`signing.py`** — Ed25519 canonical signing and verification (HMAC fallback); keys auto-generated.")
filecell(os.path.join("regcontest", "certificates.py"),
         "**`certificates.py`** *(Phase-2)* — score-certificate lattice; included for completeness, unused by "
         "the witness-mode runtime demonstrated below.")
filecell(os.path.join("regcontest", "merkle.py"),
         "**`merkle.py`** *(Phase-2)* — Merkle selective disclosure; included for completeness.")
filecell(os.path.join("regcontest", "assembler.py"),
         "**`assembler.py`** — Algorithms 2/7: assemble, gate (§6 + completeness), sign, persist, validate.")

md("""---
## Part 4 — Contest plane (no model access)""")
filecell(os.path.join("regcontest", "redecision.py"),
         "**`redecision.py`** — Algorithm 6, the heart of Phase-1: the **re-decisioning runtime**. Note the "
         "imports — **no model module is imported**; soundness is structural. The Phase-1 mechanism is "
         "`mode=\"witness\"`: region test → analytic hard-clause re-check → witness domination → "
         "APPROVE / REJECT / ESCALATE.")
filecell(os.path.join("regcontest", "drift.py"),
         "**`drift.py`** *(Phase-2)* — drift detector; included for completeness.")
filecell(os.path.join("regcontest", "flows.py"),
         "**`flows.py`** *(Phase-2)* — multi-agent flow trace; included for completeness.")

md("""---
## Part 5 — Service layer (reference; not launched here)""")
filecell(os.path.join("regcontest", "service.py"),
         "**`service.py`** — FastAPI endpoints: `POST /v1/decide`, `POST /v1/contest`, `POST /v1/artifacts/{id}/verify`.")

md("""---
## Part 6 — Train the monotonicity-constrained XGBoost model
Monotone constraints aligned to the approval directions (income ↑, EMIs ↓, CIBIL ↑, tenure ↑),
verified after training on a perturbation grid.""")
filecell(os.path.join("scripts", "train_xgb.py"), "**`scripts/train_xgb.py`** — training script.")
code("""try:
    import xgboost
    %run scripts/train_xgb.py
except ImportError:
    print("xgboost not installed - the transparent monotone fallback scorer will be used.")""")

md("""---
## Part 7 — Run everything

### 7.1 Phase-1 walkthrough
The Phase-1 ESA story: a FOIR-breach rejection co-emits a signed artifact; the artifact verifies
(and tampering is detected); an in-region contestation is re-decided **without the model**; an
adverse-direction change and an out-of-region change both **escalate** (Theorem 2 in action).""")
code("""from regcontest import assembler, decision as decision_mod
from regcontest.model import load_model
from regcontest.redecision import redecide
import json

model = load_model()
print(f"Model in use: {getattr(model, 'kind', 'unknown')}")

app = {"monthly_income": 45000.0, "existing_emi_monthly": 18500.0, "requested_emi": 9000.0,
       "cibil_score": 720.0, "employment_tenure_months": 30.0, "subject_ref": "cust_demo_001"}

ctx = decision_mod.decide(app, model)
artifact = assembler.generate_artifact(ctx, model, subject_ref=app["subject_ref"])
a = artifact.model_dump()
print(f"\\nDecision: {a['decision'].upper()}   FOIR={ctx['x']['foir']}  (cap 0.50)")
print("\\nBound policy clause (traced to RBI DL §6):")
for c in a["bound_policy_clauses"]:
    print(f"  - {c['title']}: {c['predicate']} -> {c['outcome']} (actual {c['actual_value']})")
print("\\nMinimal counterfactual witnesses:")
for cf in a["minimal_counterfactuals"]:
    print(f"  - [{cf['cf_id']}] {cf['description']}")
print("\\nAppeal path (evidence -> counterfactual -> SLA):")
for o in (a["appeal_path"]["options"] if a["appeal_path"] else []):
    print(f"  - {o['evidence_type']}: satisfies {o['would_satisfy']}")
print(f"\\nSignature: {a['signature'][:48]}...")""")

md("**Artifact verification and tamper detection** — mutating one field must break the signature.")
code("""print("Original artifact validates as:")
print(json.dumps(assembler.validate(artifact), indent=2))
tampered = artifact.model_copy(update={"decision": "approved"})
print("\\nTampered artifact ('rejected' -> 'approved') validates as:")
print(json.dumps(assembler.validate(tampered), indent=2))""")

md("**In-region contestation** — the customer reduces their EMI below a verified witness. "
   "Phase-1 witness mode: expect **APPROVED**, `model_invoked: false`.")
code("""cf = a["minimal_counterfactuals"][0]
target = next((ch["to"] for ch in cf["changes"] if ch["feature"] == "existing_emi_monthly"), None)
inside = [{"feature": "existing_emi_monthly", "to": (target - 1000) if target else 8000.0}]
print(f"Proposed change: {inside}")
print(json.dumps(redecide(artifact, inside, mode="witness"), indent=2))""")

md("**Adverse-direction change** — EMI moved the *wrong* way. Phase-1's region covers only "
   "approval-direction moves, so the sound answer is to **escalate** (enlarging this region soundly "
   "is Phase-2 future work).")
code("""adverse = [{"feature": "existing_emi_monthly", "to": a["inputs"]["existing_emi_monthly"] + 5000}]
print(f"Proposed change: {adverse}")
print(json.dumps(redecide(artifact, adverse, mode="witness"), indent=2))""")

md("**Out-of-region change** — a feature with no monotone direction (`age`): **escalate**, never guess.")
code("""outside = [{"feature": "age", "to": 40}]
print(f"Proposed change: {outside}")
print(json.dumps(redecide(artifact, outside, mode="witness"), indent=2))""")

md("""### 7.2 Evaluation harness — E1, E3, E4, E5
E1 artifact overhead vs the 100 ms p95 budget · E3 in-region agreement with the full-pipeline
oracle · E4 escalation completeness over random contestations (target: **zero** unsound automatic
decisions) · E5 RBI §6 coverage. The **witness** rows are the Phase-1 mechanism measured here;
the harness also prints the Phase-2 certificate mode for comparison.""")
filecell(os.path.join("scripts", "eval.py"), "**`scripts/eval.py`** — the evaluation harness.")
code("%run scripts/eval.py")

md("""### 7.3 The Phase-1 test suite
Property-style tests covering the Chapter-3 test cases: FOIR-breach rejection, artifact emission
and schema validity, tamper detection, in-region re-decision with no model call, out-of-region and
adverse-direction escalation, completeness and §6 gates, overhead budget.""")
filecell(os.path.join("tests", "test_soundness.py"), "**`tests/test_soundness.py`** — soundness properties.")
filecell(os.path.join("tests", "test_assembler.py"), "**`tests/test_assembler.py`** — assembler gates + signature properties.")
code("""import subprocess, sys
r = subprocess.run([sys.executable, "-m", "pytest", "-q",
                    "tests/test_soundness.py", "tests/test_assembler.py"],
                   capture_output=True, text=True)
print(r.stdout)
print(r.stderr)
assert r.returncode == 0, "test suite failed"
""")

md("""---
## Part 8 — Results summary (Phase-1 mechanism, witness mode)""")
code("""import json
R = json.load(open("eval_results.json"))
e1, e3, e5 = R["E1_overhead"], R["E3_inside_region_soundness"], R["E5_rbi6_coverage"]
w = R["E4_escalation_completeness"]["witness"]
rl = R["redecision_latency"]
print(f"E1  overhead p95               : {e1['overhead_p95_ms']} ms   (budget {e1['target_overhead_p95_ms']} ms)")
print(f"E3  in-region oracle agreement : {e3['agree_with_oracle']}/{e3['contestations']} ({e3['agreement_pct']:.0f}%)")
print(f"E4  random contestations       : {w['random_contestations']}  (auto {w['auto_decided']} / escalated {w['escalated']})")
print(f"E4  unsound automatic decisions: {w['unsound_auto_decisions']}   (target 0)")
print(f"E5  RBI §6 coverage            : {e5['fully_covered']}/{e5['artifacts']} ({e5['coverage_pct']:.0f}%)")
print(f"Re-decision latency p95        : {rl['p95_ms']} ms   model_invoked={rl['model_invoked']}")""")
md("""**Reading the summary.** Inside the region the model-free re-decision agrees with the
full-pipeline oracle on every case; outside it the runtime escalates rather than guesses — the
count of unsound automatic decisions is **exactly zero**, which is the safety property the design
optimises for. Overhead stays inside the 100 ms p95 budget, and every emitted artifact is fully
RBI §6-covered. The majority of random contestations escalate — intended in Phase-1: the region
is a deliberately conservative subset, and enlarging it soundly is the first item of Phase-2.

*All figures are measurements on the disclosed synthetic dataset, single-process; no production
performance is claimed.*

— {student} · {srn} · Guide: {guide}""".replace("{student}", STUDENT).replace("{srn}", SRN).replace("{guide}", GUIDE))

print(f"Notebook composed: {len(cells)} cells. Executing in {EXECDIR} ...")
client = NotebookClient(nb, timeout=900, kernel_name="python3",
                        resources={"metadata": {"path": EXECDIR}})
client.execute()
nbf.write(nb, OUT)
print("NOTEBOOK WRITTEN ->", OUT)
