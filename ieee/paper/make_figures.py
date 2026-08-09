"""Generate the IEEE-track paper figures (v3) from experiments/results.json.

Print-first: Okabe-Ito colorblind-safe palette in fixed order, secondary
encodings (hatch on bars, linestyle+marker on lines) so identity survives
grayscale. Outputs PDF (paper) + PNG (visual check).
"""

import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "experiments", "results.json")
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

C = {"synthetic": "#0072B2", "german": "#E69F00", "heloc": "#009E73",
     "taiwan": "#D55E00"}
LBL = {"synthetic": "Synthetic", "german": "German", "heloc": "HELOC",
       "taiwan": "Taiwan"}

plt.rcParams.update({
    "font.family": "serif", "font.size": 7.5, "axes.titlesize": 8,
    "axes.labelsize": 7.5, "legend.fontsize": 6.6, "xtick.labelsize": 6.8,
    "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.5,
    "axes.axisbelow": True, "figure.dpi": 200,
})

with open(RES) as fh:
    R = json.load(fh)["datasets"]
DS = [d for d in ("synthetic", "german", "heloc", "taiwan") if d in R]


def err(ci_obj):
    m = ci_obj["mean"]
    lo, hi = ci_obj["ci95"]
    return m, [[m - lo], [hi - m]]


# ---- Fig: cross-dataset escalation, witness vs certificates -----------------
fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.95), sharey=True)
for ax, batt, title in ((axes[0], "E4_random", "Random"),
                        (axes[1], "E4_selfint", "Self-interested")):
    xs = np.arange(len(DS))
    for off, mode, color, hatch in ((-0.19, "witness", "#bbbbbb", "///"),
                                    (+0.19, "certificates", None, None)):
        for i, ds in enumerate(DS):
            m, e = err(R[ds]["aggregate"][batt][mode]["escalation_pct"])
            ax.bar(i + off, m, width=0.36, color=color or C[ds], hatch=hatch,
                   edgecolor="white", linewidth=0.6, yerr=e, capsize=1.5,
                   error_kw={"linewidth": 0.7, "ecolor": "#333333"})
            ax.text(i + off, 3, f"{m:.0f}", ha="center", va="bottom",
                    fontsize=5.8, color="#111111")
    ax.set_xticks(xs, [LBL[d] for d in DS], rotation=20)
    ax.set_title(title, pad=3)
    ax.set_ylim(0, 106)
axes[0].set_ylabel("Escalation (%)")
handles = [plt.Rectangle((0, 0), 1, 1, facecolor="#bbbbbb", hatch="///",
                         edgecolor="white"),
           plt.Rectangle((0, 0), 1, 1, facecolor="#666666", edgecolor="white")]
fig.legend(handles, ["witness mode", "certificate mode"], loc="lower center",
           ncol=2, frameon=False, bbox_to_anchor=(0.55, -0.07))
