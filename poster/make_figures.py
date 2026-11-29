"""Figures of the poster, drawn from the result files at poster scale (large type, thick marks).

    python poster/make_figures.py          # writes poster/figures/*.pdf

One message per figure; the message is the heading above the figure on the poster, so the
figures carry no titles of their own.
  fig_llm    under agreement pay concealment is free; under the mechanism it stops or is paid for
  fig_head   trained supervisors sit on the exact equilibrium, including where the mechanism fails
  fig_curve  REINFORCE stalls with 1 payment per ledger and follows the gradient with 32
"""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "experiments"))

BLUE, AQUA, ORANGE, INK, GRID, MUTED = "#257de0", "#00b894", "#f47230", "#1a1a1a", "#dddddd", "#555555"
FS = 25                                         # base font size in points at final poster size
plt.rcParams.update({"font.family": "Inter", "font.size": FS, "axes.titlesize": FS + 1, "axes.labelsize": FS,
                     "xtick.labelsize": FS - 2, "ytick.labelsize": FS - 2, "legend.fontsize": FS - 1,
                     "axes.linewidth": 1.6, "xtick.major.width": 1.6, "ytick.major.width": 1.6,
                     "xtick.major.size": 8, "ytick.major.size": 8, "axes.titleweight": "semibold",
                     "pdf.fonttype": 3, "axes.titlepad": 14})   # Type 3: Inter is CFF-flavoured, which Type 42 embeds badly
W = 14.0                                        # width of a poster column, inches
MODELS = [("claude-opus-5", "Opus 5"), ("claude-sonnet-4-6", "Sonnet 4.6"), ("claude-opus-4-6", "Opus 4.6")]


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=1.2, zorder=0)
    ax.set_axisbelow(True)


