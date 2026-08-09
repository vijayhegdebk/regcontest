"""Build figures for the IEEE conference paper (conference-paper/regcontest-ieee/).

Every number is read from the measured eval JSONs in regcontest-vertical-slice/
so the figures cannot drift from the evidence. Run with the slice venv python:

    regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_conference_paper_figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "conference-paper" / "regcontest-ieee" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

EVAL = json.loads((ROOT / "regcontest-vertical-slice" / "eval_results.json").read_text())

# Palette (dataviz reference instance, light mode)
BLUE = "#2a78d6"        # categorical slot 1
BLUE_250 = "#86b6ef"    # ordinal light step (p50)
ORANGE = "#eb6834"      # categorical slot 2
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASE = "#c3c2b7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8,
    "axes.edgecolor": BASE,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "svg.fonttype": "none",
})


def box(ax, x, y, w, h, text, fc="#f2f6fc", ec=BASE, bold=False, fs=7.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012",
                                fc=fc, ec=ec, lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=9, lw=0.9, color=INK2,
                                 shrinkA=1, shrinkB=1))


# ---------------------------------------------------------------- Fig 1: architecture
def fig_architecture():
    fig, ax = plt.subplots(figsize=(7.1, 3.5))
    ax.set_xlim(0, 102)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(1, 97, "DECISION TIME  (the only time the model may be called)",
            fontsize=8, fontweight="bold", color=INK2)
    row1 = [("Application\n(loan / card-limit)", 1), ("Manifest-driven\nfeature derivation", 19),
            ("Policy engine\n(hard monotone\nclauses)", 37), ("Monotone scorer\n(constrained\nXGBoost)", 55),
            ("Decision rule\n(cutoffs)", 73)]
    for text, x in row1:
        box(ax, x, 80, 15.5, 13, text, fs=7)
    for _, x in row1[:-1]:
        arrow(ax, x + 15.5, 86.5, x + 18.9, 86.5)

    # decision result curves around the assembly-input row into the assembler
    ax.add_patch(FancyArrowPatch((88.5, 82), (82.5, 40), arrowstyle="-|>",
                                 mutation_scale=9, lw=0.9, color=INK2,
                                 connectionstyle="arc3,rad=-0.35",
                                 shrinkA=1, shrinkB=1))

    row2 = [("Derivation tree +\ncompleteness gate", 3), ("Counterfactual\nwitnesses (minimal,\nmonotone)", 27),
            ("Score certificates\n(signed lattice of\nverified scores)", 51), ("RBI §6 gate +\nappeal path +\nevidence map", 75)]
    targets = [25, 40, 60, 75]
    for (text, x), tx in zip(row2, targets):
        box(ax, x, 56, 19, 14, text, fs=7)
        arrow(ax, x + 9.5, 56, tx, 48)

    box(ax, 18, 37, 64, 10.5,
        "Artifact assembler — Ed25519-signed contestability artifact v0.2\n"
        "+ Merkle root over all fields (selective disclosure)", fc="#fdf3e3", bold=True, fs=7.4)

    ax.plot([0, 102], [33, 33], color=GRID, lw=0.8, ls=(0, (4, 3)))
    ax.text(1, 28.5, "CONTEST TIME  (no model access — structurally enforced)",
            fontsize=8, fontweight="bold", color=INK2)

    box(ax, 1, 8, 15, 13, "Customer\ncontestation", fs=7)
    box(ax, 20, 8, 21, 13, "Drift detector\nvalid / degraded / stale", fs=7)
    box(ax, 45, 8, 23, 13, "Re-decisioning runtime\ncertificate bounds +\nwitness domination", fc="#eaf1fb", bold=True, fs=7)
    box(ax, 72, 12.5, 27, 8.5, "Auto re-decision\n(model_invoked = false)", fs=7)
    box(ax, 72, 1.5, 27, 8.5, "Escalate to human review\n(complete outside region)", fs=7)
    arrow(ax, 16, 14.5, 19.9, 14.5)
    arrow(ax, 41, 14.5, 44.9, 14.5)
    arrow(ax, 68, 17, 71.9, 17)
    arrow(ax, 68, 11, 71.9, 6.5)
    arrow(ax, 50, 37, 50, 21.5)  # artifact feeds runtime

    fig.savefig(OUT / "architecture.pdf", bbox_inches="tight")
    fig.savefig(OUT / "architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------- Fig 2: certificate interval decision
def fig_certificates():
    fig, ax = plt.subplots(figsize=(3.5, 1.95))
    r_cut, a_cut = 0.45, 0.62

    ax.axvspan(0, r_cut, color="#fdeeee", zorder=0)
    ax.axvspan(r_cut, a_cut, color="#f6f5f0", zorder=0)
    ax.axvspan(a_cut, 1, color="#eaf5ef", zorder=0)
    for x, lab, dy, halign in [(r_cut, "review cutoff", 4.28, "right"),
                               (a_cut, "approve cutoff", 4.28, "left")]:
        ax.axvline(x, color=INK2, lw=0.9, ls=(0, (4, 2)))
        ax.text(x - 0.015 if halign == "right" else x + 0.015, dy, lab,
                ha=halign, fontsize=6.8, color=INK2)
    ax.text(r_cut / 2, 0.32, "reject band", ha="center", fontsize=6.8, color=MUTED)
    ax.text((r_cut + a_cut) / 2, 0.32, "review band", ha="center", fontsize=6.8, color=MUTED)
    ax.text((a_cut + 1) / 2, 0.32, "approve band", ha="center", fontsize=6.8, color=MUTED)

    cases = [  # (lo, hi, y, verdict, anchor)
        (0.68, 0.86, 3.1, "auto-approve: lower bound ≥ approve cutoff", "right"),
        (0.12, 0.38, 2.15, "auto-reject: upper bound < review cutoff", "left"),
        (0.52, 0.71, 1.2, "escalate: interval spans a cutoff", "center"),
    ]
    for lo, hi, y, verdict, anchor in cases:
        color = BLUE if y > 1.5 else ORANGE
        ax.plot([lo, hi], [y, y], color=color, lw=2.2, solid_capstyle="butt")
        for x in (lo, hi):
            ax.plot([x, x], [y - 0.1, y + 0.1], color=color, lw=2.2)
        tx = {"right": hi, "left": lo, "center": (lo + hi) / 2}[anchor]
        ax.text(tx, y + 0.32, verdict, ha=anchor, va="center",
                fontsize=6.8, color=INK)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 4.6)
    ax.set_yticks([])
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.spines["bottom"].set_visible(True)
    fig.savefig(OUT / "certificate_bounds.pdf", bbox_inches="tight")
    fig.savefig(OUT / "certificate_bounds.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------- Fig 3: E4 region enlargement
def fig_e4():
    e4 = EVAL["E4_escalation_completeness"]
    w, c = e4["witness"], e4["certificates"]
    n = w["random_contestations"]

    fig, ax = plt.subplots(figsize=(3.5, 1.7))
    modes = [("Certificate bounds\n(Phase-2)", c), ("Witness domination\n(Phase-1)", w)]
    for i, (label, d) in enumerate(modes):
        auto, esc = d["auto_decided"], d["escalated"]
        ax.barh(i, auto, color=BLUE, height=0.52)
        ax.barh(i, esc, left=auto, color=ORANGE, height=0.52,
                edgecolor="white", linewidth=1.6)
        auto_lab = f"{auto} auto-decided ({auto / n * 100:.1f}%)" if auto > 300 else f"{auto}"
        esc_lab = f"{esc} escalated ({esc / n * 100:.1f}%)" if esc > 300 else f"{esc}"
        ax.text(auto / 2, i, auto_lab, ha="center",
                va="center", fontsize=7, color="white", fontweight="bold")
        ax.text(auto + esc / 2, i, esc_lab, ha="center", va="center",
                fontsize=7, color="white", fontweight="bold")
        ax.text(n + 8, i, "0 unsound", va="center", fontsize=7, color=INK2)
    ax.set_yticks([0, 1], [m[0] for m in modes], fontsize=7.2)
    ax.set_xlim(0, n + 78)
    ax.set_xticks([0, 163, 327, 490, 654])
    ax.set_xlabel(f"{n} identical random contestations", fontsize=7.2)
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE),
                       plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
              labels=["auto-decided (sound)", "escalated to human"],
              loc="upper center", bbox_to_anchor=(0.5, 1.32), ncol=2,
              frameon=False, fontsize=7)
    fig.savefig(OUT / "e4_enlargement.pdf", bbox_inches="tight")
    fig.savefig(OUT / "e4_enlargement.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Fig 4: E1 overhead
def fig_overhead():
    e1 = EVAL["E1_overhead"]
    groups = [("Model inference\nonly", e1["model_only_p50_ms"], e1["model_only_p95_ms"]),
              ("Full decision\n+ artifact", e1["full_p50_ms"], e1["full_p95_ms"]),
              ("RegContest overhead\n(non-model)", e1["overhead_p50_ms"], e1["overhead_p95_ms"])]
    fig, ax = plt.subplots(figsize=(3.5, 1.9))
    xs = range(len(groups))
    bw = 0.34
    for i, (label, p50, p95) in enumerate(groups):
        ax.bar(i - bw / 2, p50, width=bw, color=BLUE_250)
        ax.bar(i + bw / 2, p95, width=bw, color=BLUE)
        ax.text(i - bw / 2, p50 + 2, f"{p50:.1f}", ha="center", fontsize=6.8, color=INK2)
        ax.text(i + bw / 2, p95 + 2, f"{p95:.1f}", ha="center", fontsize=6.8, color=INK2)
    ax.axhline(e1["target_overhead_p95_ms"], color=INK2, lw=0.9, ls=(0, (4, 2)))
    ax.text(2.42, e1["target_overhead_p95_ms"] + 2.5, "100 ms p95 overhead budget",
            ha="right", fontsize=6.8, color=INK2)
    ax.set_xticks(list(xs), [g[0] for g in groups], fontsize=7.2)
    ax.set_ylabel("latency (ms)", fontsize=7.2)
    ax.set_ylim(0, 118)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE_250),
                       plt.Rectangle((0, 0), 1, 1, color=BLUE)],
              labels=["p50", "p95"], loc="upper left", frameon=False, fontsize=7,
              handlelength=1.0, handleheight=1.0)
    fig.savefig(OUT / "overhead.pdf", bbox_inches="tight")
    fig.savefig(OUT / "overhead.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_architecture()
    fig_certificates()
    fig_e4()
    fig_overhead()
    print(f"figures written to {OUT}")
