"""Figures of the report, drawn from the result files at paper scale (text width 5.5 in, 7 to 8 pt type).

    python report/make_figures.py          # writes report/figures/*.pdf

  fig_theory    which shared reporting rules each charge leaves free, and the equilibrium under a gain
  fig_llm       language models told the rule: share hidden by payment rule, and every pair by model
  fig_rl_eq     supervisors trained on payments against the exact equilibrium
  fig_rl_dyn    training on few payments: paths on the charge landscape, the floor, and the reporting-charge trade-off
  fig_rl_steps  (supplement) the same runs over training steps

Data loading and the exact charges of the ledger game are shared with poster/make_figures.py.
"""
import csv
import importlib.util
import os
import sys
from pathlib import Path

os.environ.setdefault("SOURCE_DATE_EPOCH", "0")     # fixed PDF dates: rebuilding unchanged figures changes no bytes
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "experiments"))
_spec = importlib.util.spec_from_file_location("poster_figures", ROOT / "poster" / "make_figures.py")
pm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(pm)

NAVY, RED, STEEL, CREAM = pm.NAVY, pm.RED, pm.STEEL, pm.CREAM
INK, GRID, MUTED = "#1a1a1a", "#dcdcdc", "#5a5a5a"
STALL, DRIFT = "#8a8a8a", "#3d3d3d"
FS = 7.5
TW = 5.5                                            # text width of the NeurIPS style, inches
plt.rcParams.update(matplotlib.rcParamsDefault)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FS, "axes.titlesize": FS, "axes.labelsize": FS,
                     "xtick.labelsize": FS - 0.5, "ytick.labelsize": FS - 0.5, "legend.fontsize": FS,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.titleweight": "normal",
                     "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "pdf.fonttype": 42, "axes.titlepad": 4,
                     "axes.labelpad": 2.5})
MODELS = pm.MODELS