fig.tight_layout(pad=0.4)
fig.savefig(os.path.join(FIG, "e4_cross.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "e4_cross.png"), bbox_inches="tight")
plt.close(fig)

# ---- Fig: box certificates break the non-monotone floor ---------------------
fig, ax = plt.subplots(figsize=(3.5, 1.9))
xs = np.arange(len(DS))
for off, key, label, hatch in (
        (-0.19, ("E4_mixed", "escalation_pct"), "dominance certs only", "///"),
        (+0.19, ("E4_band_artifact", "mixed"), "+ box certificates", None)):
    for i, ds in enumerate(DS):
        if key[0] == "E4_mixed":
            m, e = err(R[ds]["aggregate"]["E4_mixed"]["escalation_pct"])
            col = "#bbbbbb"
        else:
            m, e = err(R[ds]["aggregate"]["E4_band_artifact"]["mixed"]["escalation_pct"])
            col = C[ds]
        ax.bar(i + off, m, width=0.36, color=col, hatch=hatch, edgecolor="white",
               linewidth=0.6, yerr=e, capsize=1.5,
               error_kw={"linewidth": 0.7, "ecolor": "#333333"})
        ax.text(i + off, 2.5, f"{m:.0f}", ha="center", va="bottom", fontsize=5.8)
ax.set_xticks(xs, [LBL[d] for d in DS], rotation=20)
ax.set_ylabel("Mixed-battery escalation (%)")
ax.set_ylim(0, 100)
handles = [plt.Rectangle((0, 0), 1, 1, facecolor="#bbbbbb", hatch="///",
                         edgecolor="white"),
           plt.Rectangle((0, 0), 1, 1, facecolor="#666666", edgecolor="white")]
ax.legend(handles, ["dominance certificates only", "+ box certificates (this paper)"],
          frameon=False, loc="upper right")
fig.tight_layout(pad=0.4)
fig.savefig(os.path.join(FIG, "boxfloor.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "boxfloor.png"), bbox_inches="tight")
plt.close(fig)

# ---- Fig: knob — small multiples per dataset, 3 placements ------------------
ks = [5, 10, 20, 40, 80]
fig, axes = plt.subplots(2, 2, figsize=(3.5, 2.9), sharex=True, sharey=True)
for ax, ds in zip(axes.flat, DS):
    sens = R[ds]["aggregate"]["sensitivity"]
    uni = [sens[str(k)]["uniform_escalation_pct"]["mean"] for k in ks]
    gre = [sens[str(k)]["greedy_escalation_pct"]["mean"] for k in ks]
    rob = [sens[str(k)]["robust_escalation_pct"]["mean"] for k in ks]
    ax.plot(ks, uni, color=C[ds], ls="-", marker="o", ms=2.6, lw=1.2, label="uniform")
    ax.plot(ks, gre, color=C[ds], ls="--", marker="s", ms=2.4, lw=1.2, label="greedy")
    ax.plot(ks, rob, color=C[ds], ls=":", marker="^", ms=2.6, lw=1.2, label="robust")
    ax.set_xscale("log")
    ax.set_xticks(ks, [str(k) for k in ks])
    ax.set_title(LBL[ds], pad=2)
    if ds == DS[0]:
        ax.legend(frameon=False, loc="lower left", handlelength=1.6)
for ax in axes[-1, :]:
    ax.set_xlabel("$k$ certificates")
for ax in axes[:, 0]:
    ax.set_ylabel("Escalation (%)")
fig.tight_layout(pad=0.4)
fig.savefig(os.path.join(FIG, "knob.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "knob.png"), bbox_inches="tight")
plt.close(fig)

# ---- Fig: extraction, global + local ----------------------------------------
conds = [("raw_certs", "raw-score certs", "#0072B2", None),
         ("band_certs", "band certs", "#E69F00", None),
         ("answers_only", "answers only", "#009E73", None),
         ("oracle_queries", "oracle queries", "#555555", "///")]
fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.0), sharey=True)
for ax, prefix, title in ((axes[0], "fidelity", "Global"),
                          (axes[1], "local_fidelity", "Local (artifact neighbourhoods)")):
    xs = np.arange(len(DS))
    w = 0.19
    for j, (key, label, color, hatch) in enumerate(conds):
        for i, ds in enumerate(DS):
            m, e = err(R[ds]["aggregate"]["extraction"][f"{prefix}_{key}_pct"])
            ax.bar(i + (j - 1.5) * w, m, width=w - 0.02, color=color, hatch=hatch,
                   edgecolor="white", linewidth=0.5, yerr=e, capsize=1.2,
                   error_kw={"linewidth": 0.6, "ecolor": "#333333"},
                   label=label if (i == 0 and prefix == "fidelity") else None)
    ax.set_xticks(xs, [LBL[d] for d in DS], rotation=25)
    ax.set_title(title, pad=3, fontsize=7)
    ax.set_ylim(0, 100)
axes[0].set_ylabel("Surrogate fidelity (%)")
fig.legend(ncol=4, frameon=False, loc="lower center", bbox_to_anchor=(0.55, -0.09),
           columnspacing=0.7, handlelength=1.1, fontsize=6.2)
fig.tight_layout(pad=0.4)
fig.savefig(os.path.join(FIG, "extraction.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "extraction.png"), bbox_inches="tight")
plt.close(fig)

# ---- Fig: contestability-confidentiality frontier ---------------------------
# Disclosure accounting (worst case, upper bounds):
#   band content   : one band per shipped certificate = log2(3) bits each
#   geometry       : uniform-lattice POSITIONS are a deterministic public
#                    function of x* and the feature ranges -> 0 extra bits.
#                    Box certificates additionally reveal WHICH candidate box
#                    was decisive: <= |F|*log2(n_slab_radii+1) + n_cubes bits.
N_SLAB_RADII, N_CUBES = 4, 3
fig, ax = plt.subplots(figsize=(3.5, 2.1))
for ds in DS:
    agg = R[ds]["aggregate"]
    sens = agg["sensitivity"]
    bits = [k * math.log2(3) for k in ks]          # geometry-free by construction
    cov = [100 - sens[str(k)]["uniform_escalation_pct"]["mean"] for k in ks]
    ax.plot(bits, cov, color=C[ds], marker="o", ms=3, lw=1.3, label=LBL[ds])
    # band+box artifact, with the geometry channel priced in
    n_feat = len(R[ds]["spec"]["features"])
    n_box = agg["n_box_certs_mean"]["mean"]
    geom = n_feat * math.log2(N_SLAB_RADII + 1) + N_CUBES
    bb_bits = (12 + n_box) * math.log2(3) + geom
    bb_cov = 100 - agg["E4_band_artifact"]["random"]["escalation_pct"]["mean"]
    ax.plot([bb_bits], [bb_cov], color=C[ds], marker="*", ms=11,
            markeredgecolor="white", markeredgewidth=0.6, linestyle="none")
ax.plot([], [], color="#444444", marker="*", ms=9, linestyle="none",
        label="band+box artifact")
ax.set_xlabel("Worst-case disclosure (bits, geometry channel included)")
ax.set_ylabel("Auto-decided coverage (%)")
ax.set_ylim(30, 100)
ax.legend(frameon=False, loc="lower right", ncol=2, columnspacing=0.8,
          handlelength=1.4, fontsize=6.2)
fig.tight_layout(pad=0.4)
fig.savefig(os.path.join(FIG, "frontier.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(FIG, "frontier.png"), bbox_inches="tight")
plt.close(fig)

print("figures written to", FIG)
