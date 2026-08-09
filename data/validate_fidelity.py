"""Statistical fidelity test: is our synthetic data 'correct' vs a real reference?

We do NOT just assert calibration — we quantify it against the real Kaggle Indian loan dataset
(`data/kaggle/loan_approval_dataset.csv`, numeric CIBIL + real labels) using a standard battery:

  * Moments        : mean, std, median, min/max, percentiles, skew
  * SMD            : standardised mean difference |mu_r - mu_s| / pooled_sd  (effect size)
  * KS 2-sample    : statistic + p-value (H0: same distribution)
  * Wasserstein    : earth-mover distance (same units as the feature)
  * KL divergence  : KL(real||synth) and KL(synth||real), binned, base-2 bits
  * JS divergence  : symmetric, bounded [0,1] bits  -> the headline fidelity number

Comparable features (synthetic has a real counterpart):
  cibil_score      -> direct, same 300-900 scale            [fair, apples-to-apples]
  monthly_income   -> income_annum / 12                     [REGIME-DIFFERENT, see note]
  requested_emi    -> EMI(loan_amount, term, rate)          [REGIME-DIFFERENT, see note]

NOTE on regime difference: the real dataset's loans are large/asset-backed (lakhs-crores), our
synthetic generator models small *unsecured* personal loans. So income/EMI are compared on a LOG
scale (shape) as well as raw, and flagged. CIBIL is the clean, directly-comparable feature.

Run (uses the vertical-slice venv for numpy/scipy):
    regcontest-vertical-slice/.venv/Scripts/python.exe data/validate_fidelity.py
"""

from __future__ import annotations
import csv
import json
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as gen  # noqa: E402

REAL_CSV = os.path.join(os.path.dirname(__file__), "kaggle", "loan_approval_dataset.csv")
RATE = 0.12  # assumed annual interest for EMI derivation (disclosed)


def _emi(p, annual_rate, n_months):
    if n_months <= 0:
        return 0.0
    r = annual_rate / 12.0
    if r == 0:
        return p / n_months
    f = (1 + r) ** n_months
    return p * r * f / (f - 1)


def load_real():
    inc, emi, cibil = [], [], []
    with open(REAL_CSV, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        fmap = {h: h.strip() for h in rd.fieldnames}
        for raw in rd:
            row = {fmap[k]: v for k, v in raw.items()}
            income_annum = float(str(row["income_annum"]).strip())
            loan_amount = float(str(row["loan_amount"]).strip())
            term_years = float(str(row["loan_term"]).strip())
            inc.append(income_annum / 12.0)
            emi.append(_emi(loan_amount, RATE, int(term_years * 12)))
            cibil.append(float(str(row["cibil_score"]).strip()))
    return {"monthly_income": np.array(inc), "requested_emi": np.array(emi), "cibil_score": np.array(cibil)}


def load_synth(n):
    apps = gen.generate(n=n, seed=7)
    return {
        "monthly_income": np.array([a["monthly_income"] for a in apps]),
        "requested_emi": np.array([a["requested_emi"] for a in apps]),
        "cibil_score": np.array([a["cibil_score"] for a in apps]),
    }


def kl_js(real, synth, bins=40, log=False):
    r = np.log1p(real) if log else real
    s = np.log1p(synth) if log else synth
    lo, hi = min(r.min(), s.min()), max(r.max(), s.max())
    if hi <= lo:
        return 0.0, 0.0, 0.0
    edges = np.linspace(lo, hi, bins + 1)
    pr = np.histogram(r, bins=edges)[0].astype(float) + 1e-9
    ps = np.histogram(s, bins=edges)[0].astype(float) + 1e-9
    pr /= pr.sum(); ps /= ps.sum()
    kl_rs = float(np.sum(pr * np.log2(pr / ps)))
    kl_sr = float(np.sum(ps * np.log2(ps / pr)))
    m = 0.5 * (pr + ps)
    js = float(0.5 * np.sum(pr * np.log2(pr / m)) + 0.5 * np.sum(ps * np.log2(ps / m)))
    return kl_rs, kl_sr, js


def moments(x):
    return {
        "n": int(x.size), "mean": float(np.mean(x)), "std": float(np.std(x)),
        "median": float(np.median(x)), "min": float(np.min(x)), "max": float(np.max(x)),
        "p5": float(np.percentile(x, 5)), "p25": float(np.percentile(x, 25)),
        "p75": float(np.percentile(x, 75)), "p95": float(np.percentile(x, 95)),
        "cv": float(np.std(x) / np.mean(x)) if np.mean(x) else None,
        "skew": float(stats.skew(x)),
    }


def js_grade(js):
    return ("excellent" if js < 0.05 else "good" if js < 0.10 else
            "moderate" if js < 0.25 else "poor")


def compare(name, real, synth, log_regime=False):
    mr, ms = moments(real), moments(synth)
    pooled = np.sqrt((np.var(real) + np.var(synth)) / 2) or 1.0
    smd = abs(mr["mean"] - ms["mean"]) / pooled
    ks_stat, ks_p = stats.ks_2samp(real, synth)
    wass = float(stats.wasserstein_distance(real, synth))
    kl_rs, kl_sr, js = kl_js(real, synth, log=False)
    out = {
        "feature": name, "comparability": "log-regime" if log_regime else "direct",
        "real": mr, "synth": ms,
        "smd": round(smd, 3),
        "ks_stat": round(float(ks_stat), 4), "ks_p": float(ks_p),
        "wasserstein": round(wass, 2),
        "kl_real_synth_bits": round(kl_rs, 4), "kl_synth_real_bits": round(kl_sr, 4),
        "js_bits": round(js, 4), "js_grade": js_grade(js),
    }
    if log_regime:
        _, _, js_log = kl_js(real, synth, log=True)
        out["js_bits_logscale"] = round(js_log, 4)
        out["js_grade_logscale"] = js_grade(js_log)
    return out


def main():
    real = load_real()
    synth = load_synth(n=real["cibil_score"].size)  # match sample size
    results = [
        compare("cibil_score", real["cibil_score"], synth["cibil_score"], log_regime=False),
        compare("monthly_income", real["monthly_income"], synth["monthly_income"], log_regime=True),
        compare("requested_emi", real["requested_emi"], synth["requested_emi"], log_regime=True),
    ]
    report = {"real_n": int(real["cibil_score"].size), "rate_assumed": RATE, "features": results}

    out_path = os.path.join(os.path.dirname(__file__), "fidelity_results.json")
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)

    # console summary
    print(f"Real reference: {report['real_n']} rows  |  EMI rate assumed: {RATE}\n")
    hdr = f"{'feature':16} {'comp':10} {'mean(real)':>13} {'mean(synth)':>13} {'SMD':>6} {'KS p':>8} {'JS bits':>8} grade"
    print(hdr); print("-" * len(hdr))
    for r in results:
        grade = r.get("js_grade_logscale", r["js_grade"])
        js = r.get("js_bits_logscale", r["js_bits"])
        print(f"{r['feature']:16} {r['comparability']:10} {r['real']['mean']:13.1f} "
              f"{r['synth']['mean']:13.1f} {r['smd']:6.2f} {r['ks_p']:8.1e} {js:8.3f} {grade}")
    print(f"\nWrote -> {out_path}")
    print("\nReading: CIBIL is the apples-to-apples test. Income/EMI use log-scale JS because the")
    print("real loans are large/asset-backed vs our small-unsecured synthetic (regime difference).")


if __name__ == "__main__":
    main()