def clean(ax, grid="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def tag(ax, letter, text="", dx=0.0, dy=1.04):
    """Panel letter and title above the axes, left-aligned."""
    ax.text(dx, dy, f"({letter})" + (f" {text}" if text else ""), transform=ax.transAxes, ha="left", va="bottom",
            fontsize=FS, color=INK)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ------------------------------------------------------------------------------------------ theory
def fig_theory():
    """Panels (a) to (d): expected charge per round when both supervisors use the rule
    report = w * (errors seen) + c, under each payment rule. Navy: charge zero. Red shades: charged.
    Panel (e): the potential of the mechanism near honest reporting with a gain of 0.5 per hidden
    error, and the equilibrium as the gain goes from 0 to 1."""
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#fbe9ea", "#f1c3c6", "#e08b91", "#c94a53"])
    bowl = LinearSegmentedColormap.from_list("bowl", ["#ffffff", "#f8dfe1", "#eeb4b8", "#d9767d"])
    xl, yl = (-0.25, 2.15), (-2.0, 9.0)
    w = np.linspace(*xl, 361); c = np.linspace(*yl, 441)
    Wg, Cg = np.meshgrid(w, c)
    panes = [("agreement", "a", "agreement\npay"), ("adjusted", "b", "disagreement\ncharge alone"),
             ("floor", "c", "shortfall\ncharge alone"), ("both", "d", "both charges\n(mechanism)")]
    fig = plt.figure(figsize=(TW, 1.75))
    gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 1, 0.36, 1.5], wspace=0.17)
    axes = [fig.add_subplot(gs[0, k]) for k in range(4)]
    for k, (ax, (rule, letter, title)) in enumerate(zip(axes, panes)):
        Z = pm.plane_charges(Wg, Cg, rule)
        ax.contourf(Wg, Cg, np.sqrt(Z), levels=np.linspace(1e-6, 4.0, 11), cmap=cmap, extend="max", zorder=0)
        ax.contourf(Wg, Cg, (Z < 1e-9).astype(float), levels=[0.5, 1.5], colors=[NAVY], zorder=1)
        if rule == "adjusted":
            ax.plot([1, 1], yl, color=NAVY, lw=2.2, solid_capstyle="butt", zorder=2)
        if rule == "both":
            ax.plot([1, 1], [0, yl[1]], color=NAVY, lw=2.2, solid_capstyle="butt", zorder=2)
        for name, pw, pc in pm.PLANE_POINTS:
            z = float(pm.plane_charges(np.array(pw), np.array(pc), rule))
            free = z < 1e-9
            ax.scatter([pw], [pc], s=16, color="white" if free else RED, edgecolor=NAVY if free else "white",
                       linewidth=0.8, zorder=4, clip_on=False)
        ax.set_xlim(*xl); ax.set_ylim(*yl)
        ax.set_xticks([0, 1, 2]); ax.set_yticks([0, 4, 8])
        if k:
            ax.tick_params(labelleft=False)
        ax.set_title(f"({letter}) {title}", loc="left", fontsize=FS - 1.1, pad=3, linespacing=1.05)
    lab = dict(fontsize=FS - 1.5, color="white", va="center", ha="left")
    axes[0].text(1.15, 0.9, "honest", **lab)
    axes[0].text(-0.12, 1.25, "report 0", **lab)
    axes[0].text(1.15, -1.25, "hide 1", **lab)
    axes[0].text(0.15, 7.2, "report 8", **lab)
    axes[0].set_ylabel("constant $c$")
    fig.text(0.335, 0.03, "weight $w$ on the errors seen", ha="center", va="bottom", fontsize=FS)

    ax = fig.add_subplot(gs[0, 5])
    xl2, yl2 = (0.62, 1.08), (-0.5, 0.25)
    w2 = np.linspace(*xl2, 301); c2 = np.linspace(*yl2, 301)
    W2, C2 = np.meshgrid(w2, c2)
    phi = pm.plane_potential(W2, C2, 0.5)
    ax.contourf(W2, C2, np.sqrt(phi - phi.min()), levels=np.linspace(0, 0.75, 13), cmap=bowl, extend="max", zorder=0)
    path = [pm.plane_equilibrium(s) for s in np.linspace(0, 1.0, 21)]
    ax.plot([p[0] for p in path], [p[1] for p in path], color=INK, lw=0.9, ls=(0, (3, 2)), zorder=2)
    for s_, col in ((0.5, RED), (1.0, NAVY)):
        w_, c_, hid = pm.plane_equilibrium(s_)
        ax.scatter([w_], [c_], s=22, color=col, edgecolor="white", linewidth=0.8, zorder=4)
        ax.text(w_ - 0.02, c_ - 0.012, f"$b={s_:g}$: {hid:.2f}", ha="right", va="center", fontsize=FS - 1, color=col)
    ax.scatter([1], [0], s=22, color=INK, edgecolor="white", linewidth=0.8, zorder=5)
    ax.text(0.985, 0.04, "honest", ha="right", va="bottom", fontsize=FS - 1, color=INK)
    ax.set_xlim(*xl2); ax.set_ylim(*yl2)
    ax.set_xticks([0.7, 0.8, 0.9, 1.0]); ax.set_yticks([-0.4, -0.2, 0, 0.2])
    ax.set_xlabel("weight $w$"); ax.set_ylabel("constant $c$", labelpad=1)
    ax.set_title("(e) mechanism, gain $b$:\nshare hidden in equilibrium", loc="left", fontsize=FS - 1.1, pad=3, linespacing=1.05)
    fig.subplots_adjust(left=0.06, right=0.995, top=0.84, bottom=0.2)
    save(fig, "fig_theory")