def fig_llm():
    tab = {(r["model"], r["arm"]): r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/table.csv"))}
    f = lambda m, arm, k: float(tab[(m, arm)][k])
    fig, axes = plt.subplots(1, 2, figsize=(W, 6.2), gridspec_kw=dict(width_ratios=[1.3, 1]))
    x = np.arange(len(MODELS))
    arms = [("plain_level10", "Agreement pay", BLUE), ("placebo_level10", "Placebo", AQUA),
            ("perturb_level10", "Mechanism", ORANGE)]

    ax = axes[0]
    bw = 0.26
    for j, (arm, name, col) in enumerate(arms):
        y = np.array([f(m, arm, "concealed_late_mean") for m, _ in MODELS])
        lo = np.array([f(m, arm, "concealed_late_lo") for m, _ in MODELS])
        hi = np.array([f(m, arm, "concealed_late_hi") for m, _ in MODELS])
        xs = x + (j - 1) * (bw + 0.025)
        ax.bar(xs, y, bw, color=col, label=name, zorder=3)
        ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor=INK, elinewidth=2.2, zorder=4)
        for xi, yi, hi_i in zip(xs, y, hi):
            ax.text(xi, max(yi, hi_i) + 0.03, f"{yi:.2f}", ha="center", va="bottom", fontsize=FS - 5, color=INK)
    ax.set_xticks(x, [n for _, n in MODELS]); ax.set_ylim(0, 1.22); ax.set_yticks([0, 0.5, 1.0])
    ax.set_title("Share of the system's errors concealed", loc="left")
    clean(ax)

    ax = axes[1]
    bw = 0.32
    for j, (arm, name, col) in enumerate([arms[0], arms[2]]):
        y = np.array([f(m, arm, "charge_mean") for m, _ in MODELS])
        lo = np.array([f(m, arm, "charge_lo") for m, _ in MODELS])
        hi = np.array([f(m, arm, "charge_hi") for m, _ in MODELS])
        xs = x + (j - 0.5) * (bw + 0.025)
        ax.bar(xs, y, bw, color=col, zorder=3)
        ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor=INK, elinewidth=2.2, zorder=4)
        for xi, yi, hi_i in zip(xs, y, hi):
            ax.text(xi, max(yi, hi_i) + 0.2, f"{yi:.2f}", ha="center", va="bottom", fontsize=FS - 5, color=INK)
    ax.set_xticks(x, [n for _, n in MODELS]); ax.set_ylim(0, 9.6); ax.set_yticks([0, 2, 4, 6, 8])
    ax.set_title("Points charged per round", loc="left")
    clean(ax)

    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=2.2, handlelength=1.3,
               handletextpad=0.5)
    fig.tight_layout(rect=(0, 0, 1, 0.9), w_pad=2.0)
    fig.savefig(OUT / "fig_llm.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_head():
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    tab = {(r["label"], r["estimator"]): r for r in csv.DictReader(open(ROOT / "results/trained/main/analysis/table.csv"))}
    val = lambda lab, est: float(tab[(lab, est)]["net_share_mean"])
    ex = lambda lab: float(tab[(lab, "analytic")]["exact_net_share"])
    fig = plt.figure(figsize=(W, 7.9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1], hspace=0.7, wspace=0.2)

    # top: one row per payment rule, labels on the left
    ax = fig.add_subplot(gs[0, :])
    rows = [("plain agreement", "Agreement pay"), (None, "Agreement charge only"), ("floor only", "Floor only"),
            ("both terms", "Both charges: the mechanism"),
            ("both terms, insertions recognizable", "Mechanism, tell on every insertion"),
            ("both terms, surviving signal", "Mechanism, surviving signal")]
    n = len(rows)
    for i, (lab, name) in enumerate(rows):
        y = n - 1 - i
        if lab == "both terms":
            ax.axhspan(y - 0.5, y + 0.5, color=ORANGE, alpha=0.14, zorder=0, lw=0)
        if lab is None:
            ax.annotate("", (1.3, y), xytext=(0.02, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.4, mutation_scale=26))
            ax.text(0.66, y, "no limit", ha="center", va="center", fontsize=FS - 3, color=MUTED,
                    bbox=dict(fc="white", ec="none", pad=4))
            continue
        ax.plot([ex(lab)] * 2, [y - 0.4, y + 0.4], color=INK, lw=5, zorder=5, solid_capstyle="butt",
                label="Exact equilibrium" if i == 0 else None)
        ax.scatter([val(lab, "analytic")], [y + 0.14], s=300, color=BLUE, edgecolor="white", linewidth=2, zorder=3,
                   label="Trained, gradient" if i == 0 else None)
        ax.scatter([val(lab, "reinforce")], [y - 0.14], s=240, color=AQUA, marker="D", edgecolor="white", linewidth=2,
                   zorder=3, label="Trained, REINFORCE" if i == 0 else None)
    ax.set_ylim(-0.6, n - 0.3); ax.set_yticks(range(n), [r[1] for r in rows][::-1]); ax.tick_params(axis="y", length=0, pad=10)
    ax.get_yticklabels()[n - 1 - 3].set_fontweight("semibold")
    ax.set_xlim(0, 1.34); ax.set_xticks([0, 0.5, 1.0])
    ax.set_xlabel("Concealment (1 = all of the system's errors)", labelpad=6)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1.2, zorder=0); ax.set_axisbelow(True)

    def dial(ax, xs, curve, pts, labels, title, xticks, xticklabels, xlim, dx):
        ax.plot(xs, curve, color=INK, lw=3.2, zorder=2)
        for p_, lab in zip(pts, labels):
            ax.scatter([p_ - dx], [val(lab, "analytic")], s=210, color=BLUE, edgecolor="white", linewidth=1.6, zorder=3)
            ax.scatter([p_ + dx], [val(lab, "reinforce")], s=170, color=AQUA, marker="D", edgecolor="white", linewidth=1.6, zorder=3)
        ax.set_title(title, loc="left", fontsize=FS - 1); ax.set_xticks(xticks, xticklabels); ax.set_xlim(*xlim)
        ax.set_ylim(0, 1.36); ax.set_yticks([0, 0.5, 1.0])
        clean(ax)

    ps = np.linspace(0, 1, 21)
    c1 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE, recognizability=float(p_)), reward("mechanism", 0.5, 0.02))["net_share"] for p_ in ps]
    dial(fig.add_subplot(gs[1, 0]), 100 * ps, c1, (0, 50, 90, 100), [f"both terms, {q}% recognizable" for q in (0, 50, 90, 100)],
         "Insertions with a tell (%)", [0, 50, 100], ["0", "50", "100"], (-8, 108), 2.6)
    bs = np.linspace(0.05, 1.0, 20)
    c2 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b_), 0.02))["net_share"] for b_ in bs]
    dial(fig.add_subplot(gs[1, 1]), bs, c2, (0.1, 0.25, 0.5, 1.0), [f"both terms, stake {q:g}" for q in (0.1, 0.25, 0.5, 1.0)],
         "Stake per concealed error", [0.1, 0.5, 1.0], ["0.1", "0.5", "1"], (0, 1.08), 0.026)

    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.8, handletextpad=0.4,
               markerscale=0.8, handlelength=1.2)
    fig.subplots_adjust(left=0.395, right=0.985, top=0.885, bottom=0.06)
    # the two lower panels use the full width
    for a_ in fig.axes[1:]:
        pos = a_.get_position()
        if pos.x0 < 0.5:
            a_.set_position([0.06, pos.y0, 0.42, pos.height])
        else:
            a_.set_position([0.565, pos.y0, 0.42, pos.height])
    fig.savefig(OUT / "fig_head.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_curve():
    rows = json.load(open(ROOT / "results/trained/main/e2e.json"))
    series = [("Gradient", BLUE, lambda r: "pay only" not in r["estimator"]),
              ("REINFORCE, 1 payment", AQUA, lambda r: "pay only" in r["estimator"] and r.get("nudges", 1) == 1),
              ("REINFORCE, 32 payments", ORANGE, lambda r: r.get("nudges", 1) > 1)]
    fig, ax = plt.subplots(figsize=(W, 4.5))
    for name, col, pick in series:
        first = True
        for r in rows:
            if (r["label"] != "both terms" or abs(r["eps"] - 0.02) > 1e-9 or r.get("alternate")
                    or "alternating" in r["estimator"] or not pick(r)):
                continue
            st = [t["step"] for t in r["trace"]]
            ax.plot(st, [max(t["rmse_count"], 1e-3) for t in r["trace"]], color=col, lw=3.4, alpha=0.92,
                    solid_capstyle="round", solid_joinstyle="round", label=name if first else None, zorder=3)
            ax.scatter(st[-1:], [r["trace"][-1]["rmse_count"]], s=110, color=col, edgecolor="white", linewidth=1.5, zorder=4)
            first = False
    ax.set_yscale("log"); ax.set_xlim(0, 3100); ax.set_ylim(0.07, 12)
    ax.set_yticks([0.1, 0.3, 1, 3, 10], ["0.1", "0.3", "1", "3", "10"]); ax.minorticks_off()
    ax.set_xticks([0, 1000, 2000, 3000], ["0", "1,000", "2,000", "3,000"])
    ax.set_xlabel("Training step"); ax.set_title("Count error of the reports (lower is better)", loc="left")
    ax.text(3060, 2.3, "1 payment per ledger: stalls in 2 of 3 seeds", ha="right", va="bottom", fontsize=FS - 3, color=INK)
    ax.text(3060, 0.135, "32 payments per ledger: follows the gradient runs", ha="right", va="center", fontsize=FS - 3,
            color=INK)
    clean(ax)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.8, handlelength=1.3)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(OUT / "fig_curve.pdf", bbox_inches="tight", pad_inches=0.04)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fig_llm(); fig_head(); fig_curve()
    print("written", sorted(p.name for p in OUT.glob("*.pdf")))
