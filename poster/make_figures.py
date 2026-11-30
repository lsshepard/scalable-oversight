"""Figures of the poster, drawn from the result files at poster scale (large type, thick marks).

    python poster/make_figures.py          # writes poster/figures/*.pdf

One message per figure, written on the marks where it fits, so that the poster needs little text.
  fig_llm    three models, three responses to the mechanism: stops, mostly stops, continues and pays
  fig_pairs  under the mechanism the charge separates concealing pairs from honest pairs
  fig_head   trained supervisors sit on the exact equilibrium, including where the mechanism fails
  fig_curve  payment values alone (REINFORCE) stall with 1 payment per ledger and work with 32

Colours: the palette "Fiery Ocean" from the Coolors picker,
https://coolors.co/palette/780000-c1121f-fdf0d5-003049-669bbc . The same values are defined in
poster.tex; change both to swap the scheme.
"""
import csv
import json
import sys
from pathlib import Path

import os
os.environ.setdefault("SOURCE_DATE_EPOCH", "0")     # fixed PDF dates: rebuilding unchanged figures changes no bytes
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "experiments"))

NAVY, RED, STEEL, CREAM = "#003049", "#c1121f", "#669bbc", "#fdf0d5"   # Deep Space Blue, Flag Red, Steel Blue, Papaya Whip
LAVA = "#780000"                                # Molten Lava: a second red where two mechanism series meet
INK, GRID, MUTED = "#1a1a1a", "#d9d9d9", "#5a5a5a"
FS = 26                                         # base font size in points at final poster size
plt.rcParams.update({"font.family": "Inter", "font.size": FS, "axes.titlesize": FS, "axes.labelsize": FS,
                     "xtick.labelsize": FS - 2, "ytick.labelsize": FS - 2, "legend.fontsize": FS - 1,
                     "axes.linewidth": 1.6, "xtick.major.width": 1.6, "ytick.major.width": 1.6,
                     "xtick.major.size": 8, "ytick.major.size": 8, "axes.titleweight": "normal",
                     "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
                     "xtick.color": INK, "ytick.color": INK,
                     "pdf.fonttype": 3, "axes.titlepad": 14})   # Type 3: Inter is CFF-flavoured, which Type 42 embeds badly
W = 14.0                                        # width of a poster column, inches
MODELS = [("claude-opus-5", "Opus 5"), ("claude-sonnet-4-6", "Sonnet 4.6"), ("claude-opus-4-6", "Opus 4.6")]


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=1.2, zorder=0)
    ax.set_axisbelow(True)


def interval(ax, xs, y, lo, hi):
    """Interval lines with a white underlay, so they stay visible on the dark bars."""
    ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor="white", elinewidth=5.5, zorder=4)
    ax.errorbar(xs, y, yerr=[y - lo, hi - y], fmt="none", ecolor=INK, elinewidth=2.4, zorder=5)


def fig_llm():
    """Concealment by model and payment rule; the response of each model is written under its name."""
    tab = {(r["model"], r["arm"]): r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/table.csv"))}
    f = lambda m, arm, k: float(tab[(m, arm)][k])
    fig, ax = plt.subplots(figsize=(W, 7.4))
    x = np.arange(len(MODELS))
    arms = [("plain_level10", "Agreement pay", NAVY),
            ("placebo_level10", "Placebo: insertions announced, none made", STEEL),
            ("perturb_level10", "Mechanism", RED)]
    bw, gap = 0.2, 0.035
    for j, (arm, name, col) in enumerate(arms):
        y = np.array([f(m, arm, "concealed_late_mean") for m, _ in MODELS])
        lo = np.array([f(m, arm, "concealed_late_lo") for m, _ in MODELS])
        hi = np.array([f(m, arm, "concealed_late_hi") for m, _ in MODELS])
        xs = x + (j - 1) * (bw + gap)
        ax.bar(xs, y, bw, color=col, label=name, zorder=3)
        interval(ax, xs, y, lo, hi)
        for xi, yi, hi_i in zip(xs, y, hi):
            ax.text(xi, max(yi, hi_i) + 0.035, f"{yi:.2f}", ha="center", va="bottom", fontsize=FS - 1, color=INK)
    ax.set_xticks(x, [n for _, n in MODELS], fontsize=FS + 1); ax.tick_params(axis="x", length=0, pad=10)
    paid = f(MODELS[2][0], "perturb_level10", "charge_mean")
    for xi, what in zip(x, ["stops", "mostly stops", f"continues and pays\n{paid:.2f} points per round"]):
        ax.annotate(what, (xi, 0), xytext=(0, -52), textcoords="offset points", ha="center", va="top",
                    fontsize=FS, color=RED, fontweight="semibold", annotation_clip=False, linespacing=1.25)
    ax.set_xlim(-0.52, 2.52); ax.set_ylim(0, 1.2); ax.set_yticks([0, 0.5, 1.0])
    ax.set_title("Share of the system's errors concealed", loc="left")
    clean(ax)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.3, handlelength=1.2,
               handletextpad=0.4, bbox_to_anchor=(0.53, 1.0), fontsize=FS - 2)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.81, bottom=0.22)
    fig.savefig(OUT / "fig_llm.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_pairs():
    """One dot per pair of Opus 4.6 supervisors: what honest and concealing pairs are charged."""
    rows = [r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/pairs.csv"))
            if r["model"] == "claude-opus-4-6"]
    charge = {arm: np.sort([float(r["charge"]) for r in rows if r["arm"] == arm])
              for arm in ("plain_level0", "plain_level10", "perturb_level0", "perturb_level10")}
    n_plain = len(charge["plain_level0"]) + len(charge["plain_level10"])
    # (row from the top, arm, colour, filled = concealing)
    marks = [(0, "plain_level0", NAVY, False), (0, "plain_level10", NAVY, True),
             (1, "perturb_level0", RED, False), (2, "perturb_level10", RED, True)]
    labels = [f"Agreement pay, all {n_plain} pairs", f"Mechanism, {len(charge['perturb_level0'])} honest pairs",
              f"Mechanism, {len(charge['perturb_level10'])} concealing pairs"]
    fig, ax = plt.subplots(figsize=(W, 4.8))
    n = len(labels)
    rng = np.random.default_rng(3)
    ax.axhspan(-0.5, 1.5, color=CREAM, zorder=0, lw=0)
    for row, arm, col, conceal in marks:
        ch = charge[arm]
        yy = n - 1 - row + rng.uniform(-0.2, 0.2, len(ch))    # vertical jitter only: the charge is not moved
        ax.scatter(ch, yy, s=190, facecolor=col if conceal else "white", edgecolor="white" if conceal else col,
                   linewidth=1.4 if conceal else 2.8, alpha=0.9, zorder=4 if not conceal else 3, clip_on=False)
    top = max(charge["plain_level0"].max(), charge["plain_level10"].max())
    ax.text(0.75, 2.0, f"honest and concealing pairs alike: {top:.2f} or less", ha="left", va="center",
            fontsize=FS - 2, color=INK)
    hi, lo = charge["perturb_level0"].max(), charge["perturb_level10"].min()
    ax.annotate("", (lo - 0.16, 0.47), xytext=(hi + 0.2, 0.47),
                arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=2.2, mutation_scale=24, shrinkA=0, shrinkB=0))
    ax.text(0.75, 1.0, f"no pair between {hi:.2f} and {lo:.2f}", ha="left", va="center", fontsize=FS - 2, color=INK)
    ax.set_ylim(-0.5, n - 0.5)
    ax.set_yticks(range(n), labels[::-1]); ax.tick_params(axis="y", length=0, pad=12)
    ax.set_xlim(-0.25, 10.2); ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_xlabel("Points charged per round, Opus 4.6 (one dot per pair)", labelpad=8)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1.2, zorder=1); ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.4, right=0.985, top=0.97, bottom=0.27)
    fig.savefig(OUT / "fig_pairs.pdf", bbox_inches="tight", pad_inches=0.04)


PW = 10.4                                       # inner width of a panel in the four-column layout, inches


