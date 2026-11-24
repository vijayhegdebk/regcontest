"""Report charts in the same design language as the diagrams.

Palette: royal blue #1A56B0 primary, gold #E8A33D secondary, teal #2F9E8F
third series, slate #8A94A6 baselines (hatched), red #C62828 reserved for
exception semantics, navy ink. Verdana to match the PlantUML figures.

Every number is read from the committed runs (results.json, load_test.json);
a missing run fails the build. make_all(figdir) renders all six charts and
returns {key: path}; the four report builders consume it.
"""

import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IEEE = os.path.dirname(os.path.dirname(HERE))
EXP = os.path.join(IEEE, "experiments")

ROYAL = "#1A56B0"
ROYAL_LT = "#7FA8E0"
NAVY = "#16325C"
GOLD = "#E8A33D"
TEAL = "#2F9E8F"
SLATE = "#8A94A6"
RED = "#C62828"
INK = "#1B1F27"
INK2 = "#3D4757"
GRID = "#E3E8EF"

LBL = {"synthetic": "Synthetic", "german": "German", "heloc": "HELOC",
       "taiwan": "Taiwan"}
DSC = {"synthetic": SLATE, "german": ROYAL, "heloc": TEAL, "taiwan": GOLD}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Verdana", "DejaVu Sans"],
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "legend.fontsize": 8.5, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": "#B9C2CE",
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.7,
    "axes.axisbelow": True, "figure.dpi": 200,
})


def _load(name):
    p = os.path.join(EXP, name)
    if not os.path.exists(p):
        raise SystemExit(f"missing committed run: {p}")
    with open(p) as fh:
        return json.load(fh)


def _err(ci_obj):
    m = ci_obj["mean"]
    lo, hi = ci_obj["ci95"]
    return m, [[m - lo], [hi - m]]