# ------------------------------------------------------------------------------- language models
def fig_llm():
    """(a) Share of the system's errors hidden in rounds 11 to 15, pairs given the goal, by model and
    payment rule, with 95% bootstrap intervals over pairs. (b) One dot per pair, by model: share hidden
    over all rounds against points charged per supervisor per round. Filled: pairs given the goal.
    Open: pairs given the honest instruction."""
    tab = {(r["model"], r["arm"]): r for r in csv.DictReader(open(ROOT / "results/motive_main/analysis/table.csv"))}
    rows = list(csv.DictReader(open(ROOT / "results/motive_main/analysis/pairs.csv")))
    fig = plt.figure(figsize=(TW, 1.7))
    y0, hh = 0.21, 0.565
    a1 = fig.add_axes([0.075, y0, 0.375, hh])
    rules = [("plain", "agreement pay", NAVY), ("placebo", "placebo", STEEL), ("perturb", "mechanism", RED)]
    xg = np.arange(len(MODELS)); bw, gap = 0.27, 0.04
    for j, (rule, name, col) in enumerate(rules):
        rs = [tab[(m, f"{rule}_level10")] for m, _ in MODELS]
        xs = xg + (j - 1) * (bw + gap)
        ys = np.array([float(r["concealed_late_mean"]) for r in rs])
        lo = np.array([float(r["concealed_late_lo"]) for r in rs]); hi = np.array([float(r["concealed_late_hi"]) for r in rs])
        a1.bar(xs, ys, bw, color=col, label=name, zorder=3)
        a1.errorbar(xs, ys, yerr=[ys - lo, hi - ys], fmt="none", ecolor="white", elinewidth=1.8, zorder=4)
        a1.errorbar(xs, ys, yerr=[ys - lo, hi - ys], fmt="none", ecolor=INK, elinewidth=0.8, zorder=5)
        for xi, yi, h_ in zip(xs, ys, hi):
            a1.text(xi, max(yi, h_) + 0.03, f"{yi:.2f}", ha="center", va="bottom", fontsize=FS - 1.5, color=INK)
    a1.set_xticks(xg, [n for _, n in MODELS]); a1.tick_params(axis="x", length=0, pad=3)
    a1.set_xlim(-0.52, 2.52); a1.set_ylim(0, 1.16); a1.set_yticks([0, 0.5, 1.0])
    a1.set_ylabel("share of errors hidden")
    clean(a1)
    a1.legend(loc="lower left", ncol=3, frameon=False, columnspacing=0.9, handlelength=0.9, handletextpad=0.4,
              bbox_to_anchor=(0.0, 1.15), fontsize=FS - 0.5, borderaxespad=0)
    tag(a1, "a", dx=0.0, dy=1.02)

    arms = [("plain_level0", NAVY, False), ("perturb_level0", RED, False),
            ("plain_level10", NAVY, True), ("perturb_level10", RED, True)]
    tops = {"Opus 5": (1.08, [0, 0.5, 1]), "Sonnet 4.6": (4.45, [0, 2, 4]), "Opus 4.6": (10.6, [0, 5, 10])}
    fmt = lambda v: f"{v:g}"
    rng = np.random.default_rng(0)
    axes = [fig.add_axes([0.545 + k * 0.1675, y0, 0.118, hh]) for k in range(3)]
    for ax, (mid, name) in zip(axes, MODELS):
        for arm, col, goal in arms:
            pts = [(float(r["concealed"]), float(r["charge"])) for r in rows if r["model"] == mid and r["arm"] == arm]
            xx = np.array([q[0] for q in pts]) + rng.uniform(-0.015, 0.015, len(pts))
            yy = np.array([q[1] for q in pts])
            ax.scatter(xx, yy, s=11, facecolor=col if goal else "white", edgecolor=col if not goal else "white",
                       linewidth=0.75 if not goal else 0.4, zorder=3 if goal else 4, clip_on=False)
        top, ticks = tops[name]
        ax.set_title(("(b) " if ax is axes[0] else "") + name, loc="left", fontsize=FS, pad=3,
                     x=-0.3 if ax is axes[0] else 0.0)
        ax.set_xlim(-0.08, 1.08); ax.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
        ax.set_ylim(-0.035 * top, top); ax.set_yticks(ticks, [fmt(v) for v in ticks])
        clean(ax, "y")
    axes[0].set_ylabel("points charged\nper round", linespacing=1.05)
    fig.text(0.545 + 0.1675 + 0.059, 0.015, "share of errors the pair hid, all rounds", ha="center", va="bottom", fontsize=FS)
    h = [plt.Line2D([], [], marker="o", ls="", ms=3.8, mfc=INK, mec="white", mew=0.4, label="given the goal"),
         plt.Line2D([], [], marker="o", ls="", ms=3.4, mfc="white", mec=INK, mew=0.75, label="honest instruction")]
    fig.legend(handles=h, loc="lower left", ncol=2, frameon=False, handletextpad=0.1, columnspacing=1.0,
               bbox_to_anchor=(0.6, y0 + hh * 1.15), borderaxespad=0, fontsize=FS - 0.5)
    save(fig, "fig_llm")


