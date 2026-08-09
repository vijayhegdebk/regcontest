# Generates the four figures referenced by the Phase-1 LaTeX report
# (RegContest-Phase1/phase1-report/overleaf/): system_architecture.png,
# use_case_diagram.png, workflow_diagram.png, results_graph.png.
# Numbers are the Phase-1 measured results (as in RegContest_Phase1_Report.docx).
#
# Run: regcontest-vertical-slice/.venv/Scripts/python.exe scripts/build_phase1_report_figures.py

import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "RegContest-Phase1", "phase1-report", "overleaf")
os.makedirs(OUT, exist_ok=True)

INK, INK2, MUTED, GRID, AXIS, BLUE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#2a78d6"
CARD, NAVY, AMBERBG = "#f4f6fb", "#0F2447", "#fdf3e3"


def style_axes(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.set_facecolor("white")


def box(ax, x, y, w, h, text, fc=CARD, ec=NAVY, fs=8.3, bold=False):
    ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, fontweight="bold" if bold else "normal")


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=INK2, lw=1.1))


# 1 — system architecture (Phase-1: witness-based) ---------------------------
fig, ax = plt.subplots(figsize=(7.6, 4.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")
ax.text(1, 59, "DECISION TIME (model may be called)", fontsize=8.5, color=INK2, fontweight="bold")
box(ax, 1, 46, 13, 9, "Loan\napplication")
box(ax, 18, 46, 15, 9, "Intake +\nfeature derivation\n(FOIR)")
box(ax, 37, 46, 14, 9, "Policy engine\n(hard FOIR clause)")
box(ax, 55, 46, 15, 9, "Monotone model\n(XGBoost,\nconstrained)")
box(ax, 74, 46, 13, 9, "Decision rule\n(cutoffs)")
arrow(ax, 14, 50.5, 18, 50.5); arrow(ax, 33, 50.5, 37, 50.5); arrow(ax, 51, 50.5, 55, 50.5); arrow(ax, 70, 50.5, 74, 50.5)
box(ax, 18, 30, 20, 9, "Causal derivation tree\n+ completeness gate")
box(ax, 41, 30, 21, 9, "Counterfactual witnesses\n(minimal, monotone)")
box(ax, 65, 30, 22, 9, "Evidence mapper +\nRBI §6 gate + appeal path")
arrow(ax, 80.5, 46, 60, 39.5)
box(ax, 30, 15, 40, 9, "Artifact Assembler — Ed25519 signature\n→ signed contestability artifact v0.1", fc=AMBERBG, bold=True)
arrow(ax, 28, 30, 40, 24); arrow(ax, 51.5, 30, 50, 24); arrow(ax, 76, 30, 60, 24)
ax.text(1, 10.5, "CONTEST TIME (no model access)", fontsize=8.5, color=INK2, fontweight="bold")
box(ax, 1, 1, 22, 7.5, "Customer contestation\n(proposed changes)")
box(ax, 27, 1, 30, 7.5, "Re-decisioning runtime — region test,\nclause re-check, witness domination", fc="#e8f0fc", bold=True)
box(ax, 61, 1, 17, 7.5, "Re-decision\n(no model call)")
box(ax, 81, 1, 17, 7.5, "Escalate to\nhuman review")
arrow(ax, 23, 4.75, 27, 4.75); arrow(ax, 50, 15, 42, 8.5); arrow(ax, 57, 4.75, 61, 4.75); arrow(ax, 57, 3.4, 81, 3.4)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "system_architecture.png"), dpi=200, facecolor="white"); plt.close(fig)

# 2 — use case diagram --------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.0, 4.6))
ax.set_xlim(0, 100); ax.set_ylim(0, 70); ax.axis("off")
ax.add_patch(plt.Rectangle((25, 2), 50, 66, facecolor="white", edgecolor=NAVY, linewidth=1.2))
ax.text(50, 64.5, "RegContest", ha="center", fontsize=10, color=NAVY, fontweight="bold")


def actor(x, y, label):
    ax.plot(x, y + 6, "o", ms=8, mfc="white", mec=INK)
    ax.plot([x, x], [y + 5, y + 1.5], color=INK, lw=1.2)
    ax.plot([x - 2.5, x + 2.5], [y + 4, y + 4], color=INK, lw=1.2)
    ax.plot([x, x - 2], [y + 1.5, y - 1.5], color=INK, lw=1.2)
    ax.plot([x, x + 2], [y + 1.5, y - 1.5], color=INK, lw=1.2)
    ax.text(x, y - 5, label, ha="center", fontsize=8.5, color=INK)


