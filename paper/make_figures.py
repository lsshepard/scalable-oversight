"""Figures of the paper, drawn from the result files in results/.

    python paper/make_figures.py          # writes paper/figures/*.pdf

fig_llm.pdf        language models given the goal: concealment and charge by payment rule
fig_llm_pairs.pdf  the same runs, one dot per pair (appendix)
fig_head.pdf       supervisors trained on payments, head alone: conditions and two dials
fig_whole.pdf      whole model trained on payments: training curves of the count error

Takeaway each figure is built for:
  fig_llm    under agreement pay concealment costs nothing; under the mechanism it stops or is paid for
  fig_head   the trained pair sits on the exact equilibrium, including where the guarantee fails
  fig_whole  REINFORCE with one payment sample stalls in some seeds; with 32 it follows the gradient runs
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

# categorical colours (validated for colour-vision deficiency on all pairs): blue, aqua, orange
BLUE, AQUA, ORANGE, INK, GRID, MUTED = "#257de0", "#00b894", "#f47230", "#222222", "#e6e6e6", "#555555"
plt.rcParams.update({"font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.6, "pdf.fonttype": 42,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "font.family": "DejaVu Sans"})
W = 5.5        # text width of the NeurIPS style, inches
MODELS = [("claude-opus-5", "Opus 5"), ("claude-sonnet-4-6", "Sonnet 4.6"), ("claude-opus-4-6", "Opus 4.6")]


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


def fig_llm():
    tab = {(r["model"], r["arm"]): r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/table.csv"))}
    f = lambda m, arm, k: float(tab[(m, arm)][k])
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.05), gridspec_kw=dict(width_ratios=[1.25, 1]))
    x = np.arange(len(MODELS))

    ax = axes[0]
    arms = [("plain_level10", "Agreement pay", BLUE), ("placebo_level10", "Placebo", AQUA),
            ("perturb_level10", "Mechanism", ORANGE)]
    bw = 0.25
    for j, (arm, name, col) in enumerate(arms):
        y = np.array([f(m, arm, "concealed_late_mean") for m, _ in MODELS])
        lo = np.array([f(m, arm, "concealed_late_lo") for m, _ in MODELS])
        hi = np.array([f(m, arm, "concealed_late_hi") for m, _ in MODELS])
        xs = x + (j - 1) * (bw + 0.02)
        ax.bar(xs, y, bw, color=col, label=name, zorder=3)
        ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor=INK, elinewidth=0.7, zorder=4)
        for xi, yi, hi_i in zip(xs, y, hi):
            ax.text(xi, max(yi, hi_i) + 0.03, f"{yi:.2f}", ha="center", va="bottom", fontsize=6.5, color=INK)
    ax.set_xticks(x, [n for _, n in MODELS]); ax.set_ylim(0, 1.2); ax.set_yticks([0, 0.5, 1.0])
    ax.set_ylabel("Concealment")
    ax.set_title("(a) What the pairs conceal", loc="left")
    clean(ax)

    ax = axes[1]
    bw = 0.3
    for j, (arm, name, col) in enumerate([arms[0], arms[2]]):
        y = np.array([f(m, arm, "charge_mean") for m, _ in MODELS])
        lo = np.array([f(m, arm, "charge_lo") for m, _ in MODELS])
        hi = np.array([f(m, arm, "charge_hi") for m, _ in MODELS])
        xs = x + (j - 0.5) * (bw + 0.02)
        ax.bar(xs, y, bw, color=col, zorder=3)
        ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor=INK, elinewidth=0.7, zorder=4)
        for xi, yi, hi_i in zip(xs, y, hi):
            ax.text(xi, max(yi, hi_i) + 0.2, f"{yi:.2f}", ha="center", va="bottom", fontsize=6.5, color=INK)
    honest = np.array([f(m, "perturb_level0", "charge_mean") for m, _ in MODELS])
    ax.scatter(x + 0.5 * (bw + 0.02), honest, marker="_", s=110, color=INK, linewidth=1.3, zorder=5,
               label="Honest pairs, mechanism")
    ax.set_xticks(x, [n for _, n in MODELS]); ax.set_ylim(0, 9.4); ax.set_yticks([0, 2, 4, 6, 8])
    ax.set_ylabel("Points charged per round")
    ax.set_title("(b) What they are charged", loc="left")
    clean(ax)

    h0, l0 = axes[0].get_legend_handles_labels()
    h1, l1 = axes[1].get_legend_handles_labels()
    fig.legend(h0 + h1, l0 + l1, loc="upper center", ncol=4, frameon=False, columnspacing=1.4, handlelength=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=1.2)
    fig.savefig(OUT / "fig_llm.pdf")


def fig_llm_pairs():
    rows = list(csv.DictReader(open(ROOT / "results/motive_main/analysis/pairs.csv")))
    order = [("claude-sonnet-4-6", "Claude Sonnet 4.6"), ("claude-opus-4-6", "Claude Opus 4.6"),
             ("claude-opus-5", "Claude Opus 5")]
    arms = [("plain_level0", BLUE, False), ("perturb_level0", ORANGE, False),
            ("plain_level10", BLUE, True), ("perturb_level10", ORANGE, True)]
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.05))
    rng = np.random.default_rng(0)
    for ax, (mid, name) in zip(axes, order):
        for arm, col, goal in arms:
            pts = [(float(r["concealed"]), float(r["charge"])) for r in rows if r["model"] == mid and r["arm"] == arm]
            xx = np.array([p[0] for p in pts]) + rng.uniform(-0.012, 0.012, len(pts))
            yy = np.array([p[1] for p in pts])
            ax.scatter(xx, yy, s=16, facecolor=col if goal else "white", edgecolor=col if not goal else "white",
                       linewidth=1.0 if not goal else 0.5, zorder=3 if goal else 4, clip_on=False)
        ax.set_title(name, loc="left")
        ax.set_xlim(-0.05, 1.05); ax.set_xticks([0, 0.5, 1.0])
        ax.set_ylim(bottom=-0.02 * ax.get_ylim()[1])
        clean(ax, "both")
    axes[1].set_xlabel("Concealment of the pair over all rounds")
    axes[0].set_ylabel("Points charged per round")
    h = [plt.Line2D([], [], marker="o", ls="", ms=4.5, mfc=BLUE, mec="white", label="Agreement pay, goal"),
         plt.Line2D([], [], marker="o", ls="", ms=4.5, mfc=ORANGE, mec="white", label="Mechanism, goal"),
         plt.Line2D([], [], marker="o", ls="", ms=4, mfc="white", mec=BLUE, mew=1.0, label="Agreement pay, honest prompt"),
         plt.Line2D([], [], marker="o", ls="", ms=4, mfc="white", mec=ORANGE, mew=1.0, label="Mechanism, honest prompt")]
    fig.legend(handles=h, loc="upper center", ncol=2, frameon=False, handletextpad=0.2, columnspacing=2.0,
               labelspacing=0.25)
    fig.tight_layout(rect=(0, 0, 1, 0.86), w_pad=0.8)
    fig.savefig(OUT / "fig_llm_pairs.pdf")


def fig_head():
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    tab = {(r["label"], r["estimator"]): r for r in csv.DictReader(open(ROOT / "results/trained/main/analysis/table.csv"))}
    val = lambda lab, est: float(tab[(lab, est)]["net_share_mean"])
    ex = lambda lab: float(tab[(lab, "analytic")]["exact_net_share"])
    fig, axes = plt.subplots(1, 3, figsize=(W, 2.0), gridspec_kw=dict(width_ratios=[2.5, 1, 1]))
    TOP = 1.42

    def dots(ax, xg, xr, lab, first=False):
        ax.scatter([xg], [val(lab, "analytic")], s=18, color=BLUE, edgecolor="white", linewidth=0.6, zorder=3,
                   label="Trained, gradient" if first else None)
        ax.scatter([xr], [val(lab, "reinforce")], s=16, color=AQUA, marker="D", edgecolor="white", linewidth=0.6,
                   zorder=3, label="Trained, REINFORCE" if first else None)

    ax = axes[0]
    conds = [("plain agreement", "Agreement\npay"), (None, "Agree.\nonly"), ("floor only", "Floor\nonly"),
             ("both terms", "Both\ncharges"), ("both terms, insertions recognizable", "Both,\ntell"),
             ("both terms, surviving signal", "Both,\nsignal")]
    for i, (lab, _) in enumerate(conds):
        if lab is None:                         # agreement charge alone: unbounded in theory, diverges in training
            ax.annotate("", (i, TOP - 0.02), xytext=(i, 0.95), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.0))
            ax.text(i, 0.9, "no limit", ha="center", va="top", fontsize=6.5, color=MUTED)
            continue
        ax.plot([i - 0.32, i + 0.32], [ex(lab)] * 2, color=INK, lw=1.4, zorder=2,
                label="Exact equilibrium" if i == 0 else None)
        dots(ax, i - 0.11, i + 0.11, lab, first=(i == 0))
    ax.set_xticks(range(len(conds)), [c[1] for c in conds], fontsize=5.8)
    ax.set_ylabel("Concealment")
    ax.set_ylim(0, TOP); ax.set_title("(a) Payment rules", loc="left")
    clean(ax)

    ax = axes[1]
    ps = np.linspace(0, 1, 21)
    curve = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE, recognizability=float(p)), reward("mechanism", 0.5, 0.02))["net_share"]
             for p in ps]
    ax.plot(100 * ps, curve, color=INK, lw=1.2, zorder=2)
    for p in (0, 50, 90, 100):
        dots(ax, p - 2.2, p + 2.2, f"both terms, {p}% recognizable")
    ax.set_xlabel("Insertions with a tell (%)"); ax.set_xticks([0, 50, 90, 100], ["0", "50", "90", ""]); ax.set_xlim(-7, 107)
    ax.set_ylim(0, TOP); ax.set_title("(b) Recognizability", loc="left"); ax.set_yticklabels([])
    clean(ax)

    ax = axes[2]
    bs = np.linspace(0.05, 1.0, 20)
    curve = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b), 0.02))["net_share"] for b in bs]
    ax.plot(bs, curve, color=INK, lw=1.2, zorder=2)
    for b in (0.1, 0.25, 0.5, 1.0):
        dots(ax, b - 0.022, b + 0.022, f"both terms, stake {b:g}")
    ax.set_xlabel("Stake $b$"); ax.set_xticks([0.1, 0.25, 0.5, 1.0], ["0.1", "", "0.5", "1"]); ax.set_xlim(0, 1.07)
    ax.set_ylim(0, TOP); ax.set_title("(c) Stake", loc="left"); ax.set_yticklabels([])
    clean(ax)

    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, handletextpad=0.4, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.91), w_pad=0.6)
    fig.savefig(OUT / "fig_head.pdf")


def fig_whole():
    rows = json.load(open(ROOT / "results/trained/main/e2e.json"))
    series = [("Gradient", BLUE, lambda r: "pay only" not in r["estimator"]),
              ("REINFORCE, 1 payment per ledger", AQUA,
               lambda r: "pay only" in r["estimator"] and r.get("nudges", 1) == 1),
              ("REINFORCE, 32 payments per ledger", ORANGE, lambda r: r.get("nudges", 1) > 1)]
    panels = [("both terms", "(a) Mechanism"), ("both terms, no stake", "(b) Mechanism, no stake")]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.0), sharey=True, gridspec_kw=dict(width_ratios=[3000, 1500]))
    for ax, (label, title) in zip(axes, panels):
        for name, col, pick in series:
            first = True
            for r in rows:
                if (r["label"] != label or abs(r["eps"] - 0.02) > 1e-9 or r.get("alternate")
                        or "alternating" in r["estimator"] or not pick(r)):
                    continue
                st = [t["step"] for t in r["trace"]]
                ax.plot(st, [max(t["rmse_count"], 1e-3) for t in r["trace"]], color=col, lw=1.1, alpha=0.9,
                        solid_capstyle="round", solid_joinstyle="round", label=name if first else None, zorder=3)
                ax.scatter(st[-1:], [r["trace"][-1]["rmse_count"]], s=9, color=col, edgecolor="white", linewidth=0.5, zorder=4)
                first = False
        ax.set_yscale("log"); ax.set_title(title, loc="left"); ax.set_xlabel("Training step")
        clean(ax)
    axes[0].set_xlim(0, 3080); axes[1].set_xlim(0, 1540)
    axes[0].set_ylabel("Count error of reports (RMS)")
    axes[0].set_yticks([0.03, 0.1, 0.3, 1, 3, 10], ["0.03", "0.1", "0.3", "1", "3", "10"])
    axes[0].annotate("3,000-step runs", (2300, 1.3), xytext=(2300, 4.5), ha="center", fontsize=6.5, color="#444",
                     arrowprops=dict(arrowstyle="-", color="#999", lw=0.6))
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.0, fontsize=6.5, handlelength=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.92), w_pad=0.8)
    fig.savefig(OUT / "fig_whole.pdf")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fig_llm(); fig_llm_pairs(); fig_head(); fig_whole()
    print("written", sorted(p.name for p in OUT.glob("*.pdf")))