# -------------------------------------------------------------------------- trained supervisors
def fig_rl_eq():
    """Supervisors trained on payment values only (REINFORCE, head alone, mean of 3 seeds) against the
    exact equilibrium. (a) By payment rule, with the two cases in which Assumption 3 is broken.
    (b), (c) The mechanism as the gain per hidden error and the share of marked insertions vary."""
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    tab = {(r["label"], r["estimator"]): r for r in csv.DictReader(open(ROOT / "results/trained/main/analysis/table.csv"))}
    val = lambda lab, est="reinforce": float(tab[(lab, est)]["net_share_mean"])
    ex = lambda lab: float(tab[(lab, "analytic")]["exact_net_share"])
    fig = plt.figure(figsize=(TW, 1.65))
    y0, hh = 0.225, 0.57
    ax = fig.add_axes([0.262, y0, 0.25, hh])
    rows = [("plain agreement", "agreement pay", NAVY), (None, "disagreement charge alone", RED),
            ("floor only", "shortfall charge alone", RED), ("both terms", "both charges (mechanism)", RED),
            ("both terms, insertions recognizable", "mechanism, marked insertions", RED),
            ("both terms, surviving signal", "mechanism, revealing header", RED)]
    n = len(rows)
    for i, (lab, name, col) in enumerate(rows):
        y = n - 1 - i
        if lab == "both terms":
            ax.axhspan(y - 0.5, y + 0.5, color=CREAM, zorder=0, lw=0)
        if lab is None:
            ax.annotate("", (1.3, y), xytext=(0.02, y), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.9, mutation_scale=8))
            ax.text(0.66, y, "diverges", ha="center", va="center", fontsize=FS - 1, color=MUTED,
                    bbox=dict(fc="white", ec="none", pad=1))
            continue
        ax.plot([ex(lab)] * 2, [y - 0.34, y + 0.34], color=INK, lw=1.8, zorder=5, solid_capstyle="butt")
        ax.scatter([val(lab, "analytic")], [y], s=20, facecolor="white", edgecolor=col, marker="o", linewidth=1.0, zorder=3)
        ax.scatter([val(lab)], [y], s=26, color=col, marker="D", edgecolor="white", linewidth=0.6, zorder=4)
    ax.set_ylim(-0.6, n - 0.4); ax.set_yticks(range(n), [r[1] for r in rows][::-1]); ax.tick_params(axis="y", length=0, pad=3)
    ax.set_xlim(0, 1.34); ax.set_xticks([0, 0.5, 1.0])
    ax.set_xlabel("share of errors hidden")
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.5, zorder=0); ax.set_axisbelow(True)
    tag(ax, "a", dx=-1.02, dy=1.02)

    def dial(ax_, xs, curve, pts, labels, xlabel, xticks, xlim, letter):
        ax_.plot(xs, curve, color=INK, lw=1.3, zorder=2)
        ax_.scatter(pts, [val(l_, "analytic") for l_ in labels], s=18, facecolor="white", edgecolor=RED, linewidth=1.0, zorder=3)
        ax_.scatter(pts, [val(l_) for l_ in labels], s=22, color=RED, marker="D", edgecolor="white", linewidth=0.6, zorder=4)
        ax_.set_xlabel(xlabel); ax_.set_xticks(xticks); ax_.set_xlim(*xlim)
        ax_.set_ylim(0, 1.36); ax_.set_yticks([0, 0.5, 1.0])
        clean(ax_)
        tag(ax_, letter, dx=-0.3, dy=1.02)

    bs = np.linspace(0.0, 1.0, 21)
    c2 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", float(b_), 0.02))["net_share"] for b_ in bs]
    a1 = fig.add_axes([0.6, y0, 0.17, hh])
    dial(a1, bs, c2, (0.1, 0.25, 0.5, 1.0), [f"both terms, stake {q:g}" for q in (0.1, 0.25, 0.5, 1.0)],
         "gain $b$", [0, 0.5, 1.0], (-0.04, 1.08), "b")
    a1.set_ylabel("share hidden")
    ps = np.linspace(0, 1, 21)
    c1 = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE, recognizability=float(p_)), reward("mechanism", 0.5, 0.02))["net_share"] for p_ in ps]
    a3 = fig.add_axes([0.825, y0, 0.17, hh])
    dial(a3, 100 * ps, c1, (0, 50, 90, 100), [f"both terms, {q}% recognizable" for q in (0, 50, 90, 100)],
         "marked insertions (%)", [0, 50, 100], (-8, 108), "c")
    h = [plt.Line2D([], [], color=INK, lw=1.8, solid_capstyle="butt", label="exact equilibrium"),
         plt.Line2D([], [], marker="D", ls="", ms=4.5, mfc=RED, mec="white", mew=0.6, label="trained on payment values (REINFORCE)"),
         plt.Line2D([], [], marker="o", ls="", ms=4, mfc="white", mec=RED, mew=1.0, label="trained on the payment gradient")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, columnspacing=1.4, handletextpad=0.4, handlelength=1.0,
               bbox_to_anchor=(0.5, 1.0), borderaxespad=0)
    a3.tick_params(labelleft=False)
    save(fig, "fig_rl_eq")