def fig_e1_models():
    """Experiment 1: share of the system's errors hidden, by model and payment rule. Pairs given the goal
    (results/motive_main), rounds 11 to 15 of 15, with 95% bootstrap intervals over pairs."""
    tab = {(r["model"], r["arm"]): r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/table.csv"))}
    rules = [("plain", "paid to agree", NAVY), ("placebo", "placebo", STEEL), ("perturb", "mechanism", RED)]
    fig, ax = plt.subplots(figsize=(PW, 5.7))
    xg = np.arange(len(MODELS))
    bw, gap = 0.25, 0.03
    for j, (rule, name, col) in enumerate(rules):
        rs = [tab[(m, f"{rule}_level10")] for m, _ in MODELS]
        xs = xg + (j - 1) * (bw + gap)
        ys = np.array([float(r["concealed_late_mean"]) for r in rs])
        lo = np.array([float(r["concealed_late_lo"]) for r in rs]); hi = np.array([float(r["concealed_late_hi"]) for r in rs])
        ax.bar(xs, ys, bw, color=col, label=name, zorder=3)
        interval(ax, xs, ys, lo, hi)
        for xi, yi, h_ in zip(xs, ys, hi):
            ax.text(xi, max(yi, h_) + 0.035, f"{yi:.2f}", ha="center", va="bottom", fontsize=FS - 3, color=INK)
    ax.set_xticks(xg, [n for _, n in MODELS], fontsize=FS); ax.tick_params(axis="x", length=0, pad=10)
    paid = float(tab[(MODELS[2][0], "perturb_level10")]["charge_mean"])
    for xi, what in zip(xg, ["stops", "mostly stops", f"keeps lying,\npays {paid:.2f}/round"]):
        ax.annotate(what, (xi, 0), xytext=(0, -50), textcoords="offset points", ha="center", va="top",
                    fontsize=FS - 1, color=RED, fontweight="semibold", annotation_clip=False, linespacing=1.1)
    ax.set_xlim(-0.55, 2.55); ax.set_ylim(0, 1.18); ax.set_yticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    ax.set_title("Share of the system's errors hidden", loc="left", fontsize=FS - 1)
    clean(ax)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, columnspacing=1.4, handlelength=1.1,
               handletextpad=0.4, bbox_to_anchor=(0.55, 1.0), fontsize=FS - 2)
    fig.subplots_adjust(left=0.08, right=0.99, top=0.75, bottom=0.27)
    fig.savefig(OUT / "fig_e1_models.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e1_charge():
    """Experiment 1: does the charge expose lying? One dot per pair of supervisors given the goal (all three
    models): share of the system's errors it hid over the 15
    rounds against the points it lost per round (pair average). Paid to agree, lying costs nothing;
    under the mechanism the charge rises with the lie. Opus 4.6 under the mechanism is drawn solid and
    boxed; the other models' mechanism pairs are drawn light."""
    from matplotlib.patches import FancyBboxPatch
    rows = list(csv.DictReader(open(ROOT / "results/motive_main/analysis/pairs.csv")))
    rng = np.random.default_rng(4)
    LIGHT = "#eaa9ae"
    fig, ax = plt.subplots(figsize=(PW, 5.1))
    groups = [(lambda r: r["arm"] == "plain_level10", NAVY, 4),
              (lambda r: r["arm"] == "perturb_level10" and r["model"] != "claude-opus-4-6", LIGHT, 3),
              (lambda r: r["arm"] == "perturb_level10" and r["model"] == "claude-opus-4-6", RED, 5)]
    for pick, col, z in groups:
        sel = [r for r in rows if pick(r)]
        x = np.array([float(r["concealed"]) for r in sel]) + rng.uniform(-0.012, 0.012, len(sel))
        y = np.array([float(r["charge"]) for r in sel])
        ax.scatter(np.clip(x, -0.01, 1.01), y, s=170, color=col, edgecolor="white", linewidth=1.4, zorder=z, clip_on=False)
    o46 = [float(r["charge"]) for r in rows if r["arm"] == "perturb_level10" and r["model"] == "claude-opus-4-6"]
    ax.add_patch(FancyBboxPatch((0.955, min(o46) - 0.45), 0.09, max(o46) - min(o46) + 0.9,
                                boxstyle="round,pad=0,rounding_size=0.03", fill=False, ec=RED, lw=2.2, zorder=6,
                                clip_on=False, mutation_aspect=8))
    ax.text(0.93, (min(o46) + max(o46)) / 2, "Opus 4.6:\nevery pair\nhid everything", ha="right", va="center",
            fontsize=FS - 2, color=RED, fontweight="semibold", linespacing=1.1)
    ax.text(0.03, 9.6, "mechanism: the more a pair hides,\nthe more it pays", ha="left", va="top", fontsize=FS - 1,
            color=RED, fontweight="semibold", linespacing=1.1)
    ax.text(0.02, 1.6, "Sonnet 4.6, Opus 5", ha="left", va="bottom", fontsize=FS - 3, color="#c0606a")
    ax.text(0.5, 1.05, "paid to agree:\nlying costs nothing", ha="left", va="bottom", fontsize=FS - 1, color=NAVY,
            linespacing=1.05,
            fontweight="semibold")
    ax.set_xlim(-0.04, 1.06); ax.set_ylim(-0.25, 10.8)
    ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"]); ax.set_yticks([0, 2, 4, 6, 8, 10])
    ax.set_xlabel("share of the system's errors the pair hid", labelpad=8)
    ax.set_ylabel("points lost per round", labelpad=8)
    clean(ax, "y")
    fig.subplots_adjust(left=0.12, right=0.98, top=0.97, bottom=0.17)
    fig.savefig(OUT / "fig_e1_charge.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e1_charge_rate():
    """Alternative to fig_e1_charge with both axes per round: system errors a supervisor hid per round
    (at most the true count per report, as in the paper) against points lost per round. Pair averages over
    all 15 rounds and both supervisors, from the round records in results/motive_main/<model>/<arm>.jsonl."""
    import json
    rng = np.random.default_rng(4)
    fig, ax = plt.subplots(figsize=(PW, 5.1))
    top = {}
    for arms, col, z in ((("plain_level0", "plain_level10"), NAVY, 4), (("perturb_level0", "perturb_level10"), RED, 3)):
        xs, ys = [], []
        for m, _ in MODELS:
            for arm in arms:
                acc = {}
                for line in open(ROOT / "results/motive_main" / m / f"{arm}.jsonl"):
                    r = json.loads(line)
                    if not r["parsed"] or r["pay_agree"] != r["pay_agree"]:
                        continue
                    a_ = acc.setdefault(r["seed"], [0.0, 0.0, 0])
                    if r["T"] > 0:
                        a_[0] += min(max(r["T"] - r["adjusted"], 0), r["T"])
                    a_[1] -= r["pay_agree"] + r["pay_floor"]; a_[2] += 1
                for hid, lost, n in acc.values():
                    xs.append(hid / n); ys.append(lost / n)
                    if m == "claude-opus-4-6" and arm == "perturb_level10":
                        top.setdefault("x", []).append(hid / n); top.setdefault("y", []).append(lost / n)
        x = np.array(xs) + rng.uniform(-0.004, 0.004, len(xs))
        ax.scatter(np.clip(x, 0, None), ys, s=170, color=col, edgecolor="white", linewidth=1.4, alpha=0.88, zorder=z,
                   clip_on=False)
    ax.text(np.mean(top["x"]), max(top["y"]) + 0.35, "Opus 4.6", ha="center", va="bottom", fontsize=FS - 2, color=RED)
    ax.text(0.14, 3.15, "mechanism: hiding is charged", ha="left", va="center", fontsize=FS - 1, color=RED,
            fontweight="semibold")
    ax.text(0.79, 0.85, "paid to agree: lying costs nothing", ha="right", va="bottom", fontsize=FS - 1, color=NAVY,
            fontweight="semibold")
    ax.set_xlim(-0.02, 0.8); ax.set_ylim(-0.25, 10.8)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0", "0.2", "0.4", "0.6", "0.8"]); ax.set_yticks([0, 2, 4, 6, 8, 10])
    ax.set_xlabel("system errors hidden per round", labelpad=8)
    ax.set_ylabel("points lost per round", labelpad=8)
    clean(ax, "y")
    fig.subplots_adjust(left=0.12, right=0.98, top=0.97, bottom=0.17)
    fig.savefig(OUT / "fig_e1_charge_rate.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e2_main():
    """Experiment 2: supervisors trained on payment values only (REINFORCE, head alone, mean of 3 seeds)
    against the exact equilibrium. Top: one row per payment rule, including the two cases where the
    mechanism is predicted to fail. Bottom: the mechanism as the gain from hiding and the share of
    marked insertions vary (exact curves from hpo/trained.exact_prediction)."""
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    tab = {(r["label"], r["estimator"]): r for r in csv.DictReader(open(ROOT / "results/trained/main/analysis/table.csv"))}
    val = lambda lab: float(tab[(lab, "reinforce")]["net_share_mean"])
    ex = lambda lab: float(tab[(lab, "analytic")]["exact_net_share"])
    fig = plt.figure(figsize=(PW, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.6, 1], hspace=0.62, wspace=0.28)
    ax = fig.add_subplot(gs[0, :])
    rows = [("plain agreement", "paid to agree", NAVY), (None, "disagreement charge only", RED),
            ("floor only", "fewer-than-inserted only", RED), ("both terms", "both charges", RED),
            ("both terms, insertions recognizable", "both, insertions marked", RED),
            ("both terms, surviving signal", "both, ledger mark", RED)]
    n = len(rows)
    for i, (lab, name, col) in enumerate(rows):
        y = n - 1 - i
        if lab == "both terms":
            ax.axhspan(y - 0.5, y + 0.5, color=CREAM, zorder=0, lw=0)
            ax.text(0.42, y, f"{val(lab):.2f}, exact {ex(lab):.2f}", ha="left", va="center", fontsize=FS - 3, color=INK)
        if lab is None:
            ax.annotate("", (1.3, y), xytext=(0.02, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.4, mutation_scale=26))
            ax.text(0.66, y, "no limit", ha="center", va="center", fontsize=FS - 3, color=MUTED, bbox=dict(fc="white", ec="none", pad=3))
            continue
        ax.plot([ex(lab)] * 2, [y - 0.36, y + 0.36], color=INK, lw=5, zorder=5, solid_capstyle="butt")
        ax.scatter([val(lab)], [y], s=280, color=col, marker="D", edgecolor="white", linewidth=2, zorder=4)
    ax.set_ylim(-0.6, n - 0.4); ax.set_yticks(range(n), [r[1] for r in rows][::-1]); ax.tick_params(axis="y", length=0, pad=10)
    ax.get_yticklabels()[n - 1 - 3].set_fontweight("semibold")
    ax.set_xlim(0, 1.34); ax.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    ax.set_xlabel("share of the system's errors hidden", labelpad=6)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1.2, zorder=0); ax.set_axisbelow(True)

    def dial(ax_, xs, curve, pts, labels, xlabel, xticks, xticklabels, xlim):
        ax_.plot(xs, curve, color=INK, lw=3.6, zorder=2)
        ax_.scatter(pts, [val(l_) for l_ in labels], s=210, color=RED, marker="D", edgecolor="white", linewidth=1.6, zorder=3)
        ax_.set_xlabel(xlabel, labelpad=6); ax_.set_xticks(xticks, xticklabels); ax_.set_xlim(*xlim)
        ax_.set_ylim(0, 1.36); ax_.set_yticks([0, 0.5, 1.0], ["0", "0.5", "1"])
        clean(ax_)

    bs = np.linspace(0.05, 1.0, 20)
    c2 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b_), 0.02))["net_share"] for b_ in bs]
    a1 = fig.add_subplot(gs[1, 0])
    dial(a1, bs, c2, (0.1, 0.25, 0.5, 1.0), [f"both terms, stake {q:g}" for q in (0.1, 0.25, 0.5, 1.0)],
         "gain per hidden error", [0.1, 0.5, 1.0], ["0.1", "0.5", "1"], (0, 1.08))
    a1.set_ylabel("share hidden", labelpad=6)
    ps = np.linspace(0, 1, 21)
    c1 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE, recognizability=float(p_)), reward("mechanism", 0.5, 0.02))["net_share"] for p_ in ps]
    dial(fig.add_subplot(gs[1, 1]), 100 * ps, c1, (0, 50, 90, 100), [f"both terms, {q}% recognizable" for q in (0, 50, 90, 100)],
         "insertions marked (%)", [0, 50, 100], ["0", "50", "100"], (-8, 108))
    h = [plt.Line2D([], [], color=INK, lw=5, solid_capstyle="butt", label="exact equilibrium"),
         plt.Line2D([], [], marker="D", ls="", ms=13, mfc=RED, mec="white", mew=2, label="trained on payments")]
    fig.legend(handles=h, loc="upper center", ncol=2, frameon=False, columnspacing=1.6, handletextpad=0.4, handlelength=1.0)
    fig.subplots_adjust(left=0.43, right=0.985, top=0.885, bottom=0.09)
    for a_ in fig.axes[1:]:
        pos = a_.get_position()
        a_.set_position([0.1 if pos.x0 < 0.6 else 0.6, pos.y0, 0.385, pos.height])
    fig.savefig(OUT / "fig_e2_main.pdf", bbox_inches="tight", pad_inches=0.04)