def usecase(x, y, label):
    e = matplotlib.patches.Ellipse((x, y), 34, 8.6, facecolor=CARD, edgecolor=NAVY, lw=1.0)
    ax.add_patch(e)
    ax.text(x, y, label, ha="center", va="center", fontsize=8, color=INK)


actor(9, 50, "Applicant")
actor(9, 12, "Bank reviewer")
actor(91, 32, "Auditor /\nRegulator")
uy = [58, 47, 36, 25, 14, 6]
usecase(50, uy[0], "Submit loan application")
usecase(50, uy[1], "Receive decision + signed artifact")
usecase(50, uy[2], "Contest decision (propose changes)")
usecase(50, uy[3], "Receive instant re-decision (no model)")
usecase(50, uy[4], "Handle escalated contestation")
usecase(50, uy[5], "Verify artifact integrity / §6 coverage")
for y in uy[:4]:
    ax.plot([13, 33], [53, y], color=MUTED, lw=0.9)
ax.plot([13, 33], [14, uy[4]], color=MUTED, lw=0.9)
ax.plot([87, 67], [34, uy[5]], color=MUTED, lw=0.9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "use_case_diagram.png"), dpi=200, facecolor="white"); plt.close(fig)

# 3 — workflow (re-decisioning runtime, Algorithm 6) --------------------------
fig, ax = plt.subplots(figsize=(7.4, 4.0))
ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")
box(ax, 2, 44, 20, 9, "verify(A) signature\n+ schema", bold=True)
box(ax, 27, 44, 22, 9, "Region test:\nonly monotone features,\napproval direction?")
box(ax, 54, 44, 20, 9, "Re-check hard clauses\nanalytically (FOIR)")
box(ax, 79, 44, 19, 9, "Witness test:\nx' dominates a\nverified witness?")
arrow(ax, 22, 48.5, 27, 48.5); arrow(ax, 49, 48.5, 54, 48.5); arrow(ax, 74, 48.5, 79, 48.5)
box(ax, 27, 22, 22, 8, "ESCALATE\n(outside region)", fc="#fbeaea")
box(ax, 54, 22, 20, 8, "REJECTED\n(clause still breached)", fc="#fbeaea")
box(ax, 79, 22, 19, 8, "APPROVED\n(sound, no model)", fc="#e9f5ef")
box(ax, 54, 4, 20, 8, "ESCALATE\n(no witness dominated)", fc="#fbeaea")
arrow(ax, 38, 44, 38, 30)
arrow(ax, 64, 44, 64, 30)
arrow(ax, 88.5, 44, 88.5, 30)
arrow(ax, 88.5, 22, 66, 12)
ax.text(39.5, 37, "no", fontsize=8, color=INK2)
ax.text(65.5, 37, "violated", fontsize=8, color=INK2)
ax.text(90, 37, "yes", fontsize=8, color=INK2)
ax.text(80, 15, "no", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "workflow_diagram.png"), dpi=200, facecolor="white"); plt.close(fig)

# 4 — results graph (E1 latency vs budget) ------------------------------------
fig, ax = plt.subplots(figsize=(6.0, 3.2))
labels = ["Model inference\nonly", "Full decision\n+ artifact", "RegContest overhead\n(non-model)"]
p50 = [0.929, 20.306, 19.377]
p95 = [1.563, 81.358, 79.795]
x = range(3); w = 0.36
b1 = ax.bar([i - w / 2 for i in x], p50, w, label="p50", color="#86b6ef", zorder=3)
b2 = ax.bar([i + w / 2 for i in x], p95, w, label="p95", color=BLUE, zorder=3)
for bars in (b1, b2):
    for b in bars:
        v = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:g}", ha="center", fontsize=8, color=INK)
ax.axhline(100, color="#d03b3b", lw=1.2, ls="--", zorder=2)
ax.text(2.35, 102, "overhead budget: 100 ms (p95)", fontsize=8, color="#d03b3b", ha="right")
ax.set_xticks(list(x)); ax.set_xticklabels(labels, fontsize=8.5)
ax.set_ylim(0, 118); ax.set_ylabel("latency (ms)", fontsize=9, color=INK2)
ax.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
ax.legend(fontsize=8.5, frameon=False, loc="upper left")
style_axes(ax)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "results_graph.png"), dpi=200, facecolor="white"); plt.close(fig)

# logo ------------------------------------------------------------------------
shutil.copy(os.path.join(ROOT, "presentations", "esa", "pes_logo.png"), os.path.join(OUT, "pes_logo.png"))
print("FIGURES + LOGO ->", OUT)