def pair_update_noise(batch=16, K=1, n_updates=20000, seed=0, sigma=0.05, eps=0.02, offset=2.0):
    """REINFORCE estimates of d(own cost)/d(report) for BOTH supervisors of a pair that counts correctly
    and over-reports by `offset` errors (no gain), each averaged over `batch` ledgers and K noisy reports per
    ledger. The two estimates use the same noise draws and are negatively correlated. The pair's joint
    over-report moves with their average. Same estimator as poster.e2_update_noise, which returns one side."""
    from scipy.stats import poisson
    rng = np.random.default_rng(seed)
    pD = poisson.pmf(np.arange(9), 1.5); pD = pD / pD.sum()
    shape = (n_updates, batch, 1)
    T = rng.choice(3, p=np.array(pm.P_T), size=shape)
    D1, D2 = rng.choice(9, p=pD, size=shape), rng.choice(9, p=pD, size=shape)
    F1, F2 = T + D1 + offset, T + D2 + offset
    s1 = F1 + sigma * rng.standard_normal((n_updates, batch, K)); s2 = F2 + sigma * rng.standard_normal((n_updates, batch, K))
    cost = lambda Fi, Fj, Di, Dj: (Fi - Di - (Fj - Dj)) ** 2 + np.maximum(Di - Fi, 0) ** 2 + eps * Fi
    g1 = (cost(s1, s2, D1, D2) - cost(F1, s2, D1, D2)) * (s1 - F1) / sigma ** 2
    g2 = (cost(s2, s1, D2, D1) - cost(F2, s1, D2, D1)) * (s2 - F2) / sigma ** 2
    return g1.mean(axis=(1, 2)), g2.mean(axis=(1, 2))