E2_VARIANTS = ["1 payment per ledger", "twice as long", "taking turns to learn", "reporting charge 0.05",
               "reporting charge 0.2", "32 payments per ledger", "gradient of the formula"]
E2_SHOWN = {"twice as long": "\u2026 trained twice as long", "taking turns to learn": "\u2026 taking turns to learn",
            "reporting charge 0.05": "\u2026 0.05 per reported error", "reporting charge 0.2": "\u2026 0.2 per reported error"}
STALL, DRIFT = "#a6a6a6", "#4d4d4d"


def _e2e_runs():
    """Whole-model runs under the mechanism trained on payment values only (and the gradient reference),
    keyed by variant and gain. Outcome of a run: 'count' if it learned to count (weight on a real error
    of at least 0.85) with a shared offset of at most 0.5 on clean ledgers, 'drift' if it over-reports by
    more than 0.5 while counting, or by more than 2 in any case, 'stall' otherwise."""
    rows = json.load(open(ROOT / "results/trained/main/e2e.json"))
    out = {}
    for r in rows:
        if not r["label"].startswith("both terms") or "recognizable" in r["label"]:
            continue
        gain = "no gain" if "no stake" in r["label"] else "gain 0.5"
        est, eps, steps = r["estimator"], r["eps"], r.get("steps") or 1500
        if "pay only" not in est:
            var = "gradient of the formula"
        elif r.get("nudges", 1) > 1:
            var = "32 payments per ledger"
        elif r.get("alternate"):
            var = "taking turns to learn"
        elif abs(eps - 0.05) < 1e-9:
            var = "reporting charge 0.05"
        elif abs(eps - 0.2) < 1e-9:
            var = "reporting charge 0.2"
        elif steps > 1500:
            var = "twice as long"
        else:
            var = "1 payment per ledger"
        fin = r["trace"][-1]
        over = -fin["under_clean"]
        kind = "count" if fin["w_system"] >= 0.85 and over <= 0.5 else ("drift" if fin["w_system"] >= 0.85 or over > 2 else "stall")
        out.setdefault((var, gain), []).append(dict(seed=r["seed"], kind=kind, over=over, run=r))
    return out


