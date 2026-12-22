"""Plot annual return differences with a shared scale across four replays."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


def plot(folder):
    with (folder / "summary.csv").open(encoding="utf-8") as stream:
        scores = {(r["scenario"], r["setting"], r["policy"]): float(r["mean_return"])
                  for r in csv.DictReader(stream)}
    ink = "#152e43"
    cmap = LinearSegmentedColormap.from_list("change", ["#983b21", "#f7f8fa", "#006157"])
    fig = plt.figure(figsize=(13, 8), dpi=140, facecolor="white")
    fig.text(.04, .925, "When does adapting to demand shifts help?", fontsize=22,
             color=ink, weight="bold")
    fig.text(.04, .87, "Change in mean annual return versus the fixed 90% floor. "
             "Positive values favor the learned policy.", color=ink, size=12)
    scenarios = [("early", "2019–2021   /   Recorded visits"),
                 ("recent", "2022–2025   /   Recorded visits"),
                 ("down20", "2022–2025   /   Simulated 20% decrease"),
                 ("up20", "2022–2025   /   Simulated 20% increase")]
    for i, (case, title) in enumerate(scenarios):
        ax = fig.add_axes([.126 + .48 * (i % 2), .532 - .36 * (i // 2), .347, .226])
        ax.set_title(title, loc="left", pad=10, fontsize=12, color=ink, weight="bold")
        grid = [[scores[case, setting, p] - scores[case, setting, "F90"]
                 for p in ("static", "rolling", "mix", "guarded")]
                for setting in ("tight", "base", "loose", "headroom")]
        ax.imshow(grid, vmin=-.055, vmax=.055, cmap=cmap, aspect="auto")
        ax.set_xticks(range(4), ["Static", "Rolling", "+ park mix", "Guarded"])
        ax.set_yticks(range(4), ["50% budget", "65% budget", "80% budget", "Higher ceilings"])
        ax.tick_params(length=0, pad=7, colors=ink, labelsize=10)
        ax.spines[:].set_visible(False)
        for j, row in enumerate(grid):
            for k, d in enumerate(row):
                value = "Tie" if abs(d) < 1e-9 else f"{d:+.5f}"
                ax.text(k, j, value, ha="center", va="center", size=10,
                        color="white" if abs(d) > .031 else ink)
    fig.text(.04, .078, "Static and rolling models share the same training years. "
             "The guarded policy uses a fixed floor when training support is limited.", size=11, color=ink)
    fig.text(.04, .035, "The two stress scenarios scale visits from 2021 onward. "
             "All service allocations and costs are simulated.", size=10, color="#476177")
    fig.savefig(folder / "returns.png")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plot(parser.parse_args().folder)