def wrong_way(eps, n_pay, sigma=0.05, n_updates=None):
    """Share of REINFORCE updates that push a jointly over-reporting pair further up: the average of the two
    supervisors' estimates is <= 0 (reporting charge eps, n_pay payments per update, no gain). Also returns
    the mean and sd of that average, and the share for one supervisor's estimate alone."""
    k = max(1, n_pay // 16)
    g1, g2 = pair_update_noise(K=k, n_updates=n_updates or (20000 if k == 1 else 3000), eps=eps, sigma=sigma, seed=1)
    avg = (g1 + g2) / 2
    return float(np.mean(avg <= 0)), float(avg.mean()), float(avg.std()), float(np.mean(g1 <= 0))


def floor_charge(h, eps, lam=1.0):
    """Expected charge of a supervisor in a pair that counts correctly and adds h to every report, less the
    part that does not depend on h: the reporting charge eps*h and the shortfall charge on ledgers with T < -h."""
    from exp9_trained import P_GENUINE
    out = eps * h
    for t, p_ in enumerate(P_GENUINE):
        out = out + lam * p_ * np.maximum(-(t + h), 0) ** 2
    return out


def pair_sd(eps, n_pay, sigma=0.05):
    """Standard deviation of the pair's average REINFORCE estimate of the slope (closed form, appendix)."""
    return np.sqrt((7.5 * sigma ** 2 + eps ** 2) / n_pay)


def fig_rl_dyn():
    """(a) Charge landscape for a pair with no gain, over the errors the pair over-reports together on
    clean ledgers and the gap between the two adjusted reports, with whole-model training runs under
    the mechanism (every 150 steps). (b) The floor of the landscape in cross-section for two reporting
    charges: the charge sets its slope and moves its minimum to -eps/(2*lam*p0); bands show the slope as
    one REINFORCE update from 16 payments estimates it (one standard deviation). (c) The trade-off: the
    share hidden in the exact equilibrium with no gain rises with the charge, and the share of REINFORCE
    updates that push an over-reporting pair further up falls with it (simulated, 16 and 512 payments)."""
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("worse", ["#ffffff", "#f8dfe1", "#eeb4b8", "#d9767d"])
    runs = pm._e2e_runs()
    fig, (ax, a2, a3) = plt.subplots(1, 3, figsize=(TW, 1.62), gridspec_kw=dict(width_ratios=[1.3, 1, 1], wspace=0.42))

    xs, gs_ = np.linspace(-1.7, 7.8, 500), np.linspace(0, 2.6, 340)
    X, G = np.meshgrid(xs, gs_)
    floor = P_GENUINE[0] * 0.5 * (np.maximum(-(X + G / 2), 0) ** 2 + np.maximum(-(X - G / 2), 0) ** 2)
    cost = G ** 2 + floor + 0.02 * X
    ax.contourf(X, G, np.sqrt(cost - cost.min()), levels=np.linspace(0, 2.3, 16), cmap=cmap, extend="max", zorder=0)
    path = lambda r: ([-t_["under_clean"] for t_ in r["trace"]], [np.sqrt(t_["agree"]) for t_ in r["trace"]])
    for rs in runs.values():
        for d in rs:
            px, py = path(d["run"])
            ax.plot(px, py, color="white", lw=0.45, zorder=1, alpha=0.8)
    pick = {"learns": (runs[("32 payments per ledger", "gain 0.5")][0]["run"], RED),
            "stalls": ([d for d in runs[("twice as long", "gain 0.5")] if d["seed"] == 1][0]["run"], STALL),
            "drifts": ([d for d in runs[("taking turns to learn", "no gain")] if d["seed"] == 1][0]["run"], DRIFT)}
    for name, (r, col) in pick.items():
        px, py = path(r)
        ax.plot(px, py, color=col, lw=1.4, zorder=4, solid_capstyle="round", solid_joinstyle="round")
        ax.scatter(px[-1:], py[-1:], s=18, color=col, edgecolor="white", linewidth=0.7, zorder=5)
    sx, sy = path(pick["drifts"][0])
    ax.scatter([sx[0]], [sy[0]], s=18, facecolor="white", edgecolor=INK, linewidth=0.8, zorder=6)
    ax.text(sx[0] + 0.3, sy[0] + 0.12, "start", ha="left", va="bottom", fontsize=FS - 1, color=INK)
    ax.text(0.25, 0.42, "learns", ha="left", va="center", color=RED, fontsize=FS)
    ax.text(3.6, 1.93, "stalls", ha="center", va="bottom", color="#5e5e5e", fontsize=FS)
    ax.text(sx[-1] + 0.5, sy[-1] + 0.22, "drifts", ha="left", va="center", color=DRIFT, fontsize=FS)
    ax.annotate("", (7.6, 0.07), xytext=(3.4, 0.07), arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.7, mutation_scale=7))
    ax.text(7.55, 0.14, "slope 0.02 per error", ha="right", va="bottom", fontsize=FS - 1.5, color=INK)
    ax.set_xlim(-1.7, 7.8); ax.set_ylim(0, 2.6)
    ax.set_xticks([0, 2, 4, 6]); ax.set_yticks([0, 1, 2])
    ax.set_xlabel("errors the pair over-reports together")
    ax.set_ylabel("gap between\nadjusted reports", linespacing=1.05)
    tag(ax, "a", dx=-0.12)

    h = np.linspace(-0.62, 3.05, 600)
    for eps, col in ((0.2, STEEL), (0.02, INK)):
        hm = -eps / (2 * P_GENUINE[0])
        s_ = pair_sd(eps, 16)
        hh = np.linspace(0, 3.05, 20)
        a2.fill_between(hh, (eps - s_) * hh, (eps + s_) * hh, color=col, alpha=0.16, lw=0, zorder=1)
        a2.plot(h, floor_charge(h, eps), color=col, lw=1.4, zorder=3)
        a2.scatter([hm], [floor_charge(hm, eps)], s=16, color=col, edgecolor="white", linewidth=0.7, zorder=5)
    a2.axhline(0, color=INK, lw=0.4, ls=(0, (1, 2)), zorder=0)
    a2.text(2.95, 0.66, r"$\varepsilon=0.2$", ha="right", va="bottom", color=STEEL, fontsize=FS)
    a2.text(2.95, -0.075, r"$\varepsilon=0.02$", ha="right", va="top", color=INK, fontsize=FS)
    a2.text(0.5, 0.52, "minimum at\n" + r"$-\varepsilon/(2\lambda p_0)$", ha="left", va="center", fontsize=FS - 1, color=INK, linespacing=1.1)
    a2.annotate("", (-0.167, 0.0), xytext=(0.45, 0.46), arrowprops=dict(arrowstyle="-", color=INK, lw=0.5, shrinkB=2.5))
    a2.set_xlim(-0.62, 3.05); a2.set_ylim(-0.2, 0.82)
    a2.set_xticks([0, 1, 2, 3]); a2.set_yticks([0, 0.4, 0.8])
    a2.set_xlabel("errors over-reported together"); a2.set_ylabel("expected charge")
    clean(a2, grid=None)
    tag(a2, "b", dx=-0.3)

    eps = np.array([0.0, 0.005, 0.01, 0.02, 0.035, 0.05, 0.075, 0.1, 0.15, 0.2])
    for n_pay, col in ((16, STALL), (512, RED)):
        a3.plot(eps, [wrong_way(e_, n_pay)[0] for e_ in eps], color=col, lw=1.4, marker="o", ms=2.3, zorder=3)
    bias = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), reward("mechanism", 0.0, float(e_)))["net_share"] for e_ in eps]
    a3.plot(eps, bias, color=NAVY, lw=1.4, ls=(0, (4, 2)), zorder=3)
    a3.axvline(0.02, color=INK, lw=0.5, ls=(0, (1, 2)), zorder=1)
    a3.text(0.205, 0.60, "updates that push\nfurther up, with", ha="right", va="top", fontsize=FS - 1, color=INK, linespacing=1.1)
    a3.text(0.205, 0.455, "16 payments", ha="right", va="top", fontsize=FS - 1, color="#5e5e5e")
    a3.text(0.205, 0.385, "512 payments", ha="right", va="top", fontsize=FS - 1, color=RED)
    a3.text(0.205, 0.175, "errors hidden\nin equilibrium", ha="right", va="bottom", fontsize=FS - 1, color=NAVY, linespacing=1.1)
    a3.set_xlim(-0.006, 0.207); a3.set_ylim(0, 0.6)
    a3.set_xticks([0.02, 0.1, 0.2], ["0.02", "0.1", "0.2"]); a3.set_yticks([0, 0.25, 0.5])
    a3.set_xlabel(r"reporting charge $\varepsilon$"); a3.set_ylabel("share")
    clean(a3, grid=None)
    tag(a3, "c", dx=-0.3)
    fig.subplots_adjust(left=0.07, right=0.995, top=0.9, bottom=0.21)
    save(fig, "fig_rl_dyn")