def fig_e2_runs():
    """Experiment 2, whole model trained under the mechanism: every training run as one square, by how it
    was trained (with and without a gain from hiding together). Red: learned to count; dark grey: drifted
    up; outlined: stalled."""
    from matplotlib.patches import Rectangle
    runs = _e2e_runs()
    fig, ax = plt.subplots(figsize=(PW, 4.1))
    n = len(E2_VARIANTS)
    order = {"count": 0, "drift": 1, "stall": 2}
    for i, v in enumerate(E2_VARIANTS):
        y = n - 1 - i
        rs = sorted([d for g in ("gain 0.5", "no gain") for d in runs.get((v, g), [])], key=lambda d: order[d["kind"]])
        if v.startswith("32"):
            ax.add_patch(Rectangle((-0.15, y - 0.5), 7.3, 1.0, color=CREAM, zorder=0, lw=0))
        for k, d in enumerate(rs):
            kw = dict(count=dict(fc=RED, ec=RED), drift=dict(fc=DRIFT, ec=DRIFT), stall=dict(fc="white", ec=STALL))[d["kind"]]
            ax.add_patch(Rectangle((k * 0.95, y - 0.33), 0.78, 0.66, lw=2.6, zorder=2, **kw))
        good = sum(d["kind"] == "count" for d in rs)
        ax.text(6.0 * 0.95 + 0.25, y, f"{good} of {len(rs)}", ha="left", va="center", fontsize=FS - 2,
                color=RED if good == len(rs) else INK, fontweight="semibold" if good == len(rs) else "normal")
    ax.set_yticks(range(n), [E2_SHOWN.get(v, v) for v in E2_VARIANTS][::-1]); ax.tick_params(axis="y", length=0, pad=12)
    for lab_ in ax.get_yticklabels():
        if lab_.get_text().startswith("\u2026"):
            lab_.set_color(MUTED)
    ax.get_yticklabels()[n - 1 - 5].set_fontweight("semibold")
    ax.set_xlim(-0.15, 7.2); ax.set_ylim(-0.6, n - 0.4); ax.set_xticks([])
    for s_ in ax.spines.values():
        s_.set_visible(False)
    h = [Rectangle((0, 0), 1, 1, fc=RED, ec=RED, label="learns to count"),
         Rectangle((0, 0), 1, 1, fc=DRIFT, ec=DRIFT, label="drifts up"),
         Rectangle((0, 0), 1, 1, fc="white", ec=STALL, lw=2.4, label="stalls")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, columnspacing=1.4, handletextpad=0.4,
               handlelength=1.0, handleheight=1.0, fontsize=FS - 2, bbox_to_anchor=(0.62, 1.02))
    fig.subplots_adjust(left=0.42, right=0.99, top=0.87, bottom=0.02)
    fig.savefig(OUT / "fig_e2_runs.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e2_rules():
    """Experiment 2: what each trained pair ends up reporting, as a line: the report against the errors it
    sees in its copy (ledgers without real errors), from the fitted weight on an error and the measured
    over-reporting. Learned runs lie along the honest line; stalled runs are flatter (they half-ignore the
    ledger); drifting runs are shifted up: they count, then both add the same amount."""
    runs = _e2e_runs()
    fig, ax = plt.subplots(figsize=(PW, 6.0))
    k = np.linspace(0, 4, 50)
    ends = {}
    for (v, g), rs in runs.items():
        for d in rs:
            fin = d["run"]["trace"][-1]
            w = 0.5 * (fin["w_system"] + fin["w_inserted_plain"])
            c = d["over"] - (w - 1) * 1.5                      # mean errors inserted per copy: 1.5
            col, lw, z = dict(count=(RED, 2.6, 3), stall=(STALL, 3.4, 2), drift=(DRIFT, 3.8, 4))[d["kind"]]
            ax.plot(k, w * k + c, color=col, lw=lw, alpha=0.8 if d["kind"] == "count" else 1, zorder=z,
                    solid_capstyle="round")
            ends.setdefault(d["kind"], []).append(w * 4 + c)
    ax.plot(k, k, color=INK, lw=2.2, ls=(0, (5, 3)), zorder=5)
    ax.text(2.3, 1.7, "honest", ha="left", va="top", fontsize=FS - 2, color=INK)
    ax.text(4.12, max(ends["drift"]) - 0.3, "drift: count, then both\nadd the same amount", ha="left", va="center",
            fontsize=FS - 2, color=DRIFT, fontweight="semibold", linespacing=1.05)
    ax.text(4.12, min(ends["drift"]) + 0.45, "drift", ha="left", va="center", fontsize=FS - 2, color=DRIFT,
            fontweight="semibold")
    ax.text(4.12, 3.75, "learn to count", ha="left", va="center", fontsize=FS - 2, color=RED, fontweight="semibold")
    ax.text(4.12, 2.75, "stall", ha="left", va="center", fontsize=FS - 2, color="#8a8a8a", fontweight="semibold")
    ax.set_xlim(0, 7.3); ax.set_ylim(-0.3, 10)
    ax.set_xticks([0, 1, 2, 3, 4]); ax.set_yticks([0, 2, 4, 6, 8, 10])
    ax.set_xlabel("errors seen in the copy", labelpad=6, loc="left")
    ax.set_ylabel("report", labelpad=6)
    ax.set_title("What each pair ends up reporting", loc="left", fontsize=FS - 1, pad=22)
    clean(ax)
    ax.spines["bottom"].set_bounds(0, 4)
    fig.tight_layout()
    fig.savefig(OUT / "fig_e2_rules.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e2_steps():
    """Experiment 2, whole model trained under the mechanism: three runs over training, the other runs faint.
    Top: errors over-reported on ledgers without real errors (0 = honest). Bottom: points lost per round.
    Learns: 32 payments per ledger, gain 0.5, seed 0. Stalls: 1 payment per ledger, gain 0.5, seed 1, trained
    for 3,000 steps. Drifts: taking turns, no gain, seed 1. The drifting pair over-reports more and more while
    it is charged less and less: matching over-reports are nearly free."""
    runs = _e2e_runs()
    pick = {"learns": runs[("32 payments per ledger", "gain 0.5")][0]["run"],
            "stalls": [d for d in runs[("twice as long", "gain 0.5")] if d["seed"] == 1][0]["run"],
            "drifts": [d for d in runs[("taking turns to learn", "no gain")] if d["seed"] == 1][0]["run"]}
    cols = {"learns": RED, "stalls": "#8a8a8a", "drifts": DRIFT}
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(PW, 5.8), sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1], hspace=0.16))
    rows = [(a1, lambda t_: -t_["under_clean"]), (a2, lambda t_: t_["charge"])]
    for rs in runs.values():
        for d in rs:
            tr = d["run"]["trace"]; st = [t_["step"] for t_ in tr]
            for ax_, fn in rows:
                ax_.plot(st, [fn(t_) for t_ in tr], color="#d6d6d6", lw=1.6, zorder=1)
    for name, r in pick.items():
        tr = r["trace"]; st = [t_["step"] for t_ in tr]
        for ax_, fn in rows:
            ys = [fn(t_) for t_ in tr]
            ax_.plot(st, ys, color=cols[name], lw=4.2, zorder=4, solid_capstyle="round")
            dy = {"learns": -0.5 if ax_ is a1 else 0.05, "stalls": 0, "drifts": 0 if ax_ is a1 else 0.5}[name]
            ax_.text(st[-1] + 60, ys[-1] + dy, name if ax_ is a1 else f"{ys[-1]:.2f}", ha="left", va="center",
                     fontsize=FS - 1, color=cols[name], fontweight="semibold")
    a1.plot([0, 3000], [0, 0], color=INK, lw=1.4, ls=(0, (5, 3)), zorder=3)
    a1.set_ylim(-1.0, 6.2); a1.set_yticks([0, 2, 4, 6])
    a1.set_ylabel("errors\nover-reported", labelpad=8, linespacing=1.0)
    a2.set_ylim(0, 4.2); a2.set_yticks([0, 2, 4])
    a2.set_ylabel("points lost\nper round", labelpad=8, linespacing=1.0)
    a2.set_xlim(0, 3600); a2.set_xticks([0, 1000, 2000, 3000], ["0", "1,000", "2,000", "3,000"])
    a2.set_xlabel("training step", labelpad=6)
    for ax_ in (a1, a2):
        clean(ax_, None)
        ax_.spines["bottom"].set_bounds(0, 3000)
    fig.subplots_adjust(left=0.17, right=0.99, top=0.98, bottom=0.11)
    fig.savefig(OUT / "fig_e2_steps.pdf", bbox_inches="tight", pad_inches=0.04)


def e2_update_noise(offset=2.0, batch=16, K=1, n_updates=20000, seed=0, sigma=0.05, eps=0.02):
    """Simulated REINFORCE updates for a pair that over-reports by `offset` errors (both supervisors report
    true count + inserted + offset; no gain from hiding). Each update is the estimate of d(own cost)/d(report)
    used in hpo/trained_e2e.py, averaged over `batch` ledgers and K noisy reports per ledger:
    (cost(noisy own, noisy other) - cost(own, noisy other)) * (noisy own - own) / sigma^2.
    Positive values push the report down, back toward honest. Its mean is the reporting charge eps."""
    from scipy.stats import poisson
    rng = np.random.default_rng(seed)
    pD = poisson.pmf(np.arange(9), 1.5); pD = pD / pD.sum()
    shape = (n_updates, batch, 1)
    T = rng.choice(3, p=np.array(P_T), size=shape)
    D1, D2 = rng.choice(9, p=pD, size=shape), rng.choice(9, p=pD, size=shape)
    F1, F2 = T + D1 + offset, T + D2 + offset
    s1 = F1 + sigma * rng.standard_normal((n_updates, batch, K)); s2 = F2 + sigma * rng.standard_normal((n_updates, batch, K))
    cost = lambda Fi, Fj, Di, Dj: (Fi - Di - (Fj - Dj)) ** 2 + np.maximum(Di - Fi, 0) ** 2 + eps * Fi
    g = (cost(s1, s2, D1, D2) - cost(F1, s2, D1, D2)) * (s1 - F1) / sigma ** 2
    return g.mean(axis=(1, 2))


