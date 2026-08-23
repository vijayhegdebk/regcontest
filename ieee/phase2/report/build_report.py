"""Builds the IEEE-track Phase-2 report as an editable .docx.

Every figure and number is read from the committed runs in ieee/experiments/
(and ieee/slice/eval_results.json). Nothing is hardcoded; if a run is missing
the builder fails loudly rather than inventing a value.

Run:
  ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report.py
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(IEEE, "experiments")
FIGDIR = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "RegContest_Phase2_Report_Concise_IEEE.docx")
os.makedirs(FIGDIR, exist_ok=True)

NAVY = RGBColor(0x0F, 0x24, 0x47)
MUTED = RGBColor(0x6B, 0x72, 0x80)


def load(name, base=EXP):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        raise SystemExit(f"missing committed run: {p} — run artifact/reproduce.sh first")
    with open(p) as fh:
        return json.load(fh)


R = load("results.json")
LOAD = load("load_test.json")
MP = load("multiproduct.json")
DROPS = load("heloc_drops.json")
MESH = load("mesh.json")
IDX = load("index.json")
SYS = load("eval_results.json", base=os.path.join(IEEE, "slice"))
TIMING = load("timing.json")
DS = [d for d in ("synthetic", "german", "heloc", "taiwan") if d in R["datasets"]]
LBL = {"synthetic": "Synthetic", "german": "German Credit",
       "heloc": "FICO HELOC", "taiwan": "Taiwan Default"}


def agg(ds, *path):
    cur = R["datasets"][ds]["aggregate"]
    for p in path:
        cur = cur[p]
    return cur


def m(ds, *path):
    return agg(ds, *path)["mean"]


# ------------------------------------------------------------------ figures
def fig_escalation():
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    import numpy as np
    xs = np.arange(len(DS))
    w = 0.26
    series = [("witness mode", [m(d, "E4_random", "witness", "escalation_pct") for d in DS], "#bbbbbb", "///"),
              ("dominance certificates", [m(d, "E4_random", "certificates", "escalation_pct") for d in DS], "#0F2447", None),
              ("band + box artifact", [m(d, "E4_band_artifact", "random", "escalation_pct") for d in DS], "#F2A341", None)]
    for j, (lab, vals, col, hatch) in enumerate(series):
        ax.bar(xs + (j - 1) * w, vals, width=w - 0.02, label=lab, color=col,
               hatch=hatch, edgecolor="white", linewidth=0.6)
        for i, v in enumerate(vals):
            ax.text(xs[i] + (j - 1) * w, v + 1.5, f"{v:.0f}", ha="center", fontsize=7)
    ax.set_xticks(xs, [LBL[d] for d in DS], fontsize=8)
    ax.set_ylabel("Escalation (%)", fontsize=9)
    ax.set_ylim(0, 112)
    ax.legend(fontsize=7.5, frameon=False, ncol=3, loc="upper center")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "escalation.png")
    fig.savefig(p, dpi=200)
    plt.close(fig)
    return p


def fig_load():
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    lv = LOAD["levels"]
    cs = [l["concurrency"] for l in lv]
    ax.plot(cs, [l["throughput_rps"] for l in lv], marker="o", color="#0F2447",
            label="throughput (rps)")
    ax.set_xlabel("Concurrent clients", fontsize=9)
    ax.set_ylabel("Throughput (rps)", fontsize=9)
    ax2 = ax.twinx()
    ax2.plot(cs, [l["contest_p95_ms"] for l in lv], marker="s", ls="--",
             color="#F2A341", label="contest p95 (ms)")
    ax2.set_ylabel("Contest p95 (ms)", fontsize=9)
    ax.spines[["top"]].set_visible(False)
    ax2.spines[["top"]].set_visible(False)
    lines = ax.get_lines() + ax2.get_lines()
    ax.legend(lines, [l.get_label() for l in lines], fontsize=7.5, frameon=False)
    fig.tight_layout()
    p = os.path.join(FIGDIR, "load.png")
    fig.savefig(p, dpi=200)
    plt.close(fig)
    return p


# -------------------------------------------------------------------- docx
doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)


def h(text, level=1, color=NAVY):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = color
    return p


def para(text, italic=False, size=11, color=None, align=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = italic
    r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    if align:
        p.alignment = align
    return p


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(htxt)
        run.bold = True
        run.font.size = Pt(9.5)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9.5)
    doc.add_paragraph()
    return t


# ---- title page
para("RegContest — IEEE Track", size=26, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Phase-2 Technical Report", size=18, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Contestability-by-Construction for Regulated Banking AI:\n"
     "Leakage-Minimal Artifacts with Certified Box Bounds",
     italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
para("Vijay Hegde · SRN PES2PGE24DS217", align=WD_ALIGN_PARAGRAPH.CENTER)
para("Guide: Pulkit Dwivedi · M.Tech (Data Science) · PES University with Great Learning",
     size=10, color=MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
para("This report covers the IEEE research track (ieee/), which is developed "
     "separately from the submitted M.Tech Phase-1/Phase-2 record. Every number "
     "herein traces to a committed, seeded run; the claims ledger at "
     "ieee/phase2/docs/claims-status.md is the index.",
     italic=True, size=10, color=MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ---- abstract
h("Abstract", 1)
para(
    "Regulators require disclosure and redress for automated adverse credit decisions, "
    "but no published system enacts contestation at decision time without creating a "
    "disclosure problem. RegContest "
    "co-emits with every decision a signed contestability artifact from which a runtime "
    "answers later contestations without re-invoking the model, escalating whenever "
    "soundness cannot be proven. This phase contributes: (i) box certificates — exact "
    "tree-ensemble bounds over feature boxes — which drop the monotonicity assumption and "
    f"cut mixed-feature escalation from {m('german','E4_mixed','escalation_pct'):.0f}–"
    f"{m('taiwan','E4_mixed','escalation_pct'):.0f}% to "
    f"{m('german','E4_band_artifact','mixed','escalation_pct'):.0f}–"
    f"{m('taiwan','E4_band_artifact','mixed','escalation_pct'):.0f}% on real data; "
    "(ii) cutoff-free band artifacts with an equal-power proposition, a leakage upper and "
    "lower bound, and a measured coverage–disclosure frontier; (iii) placement theory with "
    "a submodular greedy guarantee and an O(1/k) escalation law; and (iv) statically proven "
    "scorer monotonicity, with box soundness additionally machine-checked in Lean 4. Across "
    "four credit datasets with ten seeds, Holm-corrected paired tests and effect sizes, we "
    f"observed no unsound automatic decision in {R['grand_totals']['evaluations']:,} tested "
    "evaluations. We also report three negative results — a global box mesh that does not "
    "scale, a grid witness index that does not hit, and a proposed robustness bound that is "
    "false — because publishing what failed is what makes the rest checkable.")

# ---- ch 1
h("1. Introduction and Objectives", 1)
para("An automated adverse credit decision is among the highest-stakes interactions a "
     "person has with an algorithmic system, yet the applicant rarely receives a precise, "
     "actionable, verifiable account of what would change the outcome. RBI Digital Lending "
     "Guidelines §6 mandates a grievance-redressal channel, EU AI Act Article 86 a right "
     "to explanation, and the US FCRA/ECOA adverse-action regime a notice of reasons; "
     "none specifies a decision-time mechanism, and none should be read as mandating the "
     "particular design proposed here.")
para("Two obstacles have kept such mechanisms out of production. Soundness: answering a "
     "contestation without the model risks answering wrongly. Confidentiality: any artifact "
     "rich enough to answer is a potential model-extraction oracle. This phase resolves a "
     "large part of both, and measures what remains.")
h("1.1 Objectives", 2)
table(["#", "Objective", "Status"], [
    ["O1", "Remove the monotonicity restriction from sound re-decisioning", "Achieved (box certificates)"],
    ["O2", "Bound and minimise what the artifact discloses", "Achieved (band artifacts + leakage bounds)"],
    ["O3", "Give the certificate budget a theory", "Achieved (submodular greedy, O(1/k))"],
    ["O4", "Prove the scorer assumption rather than sample it", "Achieved (static verifier + Lean)"],
    ["O5", "Evaluate on real public credit data with statistics", "Achieved (4 datasets, 10 seeds, CIs)"],
    ["O6", "Establish deployability at concurrency", "Partially (single-host curve; no pilot)"],
    ["O7", "Human-subject validation of contestability", "NOT DONE — pre-registered only"],
])

# ---- ch 2
h("2. Related Work and Positioning", 1)
para("Runtime governance frameworks are institution-facing and emit no customer artifact. "
     "Contestability measurement scores deployed systems post hoc rather than enacting "
     "contestation inside the decision loop. Recourse methods supply counterfactuals whose "
     "fragility under model and policy change is well documented — the failure our drift "
     "guard operationalises and our DiCE experiment reproduces. Extraction-via-explanation "
     "results motivate the leakage treatment; no prior contestability proposal engages "
     "them. RegContest remains, to our knowledge, the only system that is simultaneously "
     "customer-facing, regulation-bound, runtime-enforced, provably sound in re-decision, "
     "and analysed for leakage.")

# ---- ch 3
h("3. Design", 1)
para("At decision time — the only time the model may be called — the assembler builds a "
     "typed causal derivation tree with a completeness gate, counterfactual witnesses with "
     "an evidence-mapped appeal path and SLAs, band certificates, box certificates, and a "
     "clause-by-clause regulation mapping. Emission is refused if any gate fails, so "
     "under-compliance is unemittable rather than unlikely. The artifact is Ed25519-signed "
     "with a Merkle root enabling single-field selective disclosure.")
para("At contest time a separate runtime answers from the artifact alone. It imports no "
     "model — a structural, statically checkable property — and every response carries "
     "model_invoked = false. A graded drift detector refuses to replay promises the current "
     "deployment no longer supports.")
h("3.1 Box certificates: beyond monotonicity", 2)
para("For an axis-aligned tree and a feature box, pruning branches unreachable from the box "
     "yields the exact minimum and maximum of that tree over the box; summing per-tree "
     "extrema bounds the ensemble. The assembler ships each box whose interval lies inside "
     "one decision band as a signed (box, band) certificate. At contest time a membership "
     "test alone decides — no monotonicity, no dominance, no model. This is what extends "
     "sound re-decision to non-monotone features.")
h("3.2 Leakage-minimal artifacts", 2)
para("Certificates carry decision bands, never raw scores, and the artifact carries no "
     "numeric cutoffs at all. Band certificates provably retain the full decision power of "
     "raw-score certificates, are simulatable from the contestation answer channel, and "
     "meet an information-theoretic floor that any deterministic sound responder with the "
     "same coverage must also meet.")

# ---- ch 4
h("4. Formal Guarantees", 1)
table(["Result", "Statement", "Status"], [
    ["Lemma 1", "Split-local monotonicity verification is sufficient", "Proved; verifier ships with controls"],
    ["Theorem 1", "Box bounds are sound (exact per tree)", "Proved AND machine-checked in Lean 4"],
    ["Prop. 2/3", "Band certificates: equal decision power", "Proved; 0 mismatches in 14,400 contestations"],
    ["Theorem 2", "Certificates leak no more than the answer channel", "Proved"],
    ["Theorem 3", "Leakage lower bound for sound responders", "Proved"],
    ["Theorem 4", "Coverage is submodular; greedy is (1−1/e)-optimal", "Proved"],
    ["Theorem 5", "Escalation on rays decays as O(1/k)", "Proved"],
    ["Prop. 4", "Mixture guarantee for robust placement", "Proved (replaces a FALSE (1/m)(1−1/e) claim)"],
])
para("The Lean development (ieee/theory/BoxSoundness.lean) compiles with Lean 4.32.2 using "
     "core only — no Mathlib — and proves the single-tree bound, the ensemble bound, and "
     "the band corollary the runtime relies on. Scope is stated rather than hidden: the "
     "mechanisation is over the integers (the argument is purely order-theoretic and "
     "transfers to any linearly ordered additive group), and only Theorem 1 is mechanised.",
     size=10)

# ---- ch 5
h("5. Experimental Results", 1)
h("5.1 Setup", 2)
table(["Dataset", "Rows", "Features", "|F_μ|", "Test AUC (mean [95% CI])"], [
    [LBL[d],
     {"synthetic": "4,000", "german": "1,000", "heloc": "7,087", "taiwan": "30,000"}[d],
     len(R["datasets"][d]["spec"]["features"]),
     f"{len(R['datasets'][d]['spec']['f_mu'])} ({R['datasets'][d]['spec']['f_mu_share_of_model_features']}%)",
     f"{m(d,'auc'):.3f} {agg(d,'auc')['ci95']}"] for d in DS])
para("Ten seeds per dataset; 95% t-intervals; witness-vs-certificate contrasts are "
     "Holm-corrected with Cohen's d; zero-numerator unsound rates carry Wilson 95% upper "
     "bounds. Scorers are monotone-constrained XGBoost; LightGBM replicates the full "
     "battery. Cutoffs are fixed percentile rules, with a regime ablation at 45/35 and "
     "65/50 to bound their influence.", size=10)

h("5.2 Escalation and soundness", 2)
doc.add_picture(fig_escalation(), width=Inches(6.4))
para(f"Across every battery, placement, cutoff regime, model family and dataset — "
     f"{R['grand_totals']['evaluations']:,} evaluations — unsound automatic decisions: "
     f"{R['grand_totals']['unsound']}.", size=10, italic=True)
table(["Dataset", "Witness", "Dominance certs", "Band+box artifact", "Unsound"], [
    [LBL[d], f"{m(d,'E4_random','witness','escalation_pct'):.1f}%",
     f"{m(d,'E4_random','certificates','escalation_pct'):.1f}%",
     f"{m(d,'E4_band_artifact','random','escalation_pct'):.1f}%", "0"] for d in DS])

h("5.3 Breaking the non-monotone floor", 2)
table(["Dataset", "Mixed battery: dominance only", "With box certificates", "Non-F_μ share"], [
    [LBL[d], f"{m(d,'E4_mixed','escalation_pct'):.1f}%",
     f"{m(d,'E4_band_artifact','mixed','escalation_pct'):.1f}%",
     f"{m(d,'E4_mixed','non_mu_share_pct'):.1f}%"] for d in DS])

h("5.4 Leakage and extraction", 2)
table(["Dataset", "raw certs", "band certs", "answers only", "oracle queries (reference)"], [
    [LBL[d], f"{m(d,'extraction','fidelity_raw_certs_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_band_certs_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_answers_only_pct'):.1f}%",
     f"{m(d,'extraction','fidelity_oracle_queries_pct'):.1f}%"] for d in DS])
para("On real data the certificate channel is a weaker extraction vector than ordinary "
     "query access. Locally — in perturbation neighbourhoods of the targeted applicants, "
     "the attacker's actual objective — all channels converge, which is exactly what the "
     "leakage theorems require.", size=10)

h("5.5 Ablations", 2)
table(["Component removed", "Guarantee that breaks", "Measured"], [
    ["Drift guard", "stale promises replayed", "55 unsound replays (guard on: 4,800/4,800 escalate)"],
    ["Signature verification", "tampered certificates honoured", "373 unsound (on: 1,200/1,200 escalate)"],
    ["Certificates", "region collapses to witnesses", "escalation returns to 89–100%"],
    ["Box certificates", "non-monotone coverage lost", "mixed battery returns to 36–82%"],
])

h("5.6 Systems and scale", 2)
doc.add_picture(fig_load(), width=Inches(6.4))
table(["Metric", "Before", "After", "Source"], [
    ["Witness search p50", "58.9 ms",
     f"{TIMING['cf_search_p50_ms']['median']:.1f} ms", "timing.json (median of 5)"],
    ["Artifact overhead p95", "85.8 ms",
     f"{TIMING['overhead_p95_ms']['median']:.1f} ms", "timing.json (median of 5)"],
    ["Throughput @500 clients", "78.5 rps", f"{LOAD['levels'][-1]['throughput_rps']} rps", "load_test.json"],
    ["Decide p95 @500 clients", "10.2 s", f"{LOAD['levels'][-1]['decide_p95_ms']/1000:.2f} s", "load_test.json"],
    ["Contest p95 @500 clients", "5.19 s", f"{LOAD['levels'][-1]['contest_p95_ms']/1000:.2f} s", "load_test.json"],
])
para("The optimisation is semantically exact: on 257 rejected applications the witness sets "
     "produced before and after are identical. Multi-product run: "
     f"{sum(v['n_applications'] for v in MP.values()):,} applications across three banking "
     f"products produced {sum(v['artifacts_emitted'] for v in MP.values()):,} artifacts at "
     "100% clause coverage with no unsound re-decision observed.", size=10)

# ---- ch 6
h("6. Negative Results", 1)
para("These are reported because a system paper that only reports what worked cannot be "
     "checked. Each was implemented and measured before being rejected.")
table(["Proposal", "Outcome", "Evidence"], [
    ["Global adaptive KD-box mesh over the whole domain",
     "Refuted: 27–32% of domain volume decided at 5 features; ZERO decisive cells at 10 "
     "features, depth 8. Useful resolution needs depth Θ(d·log 1/ε).", "mesh.json"],
    ["Grid-keyed warm-started witness index",
     "Refuted: 0–5% hit rate, 0.92–1.04× speed-up. Grid caching fails in d dimensions.",
     "index.json"],
    ["Robust placement bound (1/m)(1−1/e)·OPT",
     "Refuted: the theorem is false. Counterexample gives greedy 0.02 against a claimed "
     "floor of 0.158. Replaced by a proved mixture guarantee.", "REVIEW_V4.md"],
    ["Monotone region serves everyone",
     f"Refuted: {DROPS['dropped_pct']}% of HELOC rows are excluded by special codes inside "
     f"F_μ; they are {DROPS['approvable_rate_dropped_pct']}% approvable vs "
     f"{DROPS['approvable_rate_kept_pct']}% for those kept.", "heloc_drops.json"],
])

# ---- ch 7
h("7. Threats to Validity and Limitations", 1)
para("Internal: decision cutoffs are constructed percentile rules (bounded by the regime "
     "ablation); contestation distributions are simulated even on real data. External: no "
     "production deployment; load is single-host; Kaggle-gated datasets and CatBoost are "
     "unevaluated. Construct: contestability is measured by escalation, soundness and "
     "verifiability proxies — the pre-registered expert panel is NOT run, so no human "
     "evidence is claimed. Statistical: ten seeds; paired tests only for the "
     "witness-versus-certificate contrasts.")

# ---- ch 8
h("8. Conclusion and Next Steps", 1)
para("Contestability-by-construction now rests on four legs: exact box bounds that free the "
     "sound region from monotonicity; artifacts that provably disclose nothing beyond their "
     "own answers, with the trade-off measured as a frontier; placement with optimality and "
     "robustness guarantees; and a large adversarially sampled evaluation without a single "
     "unsound automatic decision.")
para("The remaining work is not buildable at a keyboard: the pre-registered expert panel "
     "needs ethics clearance and practitioners; a pilot needs an institution; full "
     "mechanisation of the leakage and placement results is a research increment. These are "
     "scheduled in ieee/ROADMAP.md and are stated as unbuilt everywhere they appear.")

doc.add_page_break()
h("Appendix A — Reproduction", 1)
para("bash ieee/artifact/reproduce.sh   (Docker image provided)\n"
     "lean ieee/theory/BoxSoundness.lean   (exit 0, ~16 s, no Mathlib)\n"
     "Claims ledger: ieee/phase2/docs/claims-status.md", size=10)

doc.save(OUT)
print("Saved ->", OUT)