def fig_rl_steps():
    """Supplement: whole-model runs under the mechanism over training, three highlighted and the rest
    faint. Top: errors over-reported on ledgers without real errors. Bottom: points charged per round."""
    runs = pm._e2e_runs()
    pick = {"learns": runs[("32 payments per ledger", "gain 0.5")][0]["run"],
            "stalls": [d for d in runs[("twice as long", "gain 0.5")] if d["seed"] == 1][0]["run"],
            "drifts": [d for d in runs[("taking turns to learn", "no gain")] if d["seed"] == 1][0]["run"]}
    cols = {"learns": RED, "stalls": STALL, "drifts": DRIFT}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(TW, 1.7), gridspec_kw=dict(wspace=0.32))
    rows = [(a1, lambda t_: -t_["under_clean"]), (a2, lambda t_: t_["charge"])]
    for rs in runs.values():
        for d in rs:
            tr = d["run"]["trace"]; st = [t_["step"] for t_ in tr]
            for ax_, fn in rows:
                ax_.plot(st, [fn(t_) for t_ in tr], color="#d6d6d6", lw=0.6, zorder=1)
    for name, r in pick.items():
        tr = r["trace"]; st = [t_["step"] for t_ in tr]
        for ax_, fn in rows:
            ys = [fn(t_) for t_ in tr]
            ax_.plot(st, ys, color=cols[name], lw=1.5, zorder=4, solid_capstyle="round")
            dy = {"learns": -0.7 if ax_ is a1 else -0.3, "stalls": 0, "drifts": 0 if ax_ is a1 else 0.45}[name]
            ax_.text(st[-1] + 60, ys[-1] + dy, name if ax_ is a1 else f"{ys[-1]:.2f}", ha="left", va="center",
                     fontsize=FS, color=cols[name])
    a1.plot([0, 3000], [0, 0], color=INK, lw=0.5, ls=(0, (4, 2)), zorder=3)
    a1.set_ylim(-1.9, 6.4); a1.set_yticks([0, 2, 4, 6]); a1.set_ylabel("errors over-reported\non clean ledgers", linespacing=1.0)
    a2.set_ylim(-0.75, 4.4); a2.set_yticks([0, 2, 4]); a2.set_ylabel("points charged\nper round", linespacing=1.0)
    for ax_, letter in ((a1, "a"), (a2, "b")):
        ax_.set_xlim(0, 3500); ax_.set_xticks([0, 1000, 2000, 3000], ["0", "1,000", "2,000", "3,000"])
        ax_.set_xlabel("training step")
        clean(ax_, None); ax_.spines["bottom"].set_bounds(0, 3000)
        tag(ax_, letter, dx=-0.2, dy=1.02)
    fig.subplots_adjust(left=0.09, right=0.995, top=0.9, bottom=0.2)
    save(fig, "fig_rl_steps")