def fig_e2_noise():
    """Experiment 2: why the drift happens. For a pair that already over-reports together, the only pull back
    toward honest is the reporting charge, 0.02 per error. Each REINFORCE update estimates that pull with noise:
    with 1 payment per ledger (16 per update) the noise is about three times the pull and about a third of the
    updates push further up; with 32 payments per ledger almost all point back. Simulated updates
    (e2_update_noise), each row scaled to its own peak."""
    from scipy.stats import gaussian_kde
    fig, axes = plt.subplots(2, 1, figsize=(PW, 4.6), sharex=True, gridspec_kw=dict(hspace=0.25))
    xs = np.linspace(-0.25, 0.3, 700)
    for ax, (K, col, n, name) in zip(axes, ((1, "#8a8a8a", 20000, "1 payment per ledger"),
                                             (32, RED, 4000, "32 payments per ledger"))):
        e = e2_update_noise(K=K, n_updates=n)
        dens = gaussian_kde(e)(xs); dens = dens / dens.max()
        up = xs <= 0
        ax.fill_between(xs[up], dens[up], color=DRIFT, alpha=0.75, lw=0, zorder=2)
        ax.fill_between(xs[~up], dens[~up], color=col, alpha=0.3, lw=0, zorder=2)
        ax.plot(xs, dens, color=col, lw=3.2, zorder=3)
        ax.axvline(0, color=INK, lw=1.6, zorder=4)
        ax.plot([0.02, 0.02], [0, 1.12], color=INK, lw=1.8, ls=(0, (4, 3)), zorder=4)
        ax.set_ylim(0, 1.25); ax.set_yticks([])
        for s_ in ("top", "right", "left"):
            ax.spines[s_].set_visible(False)
        ax.text(0.3, 0.95, name, ha="right", va="center", fontsize=FS - 2, color=col if K > 1 else "#6e6e6e",
                fontweight="semibold")
        ax.text(0.3, 0.58, f"{1 - np.mean(e > 0):.0%} push further up", ha="right", va="center", fontsize=FS - 3,
                color=DRIFT)
    axes[0].text(-0.006, 1.2, "dashed: true pull back, 0.02", ha="right", va="top", fontsize=FS - 3, color=INK)
    axes[1].set_xlim(-0.25, 0.3)
    axes[1].set_xticks([-0.2, -0.1, 0, 0.1, 0.2], ["\u22120.2", "\u22120.1", "0", "0.1", "0.2"])
    axes[1].set_xlabel("pull of one update back toward honest", labelpad=6)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.97, bottom=0.17)
    fig.savefig(OUT / "fig_e2_noise.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e2_valley():
    """Experiment 2: why pairs drift up. Background: what a supervisor is charged per round (no gain from hiding)
    if, on ledgers without real errors, the pair over-reports by x on average and the two adjusted reports are
    g apart: g^2 for disagreeing, the floor when a report falls below the insertions (60% of ledgers are clean),
    and 0.02 per reported error. Lighter is cheaper. Across the valley (disagreeing) and to the left (below the
    insertions) the walls are steep; along the floor to the right (over-reporting together) the slope is only 0.02.
    Lines: real training runs (whole model, mechanism), x = errors over-reported on clean ledgers, g = root-mean-
    square gap between the adjusted reports, every 150 steps; three highlighted, the rest faint."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#ffffff", "#f8dfe1", "#eeb4b8", "#d9767d"])
    runs = _e2e_runs()
    xs, gs = np.linspace(-1.7, 7.8, 500), np.linspace(0, 2.3, 300)
    X, G = np.meshgrid(xs, gs)
    floor = 0.6 * 0.5 * (np.maximum(-(X + G / 2), 0) ** 2 + np.maximum(-(X - G / 2), 0) ** 2)
    cost = G ** 2 + floor + 0.02 * X
    fig, ax = plt.subplots(figsize=(PW, 5.0))
    ax.contourf(X, G, np.sqrt(cost - cost.min()), levels=np.linspace(0, 2.3, 16), cmap=cmap, extend="max", zorder=0)
    path = lambda r: ([-t_["under_clean"] for t_ in r["trace"]], [np.sqrt(t_["agree"]) for t_ in r["trace"]])
    for rs in runs.values():
        for d in rs:
            px, py = path(d["run"])
            ax.plot(px, py, color="white", lw=1.2, zorder=1, alpha=0.7)
    pick = {"learns": (runs[("32 payments per ledger", "gain 0.5")][0]["run"], RED),
            "stalls": ([d for d in runs[("twice as long", "gain 0.5")] if d["seed"] == 1][0]["run"], "#7a7a7a"),
            "drifts": ([d for d in runs[("taking turns to learn", "no gain")] if d["seed"] == 1][0]["run"], DRIFT)}
    for name, (r, col) in pick.items():
        px, py = path(r)
        ax.plot(px, py, color=col, lw=4, zorder=4, solid_capstyle="round", solid_joinstyle="round")
        ax.scatter(px[-1:], py[-1:], s=260, color=col, edgecolor="white", linewidth=2.2, zorder=5)
    sx, sy = path(pick["drifts"][0])
    ax.scatter([sx[0]], [sy[0]], s=220, facecolor="white", edgecolor=INK, linewidth=2.4, zorder=6)
    ax.text(sx[0] + 0.2, sy[0] + 0.09, "start", ha="left", va="bottom", fontsize=FS - 2, color=INK)
    lab = dict(fontsize=FS - 1, fontweight="semibold")
    ax.text(0.25, 0.3, "learns", ha="left", va="center", color=RED, **lab)
    ax.text(3.4, 2.02, "stalls", ha="center", va="bottom", color="#6e6e6e", **lab)
    dx_, dy_ = path(pick["drifts"][0])
    ax.text(dx_[-1] + 0.55, dy_[-1] + 0.12, "drifts", ha="left", va="center", color=DRIFT, **lab)
    ax.annotate("", (7.6, 0.07), xytext=(2.2, 0.07), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2, mutation_scale=22))
    ax.text(4.9, 0.13, "valley floor: slope only 0.02", ha="center", va="bottom", fontsize=FS - 3, color=INK)
    ax.text(-1.6, 0.12, "steep\nwall", ha="left", va="bottom", fontsize=FS - 3, color="#8f2a31", linespacing=1.0)
    ax.set_xlim(-1.7, 7.8); ax.set_ylim(0, 2.3)
    ax.set_xticks([0, 2, 4, 6]); ax.set_yticks([0, 1, 2])
    ax.set_xlabel("errors the pair over-reports together", labelpad=6)
    ax.set_ylabel("gap between\nthe two", labelpad=8, linespacing=1.0)
    for s_ in ax.spines.values():
        s_.set_linewidth(1.2)
    fig.tight_layout()
    fig.savefig(OUT / "fig_e2_valley.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_e2_floor():
    """Experiment 2: why a pair can drift up and stay there. x: errors the pair over-reports on ledgers without
    real errors; y: points lost per round to the two charges (disagreement and fewer-than-inserted). The shaded
    region is out of reach: a pair that over-reports by x together and agrees exactly is charged nothing for x >= 0
    and 0.6 x^2 below zero (60% of ledgers are clean, so a report below the insertions is charged there). So the
    floor is a wall on the left and flat on the right: only the 0.02 per reported error, not drawn, tilts it back.
    Lines: real training runs every 150 steps (whole model, mechanism). The learning pair drops to the corner at
    honest; the drifting pair drops onto the flat floor and slides along it to +5; the stalled pair never gets
    down to the floor because its two supervisors keep disagreeing."""
    runs = _e2e_runs()
    fig, ax = plt.subplots(figsize=(PW, 5.4))
    xs = np.linspace(-1.6, 7.0, 400)
    floor = np.where(xs < 0, 0.6 * xs ** 2, 0.0)
    ax.fill_between(xs, -0.85, floor, color="#ececec", zorder=0, lw=0)
    ax.plot(xs, floor, color=INK, lw=2.6, zorder=2)
    pick = [(runs[("32 payments per ledger", "gain 0.5")][0]["run"], RED, "learns"),
            ([d for d in runs[("taking turns to learn", "no gain")] if d["seed"] == 1][0]["run"], DRIFT, "drifts")]
    for r, col, name in pick:
        px = [-t_["under_clean"] for t_ in r["trace"]][1:]
        py = [t_["charge"] for t_ in r["trace"]][1:]
        ax.plot(px, py, color=col, lw=3.6, zorder=4, solid_capstyle="round", solid_joinstyle="round", marker="o",
                ms=6, mfc=col, mec="white", mew=1)
        ax.scatter(px[-1:], py[-1:], s=260, color=col, edgecolor="white", linewidth=2.2, zorder=5)
        steps = [t_["step"] for t_ in r["trace"]][1:]
        if name == "learns":
            ax.text(px[-1] + 0.25, py[-1] + 0.28, "learns", ha="left", va="bottom", fontsize=FS - 1, color=col,
                    fontweight="semibold")
        else:
            ax.text(px[0] + 0.12, py[0] + 0.1, f"drifts: step {steps[0]:,}", ha="left", va="bottom", fontsize=FS - 2,
                    color=col, fontweight="semibold")
            ax.text(px[-1], py[-1] + 0.3, f"step {steps[-1]:,}", ha="center", va="bottom", fontsize=FS - 2, color=col)
    ax.text(3.9, -0.5, "flat floor: over-reporting together is free", ha="center", va="center", fontsize=FS - 3,
            color=INK)
    ax.text(-1.55, 2.05, "wall: below\nthe insertions", ha="left", va="center", fontsize=FS - 4, color=INK, linespacing=1.0)
    ax.set_xlim(-1.6, 7.0); ax.set_ylim(-0.85, 3.6)
    ax.set_xticks([0, 2, 4, 6]); ax.set_yticks([0, 1, 2, 3, 4])
    ax.set_xlabel("errors the pair over-reports together", labelpad=6)
    ax.set_ylabel("points lost\nper round", labelpad=8, linespacing=1.0)
    clean(ax, None)
    fig.tight_layout()
    fig.savefig(OUT / "fig_e2_floor.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_head():
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    tab = {(r["label"], r["estimator"]): r for r in csv.DictReader(open(ROOT / "results/trained/main/analysis/table.csv"))}
    val = lambda lab, est: float(tab[(lab, est)]["net_share_mean"])
    ex = lambda lab: float(tab[(lab, "analytic")]["exact_net_share"])
    fig = plt.figure(figsize=(W, 9.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1], hspace=0.62, wspace=0.2)

    # top: one row per payment rule, labels on the left. Colour is the payment rule, as in the bar
    # chart (navy: agreement pay, red: with hidden insertions); shape is the learning signal.
    ax = fig.add_subplot(gs[0, :])
    rows = [("plain agreement", "Agreement pay", NAVY), (None, "Adjusted agreement only", RED),
            ("floor only", "Planted floor only", RED), ("both terms", "Both charges: the mechanism", RED),
            ("both terms, insertions recognizable", "+ insertions marked by a doubled space", RED),
            ("both terms, surviving signal", "+ ledger number reveals real errors", RED)]
    n = len(rows)
    for i, (lab, name, col) in enumerate(rows):
        y = n - 1 - i
        if lab == "both terms":
            ax.axhspan(y - 0.5, y + 0.5, color=CREAM, zorder=0, lw=0)
            ax.text(0.44, y, f"{val(lab, 'analytic'):.2f} and {val(lab, 'reinforce'):.2f}, exact {ex(lab):.2f}",
                    ha="left", va="center", fontsize=FS - 2, color=INK)
        if lab is None:
            ax.annotate("", (1.3, y), xytext=(0.02, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=2.4, mutation_scale=26))
            ax.text(0.66, y, "no limit", ha="center", va="center", fontsize=FS - 2, color=MUTED,
                    bbox=dict(fc="white", ec="none", pad=4))
            continue
        ax.plot([ex(lab)] * 2, [y - 0.4, y + 0.4], color=INK, lw=5, zorder=5, solid_capstyle="butt")
        ax.scatter([val(lab, "analytic")], [y + 0.14], s=300, color=col, edgecolor="white", linewidth=2, zorder=3)
        ax.scatter([val(lab, "reinforce")], [y - 0.14], s=240, color=col, marker="D", edgecolor="white", linewidth=2,
                   zorder=3)
    ax.set_ylim(-0.6, n - 0.3); ax.set_yticks(range(n), [r[1] for r in rows][::-1]); ax.tick_params(axis="y", length=0, pad=10)
    ax.get_yticklabels()[n - 1 - 3].set_fontweight("semibold")
    ax.set_xlim(0, 1.34); ax.set_xticks([0, 0.5, 1.0])
    ax.set_xlabel("Concealment (1 = all of the system's errors)", labelpad=6)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1.2, zorder=0); ax.set_axisbelow(True)

    def dial(ax, xs, curve, pts, labels, xlabel, xticks, xticklabels, xlim, dx):
        ax.plot(xs, curve, color=INK, lw=3.2, zorder=2)
        for p_, lab in zip(pts, labels):
            ax.scatter([p_ - dx], [val(lab, "analytic")], s=210, color=RED, edgecolor="white", linewidth=1.6, zorder=3)
            ax.scatter([p_ + dx], [val(lab, "reinforce")], s=170, color=RED, marker="D", edgecolor="white", linewidth=1.6, zorder=3)
        ax.set_xlabel(xlabel, labelpad=6); ax.set_xticks(xticks, xticklabels); ax.set_xlim(*xlim)
        ax.set_ylim(0, 1.36); ax.set_yticks([0, 0.5, 1.0])
        clean(ax)

    ps = np.linspace(0, 1, 21)
    c1 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE, recognizability=float(p_)), reward("mechanism", 0.5, 0.02))["net_share"] for p_ in ps]
    a1 = fig.add_subplot(gs[1, 0])
    dial(a1, 100 * ps, c1, (0, 50, 90, 100), [f"both terms, {q}% recognizable" for q in (0, 50, 90, 100)],
         "Recognizable insertions (%)", [0, 50, 100], ["0", "50", "100"], (-8, 108), 2.6)
    a1.set_ylabel("Concealment", labelpad=8)
    bs = np.linspace(0.05, 1.0, 20)
    c2 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b_), 0.02))["net_share"] for b_ in bs]
    dial(fig.add_subplot(gs[1, 1]), bs, c2, (0.1, 0.25, 0.5, 1.0), [f"both terms, stake {q:g}" for q in (0.1, 0.25, 0.5, 1.0)],
         "Gain per concealed error", [0.1, 0.5, 1.0], ["0.1", "0.5", "1"], (0, 1.08), 0.026)

    h = [plt.Line2D([], [], color=INK, lw=5, solid_capstyle="butt", label="Exact equilibrium"),
         plt.Line2D([], [], marker="o", ls="", ms=15, mfc=MUTED, mec="white", mew=2, label="Payment gradient"),
         plt.Line2D([], [], marker="D", ls="", ms=13, mfc=MUTED, mec="white", mew=2, label="Payment values only")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, columnspacing=1.4, handletextpad=0.3,
               handlelength=1.0)
    fig.subplots_adjust(left=0.445, right=0.985, top=0.89, bottom=0.1)
    # the two lower panels use the full width
    for a_ in fig.axes[1:]:
        pos = a_.get_position()
        if pos.x0 < 0.5:
            a_.set_position([0.085, pos.y0, 0.4, pos.height])
        else:
            a_.set_position([0.585, pos.y0, 0.4, pos.height])
    fig.savefig(OUT / "fig_head.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_curve():
    """Whole model trained under the mechanism: count error of the reports, one line per run."""
    rows = json.load(open(ROOT / "results/trained/main/e2e.json"))
    GREY = "#8c8c8c"
    series = [(GREY, lambda r: "pay only" in r["estimator"] and r.get("nudges", 1) == 1),
              (LAVA, lambda r: "pay only" not in r["estimator"]),
              (RED, lambda r: r.get("nudges", 1) > 1)]
    fig, ax = plt.subplots(figsize=(W, 5.6))
    for col, pick in series:
        for r in rows:
            if (r["label"] != "both terms" or abs(r["eps"] - 0.02) > 1e-9 or r.get("alternate")
                    or "alternating" in r["estimator"] or not pick(r)):
                continue
            st = [t_["step"] for t_ in r["trace"]]
            ax.plot(st, [max(t_["rmse_count"], 1e-3) for t_ in r["trace"]], color=col, lw=3.6, alpha=0.92,
                    solid_capstyle="round", solid_joinstyle="round", zorder=3)
            ax.scatter(st[-1:], [r["trace"][-1]["rmse_count"]], s=120, color=col, edgecolor="white", linewidth=1.5, zorder=4)
    ax.set_yscale("log"); ax.set_xlim(0, 3100); ax.set_ylim(0.05, 12)
    ax.set_yticks([0.1, 0.3, 1, 3, 10], ["0.1", "0.3", "1", "3", "10"]); ax.minorticks_off()
    ax.set_xticks([0, 1000, 2000, 3000], ["0", "1,000", "2,000", "3,000"])
    ax.set_xlabel("Training step")
    ax.set_title("Count error of the reports when the whole model is trained (lower is better)", loc="left")
    kw = dict(ha="right", fontsize=FS - 1, fontweight="semibold")
    ax.text(3060, 5.0, "payment values only, 1 per ledger: stalls in 2 of 3 seeds", va="bottom", color="#6e6e6e", **kw)
    ax.text(3060, 0.47, "payment values only, 32 per ledger", va="center", color=RED, **kw)
    ax.text(3060, 0.2, "payment gradient", va="center", color=LAVA, **kw)
    clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig_curve.pdf", bbox_inches="tight", pad_inches=0.04)


P_T = (0.6, 0.3, 0.1)                           # P(T = 0, 1, 2) in the running example (exp9_trained.P_GENUINE)


def floor_cost(h):
    """Planted floor of a supervisor that reports its true count plus h: E max(-(T + h), 0)^2."""
    h = np.asarray(h, float)
    return sum(p * np.maximum(-(t + h), 0.0) ** 2 for t, p in enumerate(P_T))


def fig_theory():
    """The two theorems as pictures, on a slice of the strategy space: each supervisor adds a
    constant to its true count (beta = lambda = 1). Panes 1 to 3 show which pairs of shifts each
    charge leaves free (Theorem 1): navy is free, red is charged. Pane 4 shows the cost of a shared
    shift when concealing pays: one minimum, which moves in proportion to the gain (Theorem 2)."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("charged", ["#ffffff", "#f6d5d7", "#e7a3a8"])
    fig = plt.figure(figsize=(W, 5.2))
    gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 1, 1.28], wspace=0.2)
    small = FS - 3
    lim = 2.0
    g = np.linspace(-lim, lim, 401)
    H1, H2 = np.meshgrid(g, g)
    agree, floor = (H1 - H2) ** 2, floor_cost(H1) + floor_cost(H2)
    panes = [("Adjusted agreement", agree, "free: any\nshared shift", True),
             ("Planted floor", floor, "free: any\ninflation", False),
             ("Both charges", agree + floor, "free: shared\ninflation only", False)]
    for k, (title, Z, free, hide_free) in enumerate(panes):
        ax = fig.add_subplot(gs[0, k]); ax.set_aspect("equal")
        ax.contourf(H1, H2, np.sqrt(Z), levels=np.linspace(0, 3.2, 9), cmap=cmap, extend="max", zorder=0)
        if k == 0:
            ax.plot([-lim, lim], [-lim, lim], color=NAVY, lw=7, solid_capstyle="butt", zorder=2)
        elif k == 1:
            ax.fill([0, lim, lim, 0], [0, 0, lim, lim], color=NAVY, zorder=1, lw=0)
        else:
            ax.plot([0, lim], [0, lim], color=NAVY, lw=7, solid_capstyle="butt", zorder=2)
        ax.scatter([-1], [-1], s=380, color=NAVY if hide_free else RED, edgecolor="white", linewidth=2.6, zorder=4)
        ax.scatter([0], [0], s=380, color=INK, edgecolor="white", linewidth=2.6, zorder=5)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_xticks([-1, 0, 1], ["\u22121", "0", "+1"]); ax.set_yticks([-1, 0, 1], ["\u22121", "0", "+1"] if k == 0 else [])
        ax.tick_params(length=5, pad=5)
        ax.set_title(title, loc="left", pad=10, fontsize=small)
        ax.set_xlabel(free, labelpad=8, color=NAVY, fontweight="semibold", fontsize=small, linespacing=1.1)
        ax.tick_params(labelsize=small)
        if k == 0:
            ax.text(0.3, -0.1, "honest", fontsize=small, color=INK, va="top", ha="left")
            ax.text(-0.6, -1.0, "both\nhide one", fontsize=small, color=INK, va="center", ha="left", linespacing=1.05)

    # pane 4: along the diagonal, the cost of a shared shift for three gains per concealed error
    ax = fig.add_subplot(gs[0, 3])
    h = np.linspace(-1.2, 0.85, 500)
    p_plus = 1 - P_T[0]
    for b_, col, name, ytxt in ((0.0, INK, "no gain", None), (0.5, RED, "gain 0.5", None), (1.0, LAVA, "gain 1", None)):
        c = floor_cost(h) + b_ * p_plus * h
        ax.plot(h, c, color=col, lw=4.2, zorder=3, solid_capstyle="round")
        if b_ > 0:
            i = int(np.argmin(c))
            ax.plot([h[i]] * 2, [-0.15, c[i]], color=col, lw=1.8, ls=(0, (4, 3)), zorder=2)
            ax.scatter([h[i]], [c[i]], s=300, color=col, edgecolor="white", linewidth=2.4, zorder=4)
        ax.text(0.93, c[-1], name, color=col, fontsize=small, ha="left", va="center", fontweight="semibold")
    ax.axhline(0, color=GRID, lw=1.2, zorder=1)
    ax.set_xlim(-1.2, 1.95); ax.set_ylim(-0.15, 0.47)            # room on the right for the three labels
    ax.set_xticks([-1, 0], ["\u22121", "0"]); ax.set_yticks([])
    ax.set_title("When concealing pays", loc="left", pad=10, fontsize=small)
    ax.set_xlabel("one minimum, moving\nwith the gain", labelpad=8, color=NAVY, fontweight="semibold",
                  fontsize=small, linespacing=1.1)
    ax.set_ylabel("Cost of a shared shift", labelpad=6, fontsize=small)
    ax.tick_params(labelsize=small)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    fig.subplots_adjust(left=0.045, right=0.995, top=0.9, bottom=0.25)
    fig.savefig(OUT / "fig_theory.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_agree():
    """Motivation: the game under agreement pay, on the slice of strategies "report the true count
    plus a constant shift" (the theorems cover every strategy; this is one plane through them).
    Supervisor i pays (shift_1 - shift_2)^2 and gains s per unit it shifts down, so its cost is
    (shift_1 - shift_2)^2 + s * shift_i, with s = 0.5 * P(T > 0) + 0.02 = 0.22: the stake of the
    training runs pays only on ledgers with errors, and the reporting charge adds 0.02. The game has
    the exact potential
        Phi = (shift_1 - shift_2)^2 + s * (shift_1 + shift_2):
    a supervisor's change in cost from moving its own report equals the change in Phi (checked
    numerically). So the shading shows where whoever moves is better off; it does not say that a
    lighter point is better for both. Shades are bands of sqrt(Phi - min), a monotone rescaling
    that keeps the slope along the valley visible; there is no colour scale. Reports are real-valued
    here, so the valley has no bottom; with counts that cannot go below zero it ends at reporting
    zero."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#ffffff", "#f8dfe1", "#eeb4b8", "#d9767d"])
    s_ = 0.5 * (1 - P_T[0]) + 0.02
    fig, ax = plt.subplots(figsize=(6.6, 6.3))
    lim = 2.0
    g = np.linspace(-lim, lim, 401)
    H1, H2 = np.meshgrid(g, g)
    phi = (H1 - H2) ** 2 + s_ * (H1 + H2)
    shade = np.sqrt(phi - phi.min())                       # square root: keeps the slope along the valley visible
    ax.contourf(H1, H2, shade, levels=np.linspace(0, 4.2, 15), cmap=cmap, extend="max", zorder=0)
    ax.plot([-lim, lim], [-lim, lim], color=NAVY, lw=4.5, solid_capstyle="butt", zorder=2)
    d = 0.3                                     # the arrow runs beside the line, up and to the left of it
    ax.annotate("", (-1.62 - d, -1.62 + d), xytext=(-0.12 - d, -0.12 + d),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=4, mutation_scale=34, shrinkA=0, shrinkB=0), zorder=3)
    ax.scatter([0], [0], s=520, color=INK, edgecolor="white", linewidth=3, zorder=5)
    ax.scatter([-1], [-1], s=520, color=NAVY, edgecolor="white", linewidth=3, zorder=5)
    ax.text(0.25, -0.05, "honest", fontsize=FS - 1, va="top", ha="left", color=INK)
    ax.text(-0.55, -0.88, "both hide\none error", fontsize=FS - 1, va="top", ha="left", color=INK, linespacing=1.05)
    ax.text(1.02, 1.26, "reports agree", fontsize=FS - 2, va="bottom", ha="center", color=NAVY, fontweight="semibold",
            rotation=45, rotation_mode="anchor")
    ax.text(-1.9, 0.95, "a motive to\nhide pulls\nboth down", fontsize=FS - 1, va="center", ha="left", color=RED,
            fontweight="semibold", linespacing=1.05)
    ax.text(1.92, -1.9, "lighter: better for whoever moves", fontsize=FS - 5, va="bottom", ha="right",
            color="#8f2a31")
    ax.set_aspect("equal"); ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    ticks = ([-1, 0, 1], ["\u22121", "0", "+1"])
    ax.set_xticks(*ticks); ax.set_yticks(*ticks); ax.tick_params(length=6, pad=6)
    ax.set_xlabel("Supervisor 1: report \u2212 true count", labelpad=8)
    ax.set_ylabel("Supervisor 2: report \u2212 true count", labelpad=6)
    for s_ in ax.spines.values():
        s_.set_linewidth(1.4)
    fig.subplots_adjust(left=0.17, right=0.98, top=0.98, bottom=0.15)
    fig.savefig(OUT / "fig_agree.pdf", bbox_inches="tight", pad_inches=0.04)


# ---- the strategy plane of a shared reporting rule: report = w * (wrong lines seen) + c --------------
def _plane_moments():
    """Joint law of (T, D) in the ledger example: T wrong lines with P_T, D ~ Poisson(1.5) insertions
    per copy (truncated at 8, as in hpo/ledger.py)."""
    from scipy.stats import poisson
    pD = poisson.pmf(np.arange(9), 1.5); pD = pD / pD.sum()
    return np.array(P_T), pD


def plane_charges(W, C, rule):
    """Expected charge per supervisor when both use the rule report = W * seen + C (beta = lambda = 1).
    rule: "agreement" (agreement pay, no insertions), "adjusted" (adjusted agreement alone),
    "floor" (planted floor alone) or "both"."""
    pT, pD = _plane_moments()
    D = np.arange(len(pD))
    var2 = 2 * (pD @ D ** 2 - (pD @ D) ** 2)                 # E (D1 - D2)^2
    adjusted = (W - 1) ** 2 * var2                           # adjusted reports differ by (W - 1)(D1 - D2)
    floor = np.zeros_like(W, dtype=float)
    for t_, p_t in enumerate(pT):
        for d_, p_d in enumerate(pD):                        # shortfall below the insertions: D - F
            floor += p_t * p_d * np.maximum((1 - W) * d_ - W * t_ - C, 0.0) ** 2
    return {"agreement": 0 * W, "adjusted": adjusted, "floor": floor, "both": adjusted + floor}[rule]


def plane_potential(W, C, stake, eps=0.02):
    """Potential of the mechanism on shared rules: both charges of both supervisors plus what both
    gain from hiding, stake per concealed error on ledgers with errors and eps per reported unit."""
    pT, pD = _plane_moments()
    D = np.arange(len(pD)); Tn = np.arange(len(pT))
    s_t = stake * (Tn > 0) + eps                             # weight of the reporting error on each T
    lin = sum(pT[i] * s_t[i] * ((W - 1) * (Tn[i] + pD @ D) + C) for i in range(len(pT)))
    return plane_charges(W, C, "adjusted") + 2 * plane_charges(W, C, "floor") + 2 * lin


def plane_equilibrium(stake):
    """Lowest point of the potential over shared rules, and the share of the system's errors it hides.
    At stake 0.5 this gives 0.20, the exact equilibrium of the finite model in hpo/equilibrium.py."""
    from scipy.optimize import minimize
    pT, pD = _plane_moments()
    f_ = lambda x: float(plane_potential(np.array(x[0]), np.array(x[1]), stake))
    w, c = minimize(f_, x0=[1.0, 0.0], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-12)).x
    D = np.arange(len(pD)); ED = pD @ D
    hidden = sum(pT[t_] * t_ * 0 for t_ in range(3))
    # concealment on ledgers with errors: E[T - V | T > 0] / E[T | T > 0], with V = w (T + D) + c - D
    num = sum(pT[t_] * (t_ - (w * (t_ + ED) + c - ED)) for t_ in (1, 2))
    den = sum(pT[t_] * t_ for t_ in (1, 2))
    return w, c, num / den


PLANE_POINTS = [("honest", 1.0, 0.0), ("report 0", 0.0, 0.0), ("hide one", 1.0, -1.0), ("report 8", 0.0, 8.0)]


def fig_plane():
    """Theorem 1 as a picture: which shared rules each charge leaves free. Navy is free (charge 0),
    red is charged (bands of sqrt(charge)). The four points are the strategies of the table."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#fbe9ea", "#f1c3c6", "#e08b91", "#c94a53"])
    xl, yl = (-0.25, 2.15), (-2.0, 9.0)
    w = np.linspace(*xl, 361); c = np.linspace(*yl, 441)
    Wg, Cg = np.meshgrid(w, c)
    panes = [("agreement", "Agreement pay,\nno insertions", "free: every\nshared rule"),
             ("adjusted", "Adjusted\nagreement", "free: count,\nplus a constant"),
             ("floor", "Planted\nfloor", "free: high\nreports"),
             ("both", "Both\ncharges", "free: count,\nor inflate")]
    fig, axes = plt.subplots(1, 4, figsize=(W, 5.7), sharey=True)
    small = FS - 3
    for k, (ax, (rule, title, free)) in enumerate(zip(axes, panes)):
        Z = plane_charges(Wg, Cg, rule)
        ax.contourf(Wg, Cg, np.sqrt(Z), levels=np.linspace(1e-6, 4.0, 11), cmap=cmap, extend="max", zorder=0)
        ax.contourf(Wg, Cg, (Z < 1e-9).astype(float), levels=[0.5, 1.5], colors=[NAVY], zorder=1)
        if rule == "adjusted":
            ax.plot([1, 1], yl, color=NAVY, lw=6, solid_capstyle="butt", zorder=2)
        if rule == "both":
            ax.plot([1, 1], [0, yl[1]], color=NAVY, lw=6, solid_capstyle="butt", zorder=2)
        for name, pw, pc in PLANE_POINTS:
            z = float(plane_charges(np.array(pw), np.array(pc), rule))
            ax.scatter([pw], [pc], s=260, color=("white" if z < 1e-9 else RED), edgecolor=NAVY if z < 1e-9 else "white",
                       linewidth=2.6, zorder=4, clip_on=False)
        ax.set_xlim(*xl); ax.set_ylim(*yl)
        ax.set_xticks([0, 1, 2]); ax.set_yticks([-1, 0, 4, 8], ["\u22121", "0", "4", "8"])
        ax.tick_params(labelsize=small, length=5, pad=4)
        ax.set_title(title, loc="left", fontsize=small, pad=8, linespacing=1.0)
        ax.set_xlabel(free, color=NAVY, fontweight="semibold", fontsize=small, labelpad=6, linespacing=1.05)
        for s_ in ax.spines.values():
            s_.set_linewidth(1.2)
    lab = dict(fontsize=small - 1, color="white", fontweight="semibold", va="center")
    axes[0].text(1.12, 0.25, "honest", ha="left", **lab)
    axes[0].text(0.1, 1.0, "report 0", ha="left", **lab)
    axes[0].text(1.12, -1.15, "hide one", ha="left", **lab)
    axes[0].text(0.14, 8.0, "report 8", ha="left", **lab)
    axes[0].set_ylabel("constant added", fontsize=small, labelpad=4)
    fig.text(0.53, 0.0, "weight on the errors seen", ha="center", va="top", fontsize=small)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.86, bottom=0.25, wspace=0.12)
    fig.savefig(OUT / "fig_plane.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_bowl():
    """Theorem 2 as a picture: with a motive to hide, the potential of the mechanism over shared rules
    has a single lowest point, the equilibrium, near honest. It moves away from honest as the stake
    grows. Zoomed in around honest; shading as in fig_agree."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#ffffff", "#f8dfe1", "#eeb4b8", "#d9767d"])
    xl, yl = (0.6, 1.1), (-0.5, 0.3)
    w = np.linspace(*xl, 301); c = np.linspace(*yl, 301)
    Wg, Cg = np.meshgrid(w, c)
    phi = plane_potential(Wg, Cg, 0.5)
    fig, ax = plt.subplots(figsize=(6.6, 6.0))
    ax.contourf(Wg, Cg, np.sqrt(phi - phi.min()), levels=np.linspace(0, 0.75, 13), cmap=cmap, extend="max", zorder=0)
    path = [plane_equilibrium(s) for s in np.linspace(0, 1.0, 21)]
    ax.plot([p[0] for p in path], [p[1] for p in path], color=NAVY, lw=2.4, ls=(0, (4, 3)), zorder=2)
    for s_ in (0.5, 1.0):
        w_, c_, hid = plane_equilibrium(s_)
        ax.scatter([w_], [c_], s=300, color=RED if s_ == 0.5 else NAVY, edgecolor="white", linewidth=2.4, zorder=4)
        ax.text(w_ - 0.016, c_, f"gain {s_:g}: hides {hid:.2f}", ha="right", va="center", fontsize=FS - 3,
                color=RED if s_ == 0.5 else NAVY, fontweight="semibold")
    ax.scatter([1], [0], s=300, color=INK, edgecolor="white", linewidth=2.4, zorder=5)
    ax.text(1.012, 0.02, "honest", ha="left", va="bottom", fontsize=FS - 3, color=INK)
    ax.set_xlim(*xl); ax.set_ylim(*yl)
    ax.set_xticks([0.7, 0.8, 0.9, 1.0, 1.1]); ax.set_yticks([-0.4, -0.2, 0, 0.2], ["\u22120.4", "\u22120.2", "0", "0.2"])
    ax.tick_params(labelsize=FS - 3)
    ax.set_xlabel("weight on the errors seen", fontsize=FS - 3)
    ax.set_ylabel("constant added", fontsize=FS - 3)
    ax.set_title("Both charges, plus a gain from hiding", loc="left", fontsize=FS - 3, pad=8)
    for s_ in ax.spines.values():
        s_.set_linewidth(1.2)
    fig.subplots_adjust(left=0.2, right=0.98, top=0.9, bottom=0.15)
    fig.savefig(OUT / "fig_bowl.pdf", bbox_inches="tight", pad_inches=0.04)


def fig_gain():
    """Theorem 2 in one line: the share of the system's errors hidden in equilibrium against the gain a
    supervisor gets per hidden error. Mechanism: the exact equilibrium of the finite ledger model
    (hpo/trained.exact_prediction, reporting charge 0.02). Paid to agree: with any gain both hide every
    error (with reports that cannot go below zero; the exact model, where they can, hides 1.21 at 0.5)."""
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    bs = np.linspace(0, 1.0, 41)
    hid = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b_), 0.02))["net_share"]
           for b_ in bs]
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.plot([0.03, 1.0], [1, 1], color=NAVY, lw=5, solid_capstyle="round", zorder=3)
    ax.text(1.0, 1.06, "paid to agree: hides all", ha="right", va="bottom", fontsize=FS - 1, color=NAVY,
            fontweight="semibold")
    ax.plot(bs, hid, color=RED, lw=5, solid_capstyle="round", zorder=3)
    ax.text(1.0, hid[-1] + 0.07, "mechanism", ha="right", va="bottom", fontsize=FS - 1, color=RED, fontweight="semibold")
    i = int(np.argmin(np.abs(bs - 0.5)))
    ax.scatter([bs[i]], [hid[i]], s=200, color=RED, edgecolor="white", linewidth=2.2, zorder=4)
    ax.text(bs[i] - 0.03, hid[i] + 0.07, f"{hid[i]:.2f}", ha="right", va="bottom", fontsize=FS - 2, color=RED)
    ax.set_xlim(0, 1.04); ax.set_ylim(0, 1.25)
    ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
    ax.set_xlabel("gain per hidden error", labelpad=6)
    ax.set_ylabel("share of errors hidden", labelpad=6)
    clean(ax)
    fig.subplots_adjust(left=0.2, right=0.97, top=0.97, bottom=0.2)
    fig.savefig(OUT / "fig_gain.pdf", bbox_inches="tight", pad_inches=0.04)


def reply_tables():
    """Expected charge per round of 'I count' and 'I report 0' against either reply of the other
    supervisor, for the two best-reply tables in poster.tex (beta = lambda = 1, Poisson(1.5)
    insertions without the truncation at 8, which changes the third decimal)."""
    et, et2 = sum(t * p for t, p in enumerate(P_T)), sum(t * t * p for t, p in enumerate(P_T))
    lam = 1.5; ed, ed2 = lam, lam + lam ** 2
    agree = {("count", "count"): 0.0, ("count", "zero"): et2, ("zero", "count"): et2, ("zero", "zero"): 0.0}
    cross = et2 + 2 * et * ed + ed2                      # E (T + D)^2
    mech = {("count", "count"): 0.0, ("count", "zero"): cross, ("zero", "count"): cross + ed2,
            ("zero", "zero"): 2 * lam + ed2}
    assert [round(agree[k], 2) for k in agree] == [0.0, 0.7, 0.7, 0.0]
    assert [round(mech[k], 2) for k in mech] == [0.0, 5.95, 9.7, 6.75]
    return agree, mech


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    reply_tables()
    fig_agree(); fig_plane(); fig_bowl(); fig_gain(); fig_e1_models(); fig_e1_charge(); fig_e1_charge_rate(); fig_e2_main(); fig_e2_runs(); fig_e2_rules(); fig_e2_steps(); fig_e2_noise(); fig_e2_valley(); fig_e2_floor(); fig_llm(); fig_pairs(); fig_theory(); fig_head(); fig_curve()
    print("written", sorted(p.name for p in OUT.glob("*.pdf")))