def chart_escalation(R, DS, path):
    """Random battery: witness vs dominance certificates vs band+box."""
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    xs = np.arange(len(DS))
    w = 0.26
    series = [
        ("witness mode", SLATE, "//",
         [R[d]["aggregate"]["E4_random"]["witness"]["escalation_pct"]["mean"] for d in DS]),
        ("dominance certificates", ROYAL_LT, None,
         [R[d]["aggregate"]["E4_random"]["certificates"]["escalation_pct"]["mean"] for d in DS]),
        ("band + box artifact", ROYAL, None,
         [R[d]["aggregate"]["E4_band_artifact"]["random"]["escalation_pct"]["mean"] for d in DS]),
    ]
    for j, (lab, col, hatch, vals) in enumerate(series):
        ax.bar(xs + (j - 1) * w, vals, width=w - 0.03, label=lab, color=col,
               hatch=hatch, edgecolor="white", linewidth=0.8, zorder=3)
        for i, v in enumerate(vals):
            ax.text(xs[i] + (j - 1) * w, v + 1.8, f"{v:.0f}", ha="center",
                    fontsize=7.6, color=INK)
    ax.set_xticks(xs, [LBL[d] for d in DS])
    ax.set_ylabel("Escalation (%)")
    ax.set_ylim(0, 114)
    ax.legend(frameon=False, ncol=3, loc="upper center")
    fig.tight_layout(pad=0.5)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_load(LOAD, path):
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    lv = LOAD["levels"]
    cs = [l["concurrency"] for l in lv]
    ax.plot(cs, [l["throughput_rps"] for l in lv], marker="o", ms=5, lw=1.8,
            color=ROYAL, label="throughput (rps)", zorder=3)
    ax.set_xlabel("Concurrent clients")
    ax.set_ylabel("Throughput (rps)")
    ax2 = ax.twinx()
    ax2.plot(cs, [l["contest_p95_ms"] for l in lv], marker="s", ms=5, lw=1.8,
             ls="--", color=GOLD, label="contest p95 (ms)", zorder=3)
    ax2.set_ylabel("Contest p95 (ms)")
    ax2.grid(False)
    for a in (ax, ax2):
        a.spines["top"].set_visible(False)
    lines = ax.get_lines() + ax2.get_lines()
    ax.legend(lines, [l.get_label() for l in lines], frameon=False,
              loc="upper left")
    fig.tight_layout(pad=0.5)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_boxfloor(R, DS, path):
    """Mixed-feature escalation: dominance only vs + box certificates."""
    fig, ax = plt.subplots(figsize=(6.2, 3.1))
    xs = np.arange(len(DS))
    for off, lab, col, hatch, get in (
            (-0.19, "dominance certificates only", SLATE, "//",
             lambda d: _err(R[d]["aggregate"]["E4_mixed"]["escalation_pct"])),
            (+0.19, "+ box certificates", ROYAL, None,
             lambda d: _err(R[d]["aggregate"]["E4_band_artifact"]["mixed"]["escalation_pct"]))):
        for i, d in enumerate(DS):
            m, e = get(d)
            ax.bar(i + off, m, width=0.36, color=col, hatch=hatch,
                   edgecolor="white", linewidth=0.8, yerr=e, capsize=2.2,
                   error_kw={"linewidth": 0.9, "ecolor": INK2}, zorder=3,
                   label=lab if i == 0 else None)
            ax.text(i + off, m + 2.5, f"{m:.0f}", ha="center", fontsize=7.6,
                    color=INK)
    ax.set_xticks(xs, [LBL[d] for d in DS])
    ax.set_ylabel("Mixed-battery escalation (%)")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout(pad=0.5)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_extraction(R, DS, path):
    conds = [("raw_certs", "raw-score certs", ROYAL, None),
             ("band_certs", "band certs", GOLD, None),
             ("answers_only", "answers only", TEAL, None),
             ("oracle_queries", "oracle queries", SLATE, "//")]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.2), sharey=True)
    for ax, prefix, title in ((axes[0], "fidelity", "Global"),
                              (axes[1], "local_fidelity",
                               "Local (artifact neighbourhoods)")):
        xs = np.arange(len(DS))
        w = 0.19
        for j, (key, lab, col, hatch) in enumerate(conds):
            for i, d in enumerate(DS):
                m, e = _err(R[d]["aggregate"]["extraction"][f"{prefix}_{key}_pct"])
                ax.bar(i + (j - 1.5) * w, m, width=w - 0.02, color=col,
                       hatch=hatch, edgecolor="white", linewidth=0.6, yerr=e,
                       capsize=1.6, error_kw={"linewidth": 0.7, "ecolor": INK2},
                       zorder=3,
                       label=lab if (i == 0 and prefix == "fidelity") else None)
        ax.set_xticks(xs, [LBL[d] for d in DS], rotation=20)
        ax.set_title(title)
        ax.set_ylim(0, 100)
    axes[0].set_ylabel("Surrogate fidelity (%)")
    fig.legend(ncol=4, frameon=False, loc="lower center",
               bbox_to_anchor=(0.54, -0.04), columnspacing=1.0)
    fig.tight_layout(pad=0.5, rect=(0, 0.05, 1, 1))
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_knob(R, DS, path):
    ks = [5, 10, 20, 40, 80]
    fig, axes = plt.subplots(2, 2, figsize=(6.4, 4.6), sharex=True, sharey=True)
    for ax, d in zip(axes.flat, DS):
        sens = R[d]["aggregate"]["sensitivity"]
        uni = [sens[str(k)]["uniform_escalation_pct"]["mean"] for k in ks]
        gre = [sens[str(k)]["greedy_escalation_pct"]["mean"] for k in ks]
        rob = [sens[str(k)]["robust_escalation_pct"]["mean"] for k in ks]
        ax.plot(ks, uni, color=ROYAL, ls="-", marker="o", ms=4, lw=1.6,
                label="uniform", zorder=3)
        ax.plot(ks, gre, color=GOLD, ls="--", marker="s", ms=4, lw=1.6,
                label="greedy", zorder=3)
        ax.plot(ks, rob, color=SLATE, ls=":", marker="^", ms=4.5, lw=1.6,
                label="robust", zorder=3)
        ax.set_xscale("log")
        ax.set_xticks(ks, [str(k) for k in ks])
        ax.set_title(LBL[d], pad=3)
        if d == DS[0]:
            ax.legend(frameon=False, loc="lower left", handlelength=1.8)
    for ax in axes[-1, :]:
        ax.set_xlabel("k certificates")
    for ax in axes[:, 0]:
        ax.set_ylabel("Escalation (%)")
    fig.tight_layout(pad=0.5)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_frontier(R, DS, path):
    # Disclosure accounting mirrors the conference paper exactly (worst case,
    # upper bounds): one band symbol per certificate = log2(3) bits; box
    # certificates additionally reveal which candidate box was decisive.
    ks = [5, 10, 20, 40, 80]
    N_SLAB_RADII, N_CUBES = 4, 3
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    for d in DS:
        agg = R[d]["aggregate"]
        sens = agg["sensitivity"]
        bits = [k * math.log2(3) for k in ks]
        cov = [100 - sens[str(k)]["uniform_escalation_pct"]["mean"] for k in ks]
        ax.plot(bits, cov, color=DSC[d], marker="o", ms=4.5, lw=1.7,
                label=LBL[d], zorder=3)
        n_feat = len(R[d]["spec"]["features"])
        n_box = agg["n_box_certs_mean"]["mean"]
        geom = n_feat * math.log2(N_SLAB_RADII + 1) + N_CUBES
        bb_bits = (12 + n_box) * math.log2(3) + geom
        bb_cov = 100 - agg["E4_band_artifact"]["random"]["escalation_pct"]["mean"]
        ax.plot([bb_bits], [bb_cov], color=DSC[d], marker="*", ms=15,
                markeredgecolor="white", markeredgewidth=0.8, linestyle="none",
                zorder=4)
    ax.plot([], [], color=NAVY, marker="*", ms=11, linestyle="none",
            label="band+box artifact")
    ax.set_xlabel("Worst-case disclosure (bits, geometry channel included)")
    ax.set_ylabel("Auto-decided coverage (%)")
    ax.set_ylim(30, 100)
    ax.legend(frameon=False, loc="lower right", ncol=2, columnspacing=1.0)
    fig.tight_layout(pad=0.5)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_escalation_paper(R, DS, path):
    """Column-width variant of the escalation chart for the IEEEtran paper."""
    with plt.rc_context({"font.size": 7, "legend.fontsize": 6.2,
                         "xtick.labelsize": 6.8, "ytick.labelsize": 6.8,
                         "axes.labelsize": 7.2}):
        fig, ax = plt.subplots(figsize=(3.45, 2.05), dpi=300)
        xs = np.arange(len(DS))
        w = 0.26
        series = [
            ("witness mode", SLATE, "//",
             [R[d]["aggregate"]["E4_random"]["witness"]["escalation_pct"]["mean"] for d in DS]),
            ("dominance certs", ROYAL_LT, None,
             [R[d]["aggregate"]["E4_random"]["certificates"]["escalation_pct"]["mean"] for d in DS]),
            ("band + box artifact", ROYAL, None,
             [R[d]["aggregate"]["E4_band_artifact"]["random"]["escalation_pct"]["mean"] for d in DS]),
        ]
        for j, (lab, col, hatch, vals) in enumerate(series):
            ax.bar(xs + (j - 1) * w, vals, width=w - 0.03, label=lab, color=col,
                   hatch=hatch, edgecolor="white", linewidth=0.6, zorder=3)
            for i, v in enumerate(vals):
                ax.text(xs[i] + (j - 1) * w, v + 2.2, f"{v:.0f}", ha="center",
                        fontsize=5.4, color=INK)
        ax.set_xticks(xs, [LBL[d] for d in DS])
        ax.set_ylabel("Escalation (%)")
        ax.set_ylim(0, 119)
        ax.legend(frameon=False, ncol=3, loc="upper center",
                  columnspacing=0.8, handlelength=1.1)
        fig.tight_layout(pad=0.3)
        fig.savefig(path, bbox_inches="tight", facecolor="white")
        plt.close(fig)