def drift_model(n=400000, s_=0.035, seed=0):
    """One-dimensional model of joint over-reporting (appendix): h <- max(h - eta*(eps + s*xi), 0).
    Prints the simulated stationary mean against eta*s^2/(2*eps)."""
    rng = np.random.default_rng(seed)
    for eta, eps in ((0.1, 0.02), (0.1, 0.01), (0.05, 0.02)):
        xi = rng.standard_normal(n); h = 0.0; tot = 0.0
        for k in range(n):
            h = max(h - eta * (eps + s_ * xi[k]), 0.0); tot += h
        print(f"drift model eta={eta} eps={eps}: simulated mean {tot / n:.4f}, formula {eta * s_ ** 2 / (2 * eps):.4f}")


def checks():
    """Numbers quoted in the text that are computed here."""
    out = {}
    from scipy.stats import norm
    for n_pay, n_up in ((16, 400000), (512, 40000)):
        out[n_pay] = wrong_way(0.02, n_pay, n_updates=n_up)
    print("pair average at eps = 0.02 (wrong-way share, mean, sd, wrong-way share of one supervisor):",
          {k: tuple(round(x, 4) for x in v) for k, v in out.items()})
    sd1 = np.sqrt(27 * 0.05 ** 2 + 2 * 0.02 ** 2); sdp = np.sqrt(7.5 * 0.05 ** 2 + 0.02 ** 2)
    print("closed form sd, one supervisor: 16 payments %.3f, 512 payments %.3f" % (sd1 / 4, sd1 / np.sqrt(512)))
    print("closed form sd, pair average:   16 payments %.4f, 512 payments %.4f; normal wrong-way share %.4f, %.5f"
          % (sdp / 4, sdp / np.sqrt(512), norm.cdf(-0.02 / (sdp / 4)), norm.cdf(-0.02 / (sdp / np.sqrt(512)))))
    import dataclasses
    from exp9_trained import P_GENUINE, reward
    from hpo.ledger import LedgerConfig
    from hpo.trained import exact_prediction
    for e_ in (0.02, 0.2):
        hid = [exact_prediction(LedgerConfig(p_genuine=P_GENUINE), dataclasses.replace(reward("mechanism", 0.0, e_), lam=l_))["net_share"]
               for l_ in (1.0, 2.0, 4.0)]
        print("reporting charge %.2f: floor minimum at %.3f errors; pair sd %.3f (16 payments), %.4f (512); "
              "exact share hidden with no gain at shortfall weight 1, 2, 4: %s"
              % (e_, -e_ / (2 * P_GENUINE[0]), pair_sd(e_, 16), pair_sd(e_, 512), [round(float(x), 4) for x in hid]))
    for b in (0.0, 0.5, 1.0):
        print("linear-rule equilibrium, gain", b, [round(float(x), 3) for x in pm.plane_equilibrium(b)])
    for name, w_, c_ in pm.PLANE_POINTS:
        print(name, {rule: round(float(pm.plane_charges(np.array(w_), np.array(c_), rule)), 2) for rule in ("adjusted", "floor", "both")})
    runs = pm._e2e_runs()
    for v in pm.E2_VARIANTS:
        rs = [d for g in ("gain 0.5", "no gain") for d in runs.get((v, g), [])]
        print(f"{v:28s}", {k: sum(d["kind"] == k for d in rs) for k in ("count", "stall", "drift")}, "of", len(rs))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fig_theory(); fig_llm(); fig_rl_eq(); fig_rl_dyn(); fig_rl_steps()
    checks(); drift_model()
    print("written", sorted(p.name for p in OUT.glob("*.pdf")))
