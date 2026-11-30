#!/usr/bin/env python3
"""snapshot_numbers.py -- every figure the final-review deck shows, with provenance.

Reads the COMMITTED result files of the repository and writes ``numbers.json``
next to this script. The deck builder (``build_final_review_deck.js``) loads
that file and refuses to print a figure that is not in it, so no number on a
slide or in the speaker notes is typed by hand.

Two evidence bases are kept apart (the deck labels which one a number is from):

* ``vertical_slice``        regcontest-vertical-slice/ and data/  (M.Tech reference
                            implementation; synthetic applicants; single process).
* ``four_dataset_battery``  ieee/experiments/*.json  (German / HELOC / Taiwan +
                            a synthetic condition; 10 seeds). These values are
                            COPIED here with their source path. This script is
                            the only file in RegContest-Final-Review that reads
                            ``ieee/``, and it only reads. The timing, load-test
                            and card-limit figures of this base were measured on
                            SYNTHETIC applications in the same Phase-2 code base,
                            not on the three public datasets; those entries carry
                            ``"population": "synthetic applications"``.
* ``repo_fact``             things that are true of the repository itself
                            (test counts, a file that exists, a bibliography size).

Usage (from anywhere; paths are resolved from this file's location):

    python snapshot_numbers.py                 # refresh from the result files
    python snapshot_numbers.py --count-tests   # also re-count the tests (pytest --collect-only)
    python snapshot_numbers.py --run-tests     # also RUN the slice test-suite (slow) and record passes
    python snapshot_numbers.py --check         # read everything, write nothing, exit non-zero on a problem

Without ``--count-tests`` / ``--run-tests`` the last recorded test values are kept.
If ``ieee/`` is absent (an M.Tech-only checkout) the four-dataset entries of the
existing ``numbers.json`` are kept unchanged, and the script says so.

The script fails loudly (exit code 2, message on stderr) when a file or a key is
missing. Standard library only; Python 3.10+.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT_DEFAULT = HERE / "numbers.json"

SLICE = "regcontest-vertical-slice"
VS = "vertical_slice"
FD = "four_dataset_battery"
RF = "repo_fact"

# Scope notes reused by many entries (one line each, shown in the provenance table).
N_SLICE = "synthetic applicants, single process, committed run of scripts/eval.py"
N_E6 = "E6 mechanical rubric; baseline = top-contribution adverse-action reason codes"
N_KAGGLE = ("public Kaggle loan-approval set mapped to the slice's five features; existing EMI and tenure "
            "are synthesised, requested EMI derived at an assumed 12% rate")
N_REAL = N_KAGGLE + "; 75/25 split"
N_SYNTH = "disclosed synthetic generator, same five features, 75/25 split"
N_BATT = "mean over 10 seeds; monotone-constrained XGBoost; simulated contestations"
N_MIX = N_BATT + "; MIXED-feature battery (not the random battery)"
SYNTH_APPS = "synthetic applications"
N_HARNESS = ("four-dataset harness (the Phase-2 code base), measured on synthetic applications, "
             "not on German / HELOC / Taiwan")
N_LOAD = ("single host, uvicorn, thread-pool clients, 70/30 decide/contest mix; not a sustained run; "
          + N_HARNESS)
N_MULTI = "portfolio-scale SIMULATION of a second product, not a deployment; " + N_HARNESS
N_RANDOM = N_BATT + "; RANDOM battery (the easiest case)"
N_SELFINT = N_BATT + "; SELF-INTERESTED battery (the report calls it the realistic case)"
N_EXTRACT = ("agreement of a surrogate model with the scorer; NOT an escalation rate; " + N_BATT)
N_COVER = ("counted over EMITTED artifacts only, so 100% holds by construction; the five obligations are the "
           "project's own reading and labels (the code and the report call the mapping 'RBI section 6')")
N_ZK = "measured on the slice and recorded in the Phase-2 v2 record; varies by machine"


class SnapshotError(Exception):
    """Raised for anything that must stop the snapshot (missing file, missing key)."""


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def say(text: str = "") -> None:
    """Print without ever crashing on a console that cannot encode a character."""
    enc = getattr(sys.stdout, "encoding", None) or "utf-8"
    sys.stdout.write(text.encode(enc, "replace").decode(enc, "replace") + "\n")


def read_text(rel: str) -> str:
    path = REPO / rel
    if not path.is_file():
        raise SnapshotError("missing file: %s" % rel)
    return path.read_text(encoding="utf-8")


_JSON_CACHE: Dict[str, Any] = {}


def read_json(rel: str) -> Any:
    if rel not in _JSON_CACHE:
        try:
            _JSON_CACHE[rel] = json.loads(read_text(rel))
        except json.JSONDecodeError as exc:
            raise SnapshotError("not valid JSON: %s (%s)" % (rel, exc))
    return _JSON_CACHE[rel]


_TOKEN = re.compile(r"([^.\[\]]+)|\[(\d+)\]")


def dig(obj: Any, key_path: str, rel: str) -> Any:
    """Follow ``a.b[2].c`` through nested dicts and lists; fail loudly if a step is missing."""
    cur = obj
    walked = ""
    for name, index in _TOKEN.findall(key_path):
        if name:
            if not isinstance(cur, dict) or name not in cur:
                raise SnapshotError("missing key '%s' in %s (looked for '%s' after '%s')"
                                    % (key_path, rel, name, walked or "<root>"))
            cur = cur[name]
            walked += ("." if walked else "") + name
        else:
            i = int(index)
            if not isinstance(cur, list) or i >= len(cur):
                raise SnapshotError("missing index [%d] in %s (path '%s', after '%s')"
                                    % (i, rel, key_path, walked or "<root>"))
            cur = cur[i]
            walked += "[%d]" % i
    return cur


def sha256_of(rel: str) -> Dict[str, Any]:
    data = (REPO / rel).read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def git(*args: str) -> Optional[str]:
    try:
        out = subprocess.run(["git"] + list(args), cwd=str(REPO), capture_output=True,
                             text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip()


# --------------------------------------------------------------------------
# The figures
# --------------------------------------------------------------------------

Entry = Dict[str, Any]
ENTRIES: List[Entry] = []


def J(fid: str, base: str, rel: str, key_path: str, unit: str, note: str,
      population: Optional[str] = None) -> None:
    """A value read straight from a JSON result file.

    ``population`` is set for the entries of the four-dataset base that were measured on synthetic
    applications (timing, load test, card limit); it is copied into the snapshot entry.
    """
    ENTRIES.append({"id": fid, "kind": "json", "base": base, "file": rel, "path": key_path,
                    "unit": unit, "note": note, "population": population})


def D(fid: str, base: str, rel: str, how: str, unit: str, note: str,
      fn: Callable[[Callable[[str], Any]], Any]) -> None:
    """A value DERIVED by this script from other entries (the rule is recorded in json_path)."""
    ENTRIES.append({"id": fid, "kind": "derived", "base": base, "file": rel,
                    "path": "derived: " + how, "unit": unit, "note": note, "fn": fn})


def C(fid: str, base: str, rel: str, how: str, unit: str, note: str,
      fn: Callable[[Any], Any]) -> None:
    """A value COMPUTED by this script from the whole JSON file (the rule is recorded in json_path)."""
    ENTRIES.append({"id": fid, "kind": "computed", "base": base, "file": rel,
                    "path": "derived: " + how, "unit": unit, "note": note, "fn": fn})


def T(fid: str, base: str, rel: str, pattern: str, where: str, unit: str, note: str,
      conv: Callable[[Tuple[str, ...]], Any]) -> None:
    """A value read from a committed text file (markdown table row, LaTeX source) by a regex."""
    ENTRIES.append({"id": fid, "kind": "text", "base": base, "file": rel, "path": where,
                    "unit": unit, "note": note, "pattern": pattern, "conv": conv})


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def _int(groups: Tuple[str, ...]) -> int:
    return int(groups[0].replace(",", ""))


# ---- vertical slice: regcontest-vertical-slice/eval_results.json ----------
EV = SLICE + "/eval_results.json"
J("slice.model", VS, EV, "model", "", "scorer used by the committed evaluation run")
J("slice.decisions.approved", VS, EV, "decision_distribution.approved", "applications", N_SLICE)
J("slice.decisions.rejected", VS, EV, "decision_distribution.rejected", "applications", N_SLICE)
J("slice.decisions.manual_review", VS, EV, "decision_distribution.manual_review", "applications", N_SLICE)
J("slice.decisions.refused", VS, EV, "decision_distribution.refused", "applications",
  N_SLICE + "; refused = the model's outcome was a rejection but no counterfactual was found, "
  "so the emission gate declined to issue an artifact")
D("slice.decisions.applications", VS, EV,
  "decision_distribution: approved + rejected + manual_review + refused", "applications",
  "applications drawn by the slice evaluation (scripts/eval.py, seed 11); " + N_SLICE,
  lambda v: sum(v("slice.decisions.%s" % k) for k in ("approved", "rejected", "manual_review", "refused")))
D("slice.decisions.refused_share_of_rejections_pct", VS, EV,
  "refused / (rejected + refused) x 100, rounded to 1 decimal", "%",
  "share of would-be rejections for which no artifact could be issued; " + N_SLICE,
  lambda v: round(100.0 * v("slice.decisions.refused")
                  / (v("slice.decisions.rejected") + v("slice.decisions.refused")), 1))
J("slice.e1.n", VS, EV, "E1_overhead.n", "decisions", N_SLICE)
J("slice.e1.overhead_p95_ms", VS, EV, "E1_overhead.overhead_p95_ms", "ms",
  "decision-time artifact overhead over model inference, p95; " + N_SLICE)
J("slice.e1.overhead_p50_ms", VS, EV, "E1_overhead.overhead_p50_ms", "ms",
  "decision-time artifact overhead, median; " + N_SLICE)
J("slice.e1.full_p95_ms", VS, EV, "E1_overhead.full_p95_ms", "ms",
  "decision + artifact, p95; " + N_SLICE)
J("slice.e1.model_only_p95_ms", VS, EV, "E1_overhead.model_only_p95_ms", "ms",
  "model inference alone, p95; " + N_SLICE)
J("slice.e1.target_p95_ms", VS, EV, "E1_overhead.target_overhead_p95_ms", "ms",
  "the pre-declared TARGET, not a measurement")
for _stage in ("counterfactuals", "certificates", "model_score", "sign",
               "derivation_tree", "policy", "derive_features", "evidence+regulation"):
    J("slice.e1b.%s_p50_ms" % _stage.replace("+", "_"), VS, EV,
      "E1b_per_stage_ms.%s.p50" % _stage, "ms", "per-stage median; " + N_SLICE)
J("slice.e2.n", VS, EV, "E2_redecision_vs_rerun.n", "contestations", N_SLICE)
J("slice.e2.redecision_p50_ms", VS, EV, "E2_redecision_vs_rerun.redecision_p50_ms", "ms",
  "re-decision from the artifact alone, median; " + N_SLICE)
J("slice.e2.redecision_p95_ms", VS, EV, "E2_redecision_vs_rerun.redecision_p95_ms", "ms",
  "re-decision from the artifact alone, p95; " + N_SLICE)
J("slice.e2.full_rerun_p50_ms", VS, EV, "E2_redecision_vs_rerun.full_rerun_p50_ms", "ms",
  "full pipeline re-run WITH the model, median; about the same as a re-decision, so speed is not "
  "the argument; " + N_SLICE)
J("slice.e2.model_invoked", VS, EV, "E2_redecision_vs_rerun.model_invoked", "",
  "whether the re-decision runtime called the model")
J("slice.e3.contestations", VS, EV, "E3_inside_region_soundness.contestations", "contestations",
  "contestations inside the re-decidable region; " + N_SLICE)
J("slice.e3.agree", VS, EV, "E3_inside_region_soundness.agree_with_oracle", "contestations",
  "runtime answer equals the full pipeline; " + N_SLICE)
J("slice.e4.n", VS, EV, "E4_escalation_completeness.certificates.random_contestations",
  "contestations", "random contestation battery replayed through both runtimes; " + N_SLICE)
J("slice.e4.witness.n", VS, EV, "E4_escalation_completeness.witness.random_contestations",
  "contestations", "Phase-1 witness mode, same battery; " + N_SLICE)
J("slice.e4.witness.auto", VS, EV, "E4_escalation_completeness.witness.auto_decided",
  "contestations", "Phase-1 witness mode; " + N_SLICE)
J("slice.e4.witness.escalated", VS, EV, "E4_escalation_completeness.witness.escalated",
  "contestations", "Phase-1 witness mode; " + N_SLICE)
J("slice.e4.witness.escalation_pct", VS, EV,
  "E4_escalation_completeness.witness.escalation_rate_pct", "%", "Phase-1 witness mode; " + N_SLICE)
J("slice.e4.witness.unsound", VS, EV,
  "E4_escalation_completeness.witness.unsound_auto_decisions", "decisions",
  "observed in the tested battery; " + N_SLICE)
J("slice.e4.cert.auto", VS, EV, "E4_escalation_completeness.certificates.auto_decided",
  "contestations", "Phase-2 score certificates; " + N_SLICE)
J("slice.e4.cert.escalated", VS, EV, "E4_escalation_completeness.certificates.escalated",
  "contestations", "Phase-2 score certificates; " + N_SLICE)
J("slice.e4.cert.escalation_pct", VS, EV,
  "E4_escalation_completeness.certificates.escalation_rate_pct", "%",
  "Phase-2 score certificates; " + N_SLICE)
J("slice.e4.cert.unsound", VS, EV,
  "E4_escalation_completeness.certificates.unsound_auto_decisions", "decisions",
  "observed in the tested battery; " + N_SLICE)
J("slice.e4.reduction_pts", VS, EV, "E4_region_enlargement.escalation_reduction_pts",
  "percentage points", "witness mode minus certificates; " + N_SLICE)
J("slice.e5.artifacts", VS, EV, "E5_rbi6_coverage.artifacts", "artifacts",
  "artifacts EMITTED by the evaluation run (applications minus refused); " + N_SLICE)
J("slice.e5.fully_covered", VS, EV, "E5_rbi6_coverage.fully_covered", "artifacts",
  "emitted artifacts with all five grievance-redressal obligations mapped; " + N_COVER + "; " + N_SLICE)

# ---- vertical slice: recourse quality (E6) ---------------------------------
RC = SLICE + "/eval_recourse_results.json"
J("slice.e6.rejected_artifacts", VS, RC, "rejected_artifacts", "artifacts", N_E6)
J("slice.e6.artifact.items", VS, RC, "regcontest.recourse_items", "recourse items", N_E6)
J("slice.e6.baseline.items", VS, RC, "posthoc_baseline.recourse_items", "reason-code items", N_E6)
for _crit in ("quantified", "verified_flip", "actionable", "evidence_mapped"):
    J("slice.e6.artifact.%s_pct" % _crit, VS, RC, "regcontest.%s_pct" % _crit, "%", N_E6)
    J("slice.e6.baseline.%s_pct" % _crit, VS, RC, "posthoc_baseline.%s_pct" % _crit, "%", N_E6)

# ---- data and model (repo-root data/, M.Tech track) -------------------------
MR = "data/model_comparison_real.json"
MS = "data/model_comparison_synth.json"
J("data.real.n", VS, MR, "n", "rows", "rows used for fidelity and model comparison; " + N_KAGGLE)
J("data.real.n_test", VS, MR, "n_test", "rows", "held-out test rows; " + N_REAL)
J("model.real.lr.name", VS, MR, "models[0].model", "", N_REAL)
J("model.real.lr.auc", VS, MR, "models[0].auc", "AUC", N_REAL)
J("model.real.xgb_free.name", VS, MR, "models[1].model", "", N_REAL)
J("model.real.xgb_free.auc", VS, MR, "models[1].auc", "AUC", N_REAL)
J("model.real.xgb_mono.name", VS, MR, "models[2].model", "", N_REAL)
J("model.real.xgb_mono.auc", VS, MR, "models[2].auc", "AUC", N_REAL)
J("model.real.xgb_mono.ks", VS, MR, "models[2].ks", "KS", N_REAL)
D("model.real.auc_cost_points", VS, MR,
  "(models[1].auc - models[2].auc) x 100, rounded to 1 decimal", "AUC points",
  "cost of the monotone constraint: the GAP between models is the result, not the level; " + N_REAL,
  lambda v: round((v("model.real.xgb_free.auc") - v("model.real.xgb_mono.auc")) * 100.0, 1))
J("data.synth.n", VS, MS, "n", "rows",
  "rows of data/samples/applications_v2.csv used by the synthetic MODEL COMPARISON (the data/ generator); "
  "NOT the training draw of the shipped slice model (see slice.train.*)")
J("model.synth.lr.auc", VS, MS, "models[0].auc", "AUC", N_SYNTH)
J("model.synth.xgb_free.auc", VS, MS, "models[1].auc", "AUC", N_SYNTH)
J("model.synth.xgb_mono.auc", VS, MS, "models[2].auc", "AUC", N_SYNTH)
J("data.fidelity.real_n", VS, "data/fidelity_results.json", "real_n", "rows",
  "reference rows used by the fidelity battery; " + N_KAGGLE)

# ---- the shipped slice model: training draw (read from the training script itself) ----
TR = SLICE + "/scripts/train_xgb.py"
T("slice.train.n", VS, TR, r"^\s*apps = generate\(n=(\d+), seed=7\)", "line 'apps = generate(n=..., seed=7)'",
  "applications", "synthetic applications drawn to train and test the shipped slice model (seed 7); "
  "the label is a disclosed monotone rule (build_label)", _int)
T("slice.train.n_test", VS, TR, r"^\s*n_test = (\d+)\s*$", "line 'n_test = ...'",
  "applications", "held-out rows of the training draw (the last n_test rows)", _int)
D("slice.train.n_train", VS, TR, "slice.train.n - slice.train.n_test", "applications",
  "rows the shipped slice model was fitted on",
  lambda v: v("slice.train.n") - v("slice.train.n_test"))

# ---- zero-knowledge proof cost (committed Phase-2 v2 record) ----------------
ZK = "RegContest-Phase2/PHASE2_V2.md"
_ZK_WHERE = "table 'Measured cost -- reported, not hidden', row '%s'"
T("slice.zk.prove_s", VS, ZK, r"^\|\s*Prove\s*\|\s*\*\*~?([\d.]+)\s*[\u2013-]\s*([\d.]+)\s*s\*\*",
  _ZK_WHERE % "Prove", "s (low, high)", N_ZK, lambda g: [_num(g[0]), _num(g[1])])
T("slice.zk.verify_s", VS, ZK, r"^\|\s*Verify\s*\|\s*\*\*~?([\d.]+)\s*[\u2013-]\s*([\d.]+)\s*s\*\*",
  _ZK_WHERE % "Verify", "s (low, high)", N_ZK, lambda g: [_num(g[0]), _num(g[1])])
T("slice.zk.proof_kib", VS, ZK, r"^\|\s*Proof size\s*\|\s*\*\*~?([\d.,]+)\s*KiB\*\*",
  _ZK_WHERE % "Proof size", "KiB", N_ZK, lambda g: int(_num(g[0])))
T("slice.zk.range_bits", VS, ZK, r"^\|\s*Range bits[^|]*\|\s*\*\*(\d+)\*\*",
  _ZK_WHERE % "Range bits", "bits", "personal-loan manifest, five features", _int)

# ---- four-dataset battery: ieee/experiments (COPIED; read-only) -------------
RS = "ieee/experiments/results.json"
J("battery.seeds", FD, RS, "seeds", "seeds", "seeds per dataset")
J("battery.evaluations", FD, RS, "grand_totals.evaluations", "evaluations",
  "tested evaluations across datasets, batteries, runtimes and placements; ablation cells excluded")
J("battery.unsound", FD, RS, "grand_totals.unsound", "decisions",
  "OBSERVED in the tested evaluations; untested inputs rest on the theorem under its assumptions")
for _ds in ("german", "heloc", "taiwan", "synthetic"):
    _a = "datasets.%s.aggregate." % _ds
    J("battery.%s.auc" % _ds, FD, RS, _a + "auc.mean", "AUC", "test AUC, " + N_BATT)
    J("battery.%s.mixed.dominance_pct" % _ds, FD, RS, _a + "E4_mixed.escalation_pct.mean", "%",
      "escalation with dominance certificates only; " + N_MIX)
    J("battery.%s.mixed.bandbox_pct" % _ds, FD, RS, _a + "E4_band_artifact.mixed.escalation_pct.mean",
      "%", "escalation with the band + box artifact; " + N_MIX)
    J("battery.%s.mixed.n_total" % _ds, FD, RS, _a + "E4_band_artifact.mixed.n_total",
      "contestations", "mixed-feature contestations over all seeds")
    J("battery.%s.mixed.dominance_unsound" % _ds, FD, RS, _a + "E4_mixed.unsound_total", "decisions",
      "observed; " + N_MIX)
    J("battery.%s.mixed.bandbox_unsound" % _ds, FD, RS, _a + "E4_band_artifact.mixed.unsound_total",
      "decisions", "observed; " + N_MIX)
    J("battery.%s.non_mu_share_pct" % _ds, FD, RS, _a + "E4_mixed.non_mu_share_pct.mean", "%",
      "share of mixed contestations touching a non-monotone feature (NOT an escalation rate)"
      + ("; 56.25 in the file, and the Phase-2 report prints 56.2: quote 56.2" if _ds == "heloc" else ""))
    J("battery.%s.selfint.bandbox_pct" % _ds, FD, RS, _a + "E4_band_artifact.selfint.escalation_pct.mean",
      "%", "escalation with the band + box artifact; " + N_SELFINT)
    J("battery.%s.random.witness_pct" % _ds, FD, RS, _a + "E4_random.witness.escalation_pct.mean", "%",
      "escalation in Phase-1 witness mode; " + N_RANDOM)
    J("battery.%s.random.cert_pct" % _ds, FD, RS, _a + "E4_random.certificates.escalation_pct.mean", "%",
      "escalation with score (dominance) certificates; " + N_RANDOM)
    J("battery.%s.random.bandbox_pct" % _ds, FD, RS, _a + "E4_band_artifact.random.escalation_pct.mean",
      "%", "escalation with the band + box artifact; " + N_RANDOM)
    J("battery.%s.extraction.fidelity_raw_pct" % _ds, FD, RS, _a + "extraction.fidelity_raw_certs_pct.mean",
      "%", "surrogate fidelity from leaked RAW-score certificates; " + N_EXTRACT)
    J("battery.%s.extraction.fidelity_band_pct" % _ds, FD, RS, _a + "extraction.fidelity_band_certs_pct.mean",
      "%", "surrogate fidelity from leaked BAND certificates (not lower than raw on these numbers); " + N_EXTRACT)
    J("battery.%s.extraction.fidelity_oracle_pct" % _ds, FD, RS,
      _a + "extraction.fidelity_oracle_queries_pct.mean", "%",
      "surrogate fidelity from the same number of direct oracle queries; " + N_EXTRACT)
    J("battery.%s.drift.guard_escalation_pct" % _ds, FD, RS,
      _a + "ablation_drift.guard_escalation_pct.mean", "%",
      "stale artifacts escalated with the drift guard on; ablation cell, " + N_BATT)
    J("battery.%s.drift.noguard_unsound" % _ds, FD, RS,
      _a + "ablation_drift.noguard_unsound_replays_total", "replays",
      "unsound replays with the guard DISABLED on purpose (ablation; not part of the soundness total)")
    J("battery.%s.drift.noguard_auto" % _ds, FD, RS, _a + "ablation_drift.noguard_auto_total",
      "replays", "automatic answers with the guard disabled (ablation)")
    J("battery.%s.xgb_monotone_proven" % _ds, FD, RS, _a + "monotone_proven_all_seeds", "",
      "static monotonicity proof passed for every seed's XGBoost model")
    J("battery.%s.lgbm_monotone_proven" % _ds, FD, RS, _a + "lightgbm.monotone_proven_all_seeds", "",
      "static monotonicity proof passed for every seed's LightGBM model")
J("battery.unsound_wilson95_upper_pct", FD, RS,
  "datasets.german.aggregate.E4_random.certificates.unsound_wilson95_upper_pct", "%",
  "Wilson 95% upper bound on the unsound rate per battery of 1,800 (zero observed)")
_REAL = ("german", "heloc", "taiwan")
D("battery.real.mixed.dominance_min_pct", FD, RS,
  "min over german/heloc/taiwan of E4_mixed.escalation_pct.mean", "%", N_MIX,
  lambda v: min(v("battery.%s.mixed.dominance_pct" % d) for d in _REAL))
D("battery.real.mixed.dominance_max_pct", FD, RS,
  "max over german/heloc/taiwan of E4_mixed.escalation_pct.mean", "%", N_MIX,
  lambda v: max(v("battery.%s.mixed.dominance_pct" % d) for d in _REAL))
D("battery.real.mixed.bandbox_min_pct", FD, RS,
  "min over german/heloc/taiwan of E4_band_artifact.mixed.escalation_pct.mean", "%", N_MIX,
  lambda v: min(v("battery.%s.mixed.bandbox_pct" % d) for d in _REAL))
D("battery.real.mixed.bandbox_max_pct", FD, RS,
  "max over german/heloc/taiwan of E4_band_artifact.mixed.escalation_pct.mean", "%", N_MIX,
  lambda v: max(v("battery.%s.mixed.bandbox_pct" % d) for d in _REAL))
D("battery.real.selfint.bandbox_min_pct", FD, RS,
  "min over german/heloc/taiwan of E4_band_artifact.selfint.escalation_pct.mean", "%", N_SELFINT,
  lambda v: min(v("battery.%s.selfint.bandbox_pct" % d) for d in _REAL))
D("battery.real.selfint.bandbox_max_pct", FD, RS,
  "max over german/heloc/taiwan of E4_band_artifact.selfint.escalation_pct.mean", "%", N_SELFINT,
  lambda v: max(v("battery.%s.selfint.bandbox_pct" % d) for d in _REAL))
D("battery.real.random.bandbox_min_pct", FD, RS,
  "min over german/heloc/taiwan of E4_band_artifact.random.escalation_pct.mean", "%", N_RANDOM,
  lambda v: min(v("battery.%s.random.bandbox_pct" % d) for d in _REAL))
D("battery.real.random.bandbox_max_pct", FD, RS,
  "max over german/heloc/taiwan of E4_band_artifact.random.escalation_pct.mean", "%", N_RANDOM,
  lambda v: max(v("battery.%s.random.bandbox_pct" % d) for d in _REAL))
D("battery.real.auc_min", FD, RS, "min over german/heloc/taiwan of auc.mean", "AUC",
  "test AUC range on the three public datasets; " + N_BATT,
  lambda v: min(v("battery.%s.auc" % d) for d in _REAL))
D("battery.real.auc_max", FD, RS, "max over german/heloc/taiwan of auc.mean", "AUC",
  "test AUC range on the three public datasets; " + N_BATT,
  lambda v: max(v("battery.%s.auc" % d) for d in _REAL))
_ALL = _REAL + ("synthetic",)
D("battery.drift.noguard_unsound_total", FD, RS,
  "sum over the four datasets of ablation_drift.noguard_unsound_replays_total", "replays",
  "unsound replays with the drift guard DISABLED on purpose (ablation)",
  lambda v: sum(v("battery.%s.drift.noguard_unsound" % d) for d in _ALL))
D("battery.drift.noguard_auto_total", FD, RS,
  "sum over the four datasets of ablation_drift.noguard_auto_total", "replays",
  "automatic answers with the drift guard disabled (ablation)",
  lambda v: sum(v("battery.%s.drift.noguard_auto" % d) for d in _ALL))
D("battery.drift.guard_escalation_min_pct", FD, RS,
  "min over the four datasets of ablation_drift.guard_escalation_pct.mean", "%",
  "stale artifacts escalated with the guard on (worst dataset)",
  lambda v: min(v("battery.%s.drift.guard_escalation_pct" % d) for d in _ALL))



def _battery_cells(results: Any) -> List[Tuple[str, int, float]]:
    """Every counted cell of the soundness total: (kind, n, escalation %).

    Per dataset and seed (30 cells): E4_random and E4_selfint (witness, certificates),
    E4_mixed.certificates, E4_band_artifact (random, selfint, mixed), regimes (2 x witness,
    certificates), adversary, sensitivity (5 budgets x uniform / greedy / robust) and
    lightgbm.E4 (witness, certificates). Ablation cells are not part of the total.
    """
    cells: List[Tuple[str, int, float]] = []
    for name, ds in results["datasets"].items():
        for seed in ds["per_seed"]:
            def add(kind: str, cell: Dict[str, Any]) -> None:
                cells.append((kind, int(cell["n"]), float(cell["escalation_pct"])))
            for battery in ("E4_random", "E4_selfint"):
                for mode in ("witness", "certificates"):
                    add("main", seed[battery][mode])
            add("main", seed["E4_mixed"]["certificates"])
            for battery in ("random", "selfint", "mixed"):
                add("band_artifact", seed["E4_band_artifact"][battery])
            for regime in seed["regimes"].values():
                for mode in ("witness", "certificates"):
                    add("regimes", regime[mode])
            add("adversary", seed["adversary"])
            for budget in seed["sensitivity"].values():
                for arm in ("uniform", "greedy", "robust"):
                    cells.append(("sensitivity", int(budget["n"]), float(budget[arm + "_escalation_pct"])))
            for mode in ("witness", "certificates"):
                add("lightgbm", seed["lightgbm"]["E4"][mode])
    total = sum(n for _, n, _ in cells)
    want = results["grand_totals"]
    if total != want["evaluations"] or len(cells) != want["counted_cells"]:
        raise SnapshotError(
            "the per-seed cells of %s give %d evaluations in %d cells, but grand_totals says %s in %s: "
            "the cell list in _battery_cells() no longer matches the file"
            % (RS, total, len(cells), want["evaluations"], want["counted_cells"]))
    return cells


_CELLS_HOW = ("per-seed cells of every dataset (E4_random, E4_selfint, E4_mixed.certificates, E4_band_artifact, "
              "regimes, adversary, sensitivity x 3 arms, lightgbm.E4); their n sums to grand_totals.evaluations "
              "(checked by the script)")
J("battery.counted_cells", FD, RS, "grand_totals.counted_cells", "cells",
  "cells behind the tested evaluations: seed x dataset x battery x runtime mode x placement arm")
C("battery.sweep_evaluations", FD, RS,
  "sum of n over the sensitivity cells x 3 placement arms; " + _CELLS_HOW, "evaluations",
  "the certificate-budget sensitivity sweep: the same 360 contests per seed re-answered under three "
  "placement arms at five budgets; part of the tested evaluations",
  lambda r: sum(n for kind, n, _ in _battery_cells(r) if kind == "sensitivity"))
C("battery.automatic_answers", FD, RS,
  "sum over all counted cells of n x (1 - escalation_pct / 100), rounded; " + _CELLS_HOW, "evaluations",
  "tested evaluations answered AUTOMATICALLY; the rest were escalations, which cannot be unsound. "
  "Derived by this script; the figure is not printed in the Phase-2 report",
  lambda r: int(round(sum(n * (1.0 - esc / 100.0) for _, n, esc in _battery_cells(r)))))
D("battery.sweep_share_pct", FD, RS, "battery.sweep_evaluations / battery.evaluations x 100, 1 decimal", "%",
  "share of the tested evaluations that are the sensitivity sweep",
  lambda v: round(100.0 * v("battery.sweep_evaluations") / v("battery.evaluations"), 1))
D("battery.automatic_share_pct", FD, RS, "battery.automatic_answers / battery.evaluations x 100, 1 decimal", "%",
  "share of the tested evaluations that were automatic answers",
  lambda v: round(100.0 * v("battery.automatic_answers") / v("battery.evaluations"), 1))

TM = "ieee/experiments/timing.json"
J("battery.timing.runs", FD, TM, "runs", "runs",
  "timing runs of the four-dataset harness, on synthetic applications", SYNTH_APPS)
J("battery.timing.overhead_p95_ms", FD, TM, "overhead_p95_ms.median", "ms",
  "artifact-generation overhead p95, MEDIAN over the timing runs; four-dataset harness, a different code "
  "base from the slice; witness search batched and pre-screened against the hard clauses, still on the "
  "decision path; measured on synthetic applications", SYNTH_APPS)
J("battery.timing.cf_search_p50_ms", FD, TM, "cf_search_p50_ms.median", "ms",
  "counterfactual (witness) search, median, MEDIAN over the timing runs; batched and pre-screened, still on "
  "the decision path; four-dataset harness, measured on synthetic applications", SYNTH_APPS)

LT = "ieee/experiments/load_test.json"
J("load.setup", FD, LT, "setup", "", "how the load test was run; " + N_HARNESS, SYNTH_APPS)
for _i, _tag in ((0, "c25"), (1, "c500")):
    _p = "levels[%d]." % _i
    J("load.%s.concurrency" % _tag, FD, LT, _p + "concurrency", "clients", N_LOAD, SYNTH_APPS)
    J("load.%s.duration_s" % _tag, FD, LT, _p + "duration_s", "s", N_LOAD, SYNTH_APPS)
    J("load.%s.requests" % _tag, FD, LT, _p + "requests", "requests", N_LOAD, SYNTH_APPS)
    J("load.%s.errors" % _tag, FD, LT, _p + "errors", "requests", N_LOAD, SYNTH_APPS)
    J("load.%s.throughput_rps" % _tag, FD, LT, _p + "throughput_rps", "requests/s", N_LOAD, SYNTH_APPS)
    J("load.%s.decide_p95_ms" % _tag, FD, LT, _p + "decide_p95_ms", "ms", N_LOAD, SYNTH_APPS)
    J("load.%s.contest_p50_ms" % _tag, FD, LT, _p + "contest_p50_ms", "ms", N_LOAD, SYNTH_APPS)
    J("load.%s.contest_p95_ms" % _tag, FD, LT, _p + "contest_p95_ms", "ms", N_LOAD, SYNTH_APPS)

MP = "ieee/experiments/multiproduct.json"
J("card.applications", FD, MP, "card_limit.n_applications", "applications", N_MULTI, SYNTH_APPS)
J("card.artifacts", FD, MP, "card_limit.artifacts_emitted", "artifacts", N_MULTI, SYNTH_APPS)
J("card.refused", FD, MP, "card_limit.decision_distribution.refused", "applications",
  "applications for which no artifact was issued (emission gate); " + N_MULTI, SYNTH_APPS)
J("card.fully_covered", FD, MP, "card_limit.regulation_mapping_fully_covered", "artifacts",
  "emitted artifacts whose obligation mapping is complete (100% by construction: counted over emitted "
  "artifacts); " + N_MULTI, SYNTH_APPS)
J("card.random_contests", FD, MP, "card_limit.random_contests", "contestations", N_MULTI, SYNTH_APPS)
J("card.random_auto", FD, MP, "card_limit.random_auto", "contestations", N_MULTI, SYNTH_APPS)
J("card.random_unsound", FD, MP, "card_limit.random_unsound", "decisions", "observed; " + N_MULTI, SYNTH_APPS)

HD = "ieee/experiments/heloc_drops.json"
J("heloc.total_rows", FD, HD, "total_rows", "rows", "FICO HELOC rows before exclusion")
J("heloc.kept", FD, HD, "kept", "rows", "HELOC rows retained; every HELOC figure describes these only")
J("heloc.dropped", FD, HD, "dropped", "rows", "HELOC rows excluded for special codes in the monotone features")
J("heloc.dropped_pct", FD, HD, "dropped_pct", "%", "share of HELOC rows excluded")

DC = "ieee/data/DATA_CARD.md"
T("german.rows", FD, DC, r"^\|\s*german\.data\s*\|\s*([\d,]+)\s*\|", "table row 'german.data', column 'Rows'",
  "rows", "UCI Statlog German Credit", _int)
T("taiwan.rows", FD, DC, r"^\|\s*taiwan\.csv\s*\|\s*([\d,]+)\s*\|", "table row 'taiwan.csv', column 'Rows'",
  "rows", "UCI default of credit card clients (Taiwan)", _int)

# ---- repository facts -------------------------------------------------------
BIB = "RegContest-Phase2-ESA-Submission/overleaf-journal-paper-v2/main.tex"
ENTRIES.append({"id": "repo.bibliography_entries", "kind": "count", "base": RF, "file": BIB,
                "path": r"count of '\bibitem{' in the journal manuscript source", "unit": "entries",
                "note": "bibliography of the journal manuscript (Springer format)",
                "pattern": r"\\bibitem\{"})
ENTRIES.append({"id": "repo.lean_box_soundness_file", "kind": "exists", "base": RF,
                "file": "ieee/theory/BoxSoundness.lean", "path": "file exists", "unit": "",
                "note": "Lean 4 development of the idealised integer box-soundness theorem "
                        "(does not verify the Python implementation)"})

TEST_IDS = ("repo.tests_collected", "repo.tests_passed", "repo.tests_failed")
IEEE_PREFIX = "ieee/"


# --------------------------------------------------------------------------
# Tests (optional, slow-ish): pytest in the unmodified reference implementation
# --------------------------------------------------------------------------

def _pytest(python: str, extra: List[str], timeout: int) -> str:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"      # leave no new files in the graded slice
    cmd = [python, "-m", "pytest", "-q", "-p", "no:cacheprovider"] + extra
    try:
        out = subprocess.run(cmd, cwd=str(REPO / SLICE), capture_output=True, text=True,
                             timeout=timeout, env=env)
    except (OSError, subprocess.SubprocessError) as exc:
        raise SnapshotError("could not run pytest with %s: %s" % (python, exc))
    return out.stdout + "\n" + out.stderr


def count_tests(python: str) -> Entry:
    text = _pytest(python, ["--collect-only"], 600)
    m = re.search(r"(\d+)\s+tests?\s+collected", text)
    if not m:
        raise SnapshotError("pytest --collect-only did not report a count:\n" + text[-800:])
    return {"value": int(m.group(1)), "unit": "tests", "evidence_base": RF,
            "source_file": SLICE + "/tests",
            "json_path": "pytest --collect-only -q  ('N tests collected')",
            "note": "tests collected in the reference implementation on %s" % _today()}


def run_tests(python: str) -> Dict[str, Entry]:
    text = _pytest(python, [], 3600)
    tail = text.strip().splitlines()[-1] if text.strip() else ""
    passed = re.search(r"(\d+)\s+passed", text)
    failed = re.search(r"(\d+)\s+failed", text)
    errors = re.search(r"(\d+)\s+errors?", text)
    if not passed:
        raise SnapshotError("pytest did not report a pass count:\n" + text[-1200:])
    bad = (int(failed.group(1)) if failed else 0) + (int(errors.group(1)) if errors else 0)
    common = {"unit": "tests", "evidence_base": RF, "source_file": SLICE + "/tests"}
    return {
        "repo.tests_passed": dict(common, value=int(passed.group(1)),
                                  json_path="pytest -q  ('N passed')",
                                  note="full suite run on %s: %s" % (_today(), tail.strip("= "))),
        "repo.tests_failed": dict(common, value=bad, json_path="pytest -q  ('N failed' + 'N errors')",
                                  note="full suite run on %s" % _today()),
    }


def _today() -> str:
    return _dt.date.today().isoformat()


# --------------------------------------------------------------------------
# Build the snapshot
# --------------------------------------------------------------------------

def build(previous: Optional[Dict[str, Any]], args: argparse.Namespace) -> Dict[str, Any]:
    have_ieee = (REPO / "ieee" / "experiments").is_dir()
    prev_entries: Dict[str, Entry] = (previous or {}).get("entries", {})
    entries: Dict[str, Entry] = {}
    kept_from_previous: List[str] = []
    used_files: List[str] = []

    def value_of(fid: str) -> Any:
        if fid not in entries:
            raise SnapshotError("derived figure needs '%s', which was not read" % fid)
        return entries[fid]["value"]

    for e in ENTRIES:
        fid, rel = e["id"], e["file"]
        if rel.startswith(IEEE_PREFIX) and not have_ieee:
            if fid not in prev_entries:
                raise SnapshotError(
                    "ieee/ is absent and the existing numbers.json has no entry '%s'; "
                    "run this script once in a checkout that contains ieee/" % fid)
            entries[fid] = prev_entries[fid]
            kept_from_previous.append(fid)
            continue
        kind = e["kind"]
        if kind == "json":
            value = dig(read_json(rel), e["path"], rel)
        elif kind == "derived":
            value = e["fn"](value_of)
        elif kind == "computed":
            try:
                value = e["fn"](read_json(rel))
            except (KeyError, TypeError, ValueError) as exc:
                raise SnapshotError("could not compute '%s' from %s (%s: %s)"
                                    % (fid, rel, type(exc).__name__, exc))
        elif kind == "text":
            m = re.search(e["pattern"], read_text(rel), re.M)
            if not m:
                raise SnapshotError("pattern for '%s' not found in %s (%s)" % (fid, rel, e["path"]))
            value = e["conv"](m.groups())
        elif kind == "count":
            value = len(re.findall(e["pattern"], read_text(rel)))
            if value == 0:
                raise SnapshotError("nothing counted for '%s' in %s" % (fid, rel))
        elif kind == "exists":
            if not (REPO / rel).is_file():
                raise SnapshotError("expected file is missing: %s" % rel)
            value = True
        else:  # pragma: no cover
            raise SnapshotError("unknown entry kind %r" % kind)
        if isinstance(value, (dict,)) or value is None:
            raise SnapshotError("'%s' in %s is not a plain value (path %s)" % (fid, rel, e["path"]))
        entries[fid] = {"value": value, "unit": e["unit"], "evidence_base": e["base"],
                        "source_file": rel, "json_path": e["path"], "note": e["note"]}
        if e.get("population"):
            entries[fid]["population"] = e["population"]
        if rel not in used_files:
            used_files.append(rel)

    # tests: refresh on request, otherwise keep what was recorded last time
    if args.count_tests:
        entries["repo.tests_collected"] = count_tests(args.python)
    if args.run_tests:
        entries.update(run_tests(args.python))
    for fid in TEST_IDS:
        if fid not in entries and fid in prev_entries:
            entries[fid] = prev_entries[fid]
    if "repo.tests_collected" not in entries:
        raise SnapshotError("no test count recorded yet: run once with --count-tests "
                            "(needs pytest in the interpreter, see --python)")

    # which source files differ from the committed version (a figure must trace to a COMMITTED file)
    uncommitted: List[str] = []
    status = git("status", "--porcelain", "--", *used_files)
    if status:
        uncommitted = sorted({line[3:].strip().strip('"') for line in status.splitlines() if line.strip()})

    snapshot = {
        "schema": 1,
        "generated_at": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(),
        # the last commit that changed any SOURCE file: that is the commit a reader can check the
        # figures against (HEAD may be a later commit that only touched this review folder)
        "commit": (git("log", "-1", "--format=%h", "--", *used_files)
                   or git("rev-parse", "--short", "HEAD") or "unknown"),
        "generator": "RegContest-Final-Review/deck/snapshot_numbers.py",
        "evidence_bases": {
            VS: "regcontest-vertical-slice/ and data/ -- M.Tech reference implementation; synthetic "
                "applicants; single process. This is what the live demo runs.",
            FD: "ieee/experiments/*.json -- UCI German Credit, FICO HELOC, UCI Taiwan Default and a "
                "synthetic condition; monotone-constrained XGBoost; 10 seeds. Values COPIED, source recorded. "
                "The timing, load-test and card-limit entries (marked \"population\": \"synthetic applications\") "
                "were measured on synthetic applications in the same Phase-2 code base, not on the public datasets.",
            RF: "facts about the repository itself (tests, files, bibliography).",
        },
        "four_dataset_entries": ("read from ieee/ in this run" if have_ieee else
                                 "KEPT from the previous numbers.json because ieee/ is absent"),
        "uncommitted_source_files": uncommitted,
        "source_files": {rel: sha256_of(rel) for rel in used_files},
        "entries": entries,
    }
    snapshot["_kept_from_previous"] = kept_from_previous
    return snapshot


def print_table(snapshot: Dict[str, Any]) -> None:
    rows = []
    for fid, e in snapshot["entries"].items():
        v = e["value"]
        shown = json.dumps(v) if not isinstance(v, str) else v
        if len(shown) > 34:
            shown = shown[:31] + "..."
        rows.append((fid, shown, e["unit"], e["evidence_base"], e["source_file"], e["json_path"]))
    w = [max(len(str(r[i])) for r in rows) for i in range(4)]
    say("%-*s  %-*s  %-*s  %-*s  %s" % (w[0], "id", w[1], "value", w[2], "unit", w[3], "evidence base",
                                        "source file :: key"))
    say("-" * (sum(w) + 40))
    for r in rows:
        say("%-*s  %-*s  %-*s  %-*s  %s :: %s" % (w[0], r[0], w[1], r[1], w[2], r[2], w[3], r[3], r[4], r[5]))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Snapshot every figure the final-review deck shows.")
    ap.add_argument("--out", default=str(OUT_DEFAULT), help="where to write (default: numbers.json next to this script)")
    ap.add_argument("--count-tests", action="store_true", help="re-count the slice's tests (pytest --collect-only)")
    ap.add_argument("--run-tests", action="store_true", help="run the slice's full test-suite and record passes (slow)")
    ap.add_argument("--python", default=sys.executable, help="interpreter that has pytest (default: this one)")
    ap.add_argument("--check", action="store_true", help="read and validate everything, write nothing")
    ap.add_argument("--quiet", action="store_true", help="do not print the table")
    args = ap.parse_args(argv)

    out_path = Path(args.out)
    previous = None
    if out_path.is_file():
        try:
            previous = json.loads(out_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            say("WARNING: existing %s is not valid JSON and is ignored" % out_path.name)

    try:
        snapshot = build(previous, args)
    except SnapshotError as exc:
        sys.stderr.write("snapshot_numbers.py: FAILED -- %s\n" % exc)
        return 2

    kept = snapshot.pop("_kept_from_previous")
    if not args.quiet:
        print_table(snapshot)
        say()
    say("%d figures from %d source files (commit %s)." % (len(snapshot["entries"]),
                                                          len(snapshot["source_files"]), snapshot["commit"]))
    if kept:
        say("NOTE: ieee/ is absent -- %d four-dataset entries were KEPT from the previous numbers.json."
            % len(kept))
    if snapshot["uncommitted_source_files"]:
        say("WARNING: these source files differ from the committed version; a figure must trace to a "
            "COMMITTED file:")
        for rel in snapshot["uncommitted_source_files"]:
            say("  - " + rel)
    for fid in TEST_IDS:
        if fid in snapshot["entries"] and not (args.count_tests or args.run_tests):
            e = snapshot["entries"][fid]
            say("kept %s = %s (%s)" % (fid, e["value"], e["note"]))
    if args.check:
        say("--check: nothing written.")
        return 0
    out_path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=True) + "\n", encoding="utf-8",
                        newline="\n")
    say("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