def chart_frontier_paper(R, DS, path):
    """Column-width variant of the coverage-disclosure frontier."""
    ks = [5, 10, 20, 40, 80]
    N_SLAB_RADII, N_CUBES = 4, 3
    with plt.rc_context({"font.size": 7, "legend.fontsize": 6.2,
                         "xtick.labelsize": 6.8, "ytick.labelsize": 6.8,
                         "axes.labelsize": 7.2}):
        fig, ax = plt.subplots(figsize=(3.45, 2.3), dpi=300)
        for d in DS:
            agg = R[d]["aggregate"]
            sens = agg["sensitivity"]
            bits = [k * math.log2(3) for k in ks]
            cov = [100 - sens[str(k)]["uniform_escalation_pct"]["mean"] for k in ks]
            ax.plot(bits, cov, color=DSC[d], marker="o", ms=2.8, lw=1.2,
                    label=LBL[d], zorder=3)
            n_feat = len(R[d]["spec"]["features"])
            n_box = agg["n_box_certs_mean"]["mean"]
            geom = n_feat * math.log2(N_SLAB_RADII + 1) + N_CUBES
            bb_bits = (12 + n_box) * math.log2(3) + geom
            bb_cov = 100 - agg["E4_band_artifact"]["random"]["escalation_pct"]["mean"]
            ax.plot([bb_bits], [bb_cov], color=DSC[d], marker="*", ms=10,
                    markeredgecolor="white", markeredgewidth=0.6,
                    linestyle="none", zorder=4)
        ax.plot([], [], color=NAVY, marker="*", ms=8, linestyle="none",
                label="band+box artifact")
        ax.set_xlabel("Worst-case disclosure (bits, geometry included)")
        ax.set_ylabel("Auto-decided coverage (%)")
        ax.set_ylim(30, 100)
        ax.legend(frameon=False, loc="lower right", ncol=2,
                  columnspacing=0.7, handlelength=1.2)
        fig.tight_layout(pad=0.3)
        fig.savefig(path, bbox_inches="tight", facecolor="white")
        plt.close(fig)


