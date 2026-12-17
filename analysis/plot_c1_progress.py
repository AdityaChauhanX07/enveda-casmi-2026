"""Public and private MRR@25 of my own pipeline (C1) at each milestone, read from results/kaggle_submissions.csv.

Writes docs/images/c1_progress.png. Run: python analysis/plot_c1_progress.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images" / "c1_progress.png"

# Submission number and label of each milestone; every step builds on the one before.
STEPS = [
    (8, "C1\nbase pipeline"),
    (10, "+ spec2mol"),
    (11, "documentation weight\nout, NP bonus in"),
    (16, "+ COCONUT,\nfragments"),
    (26, "+ larger lists,\nS2 scorer"),
]
TEXT, MUTED, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
PUBLIC, PRIVATE = "#257de0", "#f47230"


def main() -> None:
    rows = {int(r["n"]): r for r in csv.DictReader(open(ROOT / "results" / "kaggle_submissions.csv"))}
    pub = [float(rows[n]["public_score"]) for n, _ in STEPS]
    pri = [float(rows[n]["private_score"]) for n, _ in STEPS]
    x = list(range(len(STEPS)))

    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.09, right=0.84, top=0.80, bottom=0.17)

    for y, color in ((pub, PUBLIC), (pri, PRIVATE)):
        ax.plot(x, y, color=color, lw=2, marker="o", ms=6.5, mec=SURFACE, mew=1.5, zorder=3)

    ax.text(x[-1] + 0.12, pub[-1], f"Public {pub[-1]:.3f}", color=TEXT, va="center", fontsize=10)
    ax.text(x[-1] + 0.12, pri[-1], f"Private {pri[-1]:.3f}", color=TEXT, va="center", fontsize=10)
    ax.text(x[0], pub[0] + 0.009, f"{pub[0]:.3f}", color=MUTED, ha="center", fontsize=9)
    ax.text(x[0], pri[0] - 0.009, f"{pri[0]:.3f}", color=MUTED, ha="center", va="top", fontsize=9)

    ax.set_xticks(x, [label for _, label in STEPS], fontsize=9, color=MUTED)
    ax.set_xlim(-0.35, len(STEPS) - 0.65)
    ax.set_ylim(0.20, 0.38)
    ax.set_yticks([0.20, 0.25, 0.30, 0.35])
    ax.tick_params(axis="y", labelsize=9, colors=MUTED, length=0)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.set_ylabel("MRR@25", fontsize=9, color=MUTED)

    gain_pub = pub[-1] / pub[0] - 1
    gain_pri = pri[-1] / pri[0] - 1
    fig.text(0.09, 0.93, "My own pipeline (C1): leaderboard score by milestone", fontsize=13, color=TEXT,
             fontweight="bold")
    fig.text(0.09, 0.865, f"Submissions {STEPS[0][0]} to {STEPS[-1][0]}, Nov 16 to 19. "
             f"Public +{gain_pub:.0%}, private +{gain_pri:.0%} from first to last.", fontsize=9.5, color=MUTED)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=SURFACE)
    print(f"wrote {OUT.relative_to(ROOT)}: public {pub}, private {pri}")


if __name__ == "__main__":
    main()
