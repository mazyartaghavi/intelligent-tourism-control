"""Render the four full-protection comparisons from the saved summary."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot(folder):
    with (folder / "summary.csv").open(encoding="utf-8") as stream:
        rows = {(r["setting"], r["policy"]): r for r in csv.DictReader(stream)}
    settings = ["tight", "base", "loose", "headroom"]
    names = ["50% budget", "65% budget", "80% budget", "65% + higher ceilings"]
    columns = [("rolling_g3", "Surge cost", "#176d75"),
               ("objective", "Visit replay cost", "#99501a"),
               ("served", "Visits served", "#3e5689")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.45), dpi=150)
    fig.subplots_adjust(left=.205, right=.98, top=.70, bottom=.17, wspace=.13)
    ink = "#172b40"
    fig.text(.026, .87, "Planning for simultaneous demand surges at three parks",
             size=20, color=ink, weight="bold")
    fig.text(.026, .785, "Rolling intervals vs. point planning  /  Percentage change within each capacity setting  /  2022–2025",
             size=12, color=ink)
    for j, (key, title, color) in enumerate(columns):
        ax = axes[j]
        values = [100 * (float(rows[s, "rolling-3"][key]) / float(rows[s, "point"][key]) - 1)
                  for s in settings]
        ax.set(xlim=(-6.7, 4.9), ylim=(3.55, -.55))
        ax.axhspan(2.52, 3.48, color="#edf2f7")
        ax.axvline(0, color="#8594a2", lw=1)
        ax.barh(range(4), values, height=.41, color=color)
        ax.set_title(title, size=13, color=ink, weight="bold", pad=9)
        for i, v in enumerate(values):
            direction = 1 if v >= 0 else -1
            ax.text(v + direction * .15, i, f"{v:+.2f}%", va="center",
                    ha="right" if v < 0 else "left", color=ink, fontsize=10.5)
            if j == 0:
                ax.text(-7, i, names[i], ha="right", va="center", color=ink, size=11)
        ax.set_axis_off()
    fig.text(.026, .068, "Lower cost and higher service are preferable. Visits are observed demand proxies. All allocations and costs are simulated.",
             color="#405265", size=10.5)
    fig.savefig(folder / "tradeoffs.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plot(parser.parse_args().folder)