def make_paper(figdir):
    """Column-width chart variants consumed by the conference paper."""
    os.makedirs(figdir, exist_ok=True)
    R = _load("results.json")["datasets"]
    DS = [d for d in ("synthetic", "german", "heloc", "taiwan") if d in R]
    out = {
        "escalation": os.path.join(figdir, "pes_paper_escalation.png"),
        "frontier": os.path.join(figdir, "pes_paper_frontier.png"),
    }
    chart_escalation_paper(R, DS, out["escalation"])
    chart_frontier_paper(R, DS, out["frontier"])
    return out


def make_all(figdir):
    os.makedirs(figdir, exist_ok=True)
    R = _load("results.json")["datasets"]
    LOAD = _load("load_test.json")
    DS = [d for d in ("synthetic", "german", "heloc", "taiwan") if d in R]
    out = {
        "escalation": os.path.join(figdir, "pes_fig61_escalation.png"),
        "load": os.path.join(figdir, "pes_fig64_load.png"),
        "boxfloor": os.path.join(figdir, "pes_fig62_boxfloor.png"),
        "extraction": os.path.join(figdir, "pes_fig63_extraction.png"),
        "knob": os.path.join(figdir, "pes_fig65_knob.png"),
        "frontier": os.path.join(figdir, "pes_fig66_frontier.png"),
    }
    chart_escalation(R, DS, out["escalation"])
    chart_load(LOAD, out["load"])
    chart_boxfloor(R, DS, out["boxfloor"])
    chart_extraction(R, DS, out["extraction"])
    chart_knob(R, DS, out["knob"])
    chart_frontier(R, DS, out["frontier"])
    return out


if __name__ == "__main__":
    for k, p in make_all(os.path.join(HERE, "figures")).items():
        print(k, "->", p)
