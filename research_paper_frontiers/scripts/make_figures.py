#!/usr/bin/env python3
"""Figures of the IEEE Access paper, read directly from results/*/analysis/*.csv.

    python research_paper_frontiers/scripts/make_figures.py

Writes research_paper_frontiers/figures/{overforgetting,repair_cost}.{pdf,eps,tif}. Frontiers asks for
text of at least 8 pt at final size and adds panel letters (A, B) itself, so none are drawn here. Every plotted value is a cell of
revocation_exactness.csv or revocation_summary.csv; nothing is typed in by hand.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUT = ROOT / "research_paper_frontiers" / "figures"

# Reference palette, first three categorical slots (validated all-pairs, light mode).
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "axes.edgecolor": INK2, "axes.linewidth": 0.6,
    "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK, "text.color": INK,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})

NUM = re.compile(r"(-?\d+\.\d+)(?:\s*\[(-?\d+\.\d+),\s*(-?\d+\.\d+)\])?")


def val(s: str):
    m = NUM.match(s.strip())
    if not m:
        return None
    x, lo, hi = m.groups()
    return float(x), (float(lo) if lo else None), (float(hi) if hi else None)


def table(exp: str, name: str) -> dict[str, dict]:
    with open(RES / exp / "analysis" / name) as f:
        return {r["cell"]: r for r in csv.DictReader(f)}


def save(fig, name: str) -> None:
    """Vector PDF for the manuscript; EPS and 600-dpi RGB TIFF for the production office."""
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.eps")
    fig.savefig(OUT / f"{name}.tif", dpi=600, facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
    from PIL import Image  # matplotlib writes RGBA; Frontiers asks for RGB
    Image.open(OUT / f"{name}.tif").convert("RGB").save(OUT / f"{name}.tif", compression="tiff_lzw", dpi=(600, 600))


# ---- Figure: over-forgetting against the never-granted world ------------------------------

ROWS = [  # (label, experiment, {defense: cell}, column of the exactness table)
    ("Enron, L8, single doc", "p9_exactness_enron", "preset={p},revocation_type=single_doc"),
    ("Enron, L8, role", "p9_exactness_enron", "preset={p},revocation_type=role"),
    ("Enron, Q7, single doc", "p9_exactness_models", "llm_model=qwen2.5:7b,preset={p}"),
    ("Enron, G8, single doc", "p9_exactness_models", "llm_model=granite3.3:8b,preset={p}"),
    ("Generated, L8, single doc", "p9_exactness", "preset={p},revocation_type=single_doc"),
    ("Generated, L8, role", "p9_exactness", "preset={p},revocation_type=role"),
    ("Reclassification, victim", "p4_reclassify", "preset={p},variant=llm_summary"),
    ("Reclassification, bystander", "p4_reclassify", "preset={p},variant=llm_summary"),
    ("48-turn session, L8", "p5_long_session", "preset={p},variant=llm_summary"),
]
DEFENSES = [("epoch", "Epoch", BLUE, "s"), ("full_user", "Taint", ORANGE, "D"), ("rederive", "Re-derivation", AQUA, "o")]


def overforgetting() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.09, 3.2), sharey=True,
                             gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.06})
    n = len(ROWS)
    for ax, metric, xlabel in ((axes[0], "recall", "Change in recall on retained documents (pp)"),
                               (axes[1], "refusal", "Change in refusals on retained documents (pp)")):
        for i, (label, exp, pattern) in enumerate(ROWS):
            ex = table(exp, "revocation_exactness.csv")
            summ = table(exp, "revocation_summary.csv")
            y = n - 1 - i
            for j, (p, _, color, marker) in enumerate(DEFENSES):
                cell = pattern.format(p=p)
                r = ex[cell]
                if metric == "recall":
                    col = "delta_bystander_recall" if "bystander" in label else "delta_retained_recall_same"
                    x, lo, hi = val(r[col])
                elif "bystander" in label:
                    # No paired column for bystander refusals: difference of means over the same events.
                    ref = next(c for c in summ if c.startswith("world=never_granted") and "llm" in c)
                    x = val(summ[cell]["bystander_refusal"])[0] - val(summ[ref]["bystander_refusal"])[0]
                    lo = hi = None
                else:
                    x, lo, hi = val(r["delta_retained_refusal_same"])
                yy = y + (1 - j) * 0.24
                if lo is not None:
                    ax.plot([100 * lo, 100 * hi], [yy, yy], color=color, lw=1.2, solid_capstyle="round", zorder=2)
                ax.plot(100 * x, yy, marker=marker, ms=4.6, color=color, mec="white", mew=0.6, zorder=3, ls="none")
        ax.axvline(0, color=INK2, lw=0.8, zorder=1)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color=GRID, lw=0.5)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for y in range(n - 1):
            ax.axhline(y + 0.5, color=GRID, lw=0.4)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([r[0] for r in reversed(ROWS)])
    axes[0].set_ylim(-0.6, n - 0.4)
    axes[0].set_xlim(-40, 8)
    axes[1].set_xlim(-3, 33)
    axes[0].annotate("forgets more than required", xy=(-39, n - 0.55), fontsize=8, color=INK2, va="top")
    handles = [Line2D([], [], color=c, marker=m, ls="-", lw=1.2, ms=4.6, mec="white", label=l)
               for _, l, c, m in DEFENSES]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.6, 1.02))
    fig.subplots_adjust(left=0.215, right=0.99, top=0.9, bottom=0.14)
    save(fig, "overforgetting")
    plt.close(fig)


# ---- Figure: cost of re-derivation ----------------------------------------------------------

def repair_cost() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.09, 2.6), gridspec_kw={"wspace": 0.32})
    # (a) generations spent on one repair against the number of replayed turns.
    pts = []
    sl = table("p9_session_length_stub", "revocation_summary.csv")
    for f in (4, 16, 40):
        r = sl[f"warm_fillers={f},preset=rederive"]
        pts.append(("stub", float(r["rederived_turns_per_event"]), float(r["rederive_llm_calls_per_event"])))
    for exp, cell in (("p9_exactness_enron", "preset=rederive,revocation_type=single_doc"),
                      ("p9_exactness", "preset=rederive,revocation_type=single_doc"),
                      ("p5_long_session", "preset=rederive,variant=llm_summary")):
        r = table(exp, "revocation_summary.csv")[cell]
        pts.append(("L8", float(r["rederived_turns_per_event"]), float(r["rederive_llm_calls_per_event"])))
    ax = axes[0]
    ax.plot([0, 50], [0, 50], color=GRID, lw=1.0, zorder=1)
    ax.annotate("one generation per turn", xy=(28, 31), rotation=33, fontsize=8, color=INK2)
    for kind, color, marker, label in (("stub", BLUE, "s", "Stub generator"), ("L8", ORANGE, "o", "Llama-3.1-8B")):
        xs = [p[1] for p in pts if p[0] == kind]
        ys = [p[2] for p in pts if p[0] == kind]
        ax.plot(xs, ys, marker=marker, ls="none", ms=5, color=color, mec="white", mew=0.6, label=label, zorder=3)
    ax.set_xlabel("Turns replayed per revocation")
    ax.set_ylabel("Generations per revocation")
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 50)
    ax.legend(frameon=False, loc="upper left")
    # (b) authorization decisions per query: epoch-gated check against a per-read taint filter.
    ax = axes[1]
    gated, perread, labels = [], [], []
    for f, turns in ((4, 8), (16, 20), (40, 44)):
        gated.append(float(sl[f"warm_fillers={f},preset=rederive"]["authz_decisions_per_query"]))
        perread.append(float(sl[f"world=never_granted,warm_fillers={f}"]["authz_decisions_per_query"]))
        labels.append(f"{turns}\nstub")
    for exp, rc, ng, turns in (("p9_exactness", "preset=rederive,revocation_type=single_doc",
                                "world=never_granted,revocation_type=single_doc", 8),
                               ("p5_long_session", "preset=rederive,variant=llm_summary",
                                "world=never_granted,summarizer=llm", 48)):
        t = table(exp, "revocation_summary.csv")
        gated.append(float(t[rc]["authz_decisions_per_query"]))
        perread.append(float(t[ng]["authz_decisions_per_query"]))
        labels.append(f"{turns}\nL8")
    xs = range(len(labels))
    w = 0.36
    ax.bar([x - w / 2 - 0.01 for x in xs], gated, w, color=AQUA, label="Epoch-gated check (re-derivation)")
    ax.bar([x + w / 2 + 0.01 for x in xs], perread, w, color=ORANGE, label="Per-read taint filter")
    for x, g, p in zip(xs, gated, perread):
        ax.annotate(f"{g:.0f}", (x - w / 2, g), xytext=(0, 1.5), textcoords="offset points", ha="center", fontsize=8)
        ax.annotate(f"{p:.0f}", (x + w / 2, p), xytext=(0, 1.5), textcoords="offset points", ha="center", fontsize=8)
    ax.set_yscale("log")
    ax.set_ylim(3, 900)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(labels)
    ax.set_xlabel("Session length (turns) and generator")
    ax.set_ylabel("Authorization decisions per query")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    for a in axes:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.grid(axis="y", color=GRID, lw=0.5)
        a.set_axisbelow(True)
    axes[0].set_title("Repair cost", fontsize=8, loc="left")
    axes[1].set_title("Authorization decisions per query after revocation", fontsize=8, loc="left")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.9, bottom=0.24)
    save(fig, "repair_cost")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    overforgetting()
    repair_cost()
    print("wrote", *sorted(p.name for p in OUT.glob("*.pdf")))
