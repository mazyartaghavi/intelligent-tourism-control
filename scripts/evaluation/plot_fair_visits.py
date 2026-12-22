"""Generate the matched fairness comparison from the archived summary."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def plot(folder):
    with (folder / "summary.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    pairs = {}
    for row in rows:
        name, level = row["policy"].split("-F")
        pairs.setdefault((row["setting"], name), {})[int(level)] = float(row["mean_min_pct"])
    count = sum(d[90] > d[100] for d in pairs.values())
    ink, teal, rust, gray = "#162e46", "#00766d", "#ad481c", "#556b80"
    fig = plt.figure(figsize=(13, 5.8), dpi=150, facecolor="white")
    fig.text(.055, .895, "How much demand did the least-served park cover?",
             size=21, weight="bold", color=ink)
    fig.text(.055, .823, "Monthly minimum coverage, averaged over 2022–2025   /   Three parks   /   Historical replay",
             size=12, color=gray)
    ax = fig.add_axes([.085, .215, .37, .48])
    ax.set_title("Standard budget  ·  S99-P100", loc="left", size=14, weight="bold", color=ink, pad=15)
    d = pairs["base", "S99-P100"]
    ax.set(ylim=(40, 54), xlim=(-.5, 5.5))
    ax.set_xticks(range(6), [f"{i}%" for i in d])
    ax.set_yticks([40, 44, 48, 52])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xlabel("Minimum share of proportional allocation", labelpad=10, color=ink)
    ax.grid(axis="y", color="#dee5eb")
    ax.plot(range(6), list(d.values()), color=gray, lw=1.8)
    for i, (level, v) in enumerate(d.items()):
        color = teal if level == 90 else rust if level == 100 else ink
        ax.scatter(i, v, color=color, s=58, zorder=3)
        offset = -1.35 if level in (75, 100) else .8
        ax.text(i, v + offset, f"{v:.2f}%", size=10, color=color, ha="center", weight="bold")
    right = fig.add_axes([.615, .215, .335, .48])
    right.set_title("All policy and capacity pairs", loc="left", size=14, weight="bold", color=ink, pad=15)
    names = ["tight", "base", "loose", "headroom"]
    for j, setting in enumerate(names):
        diffs = sorted(d[90] - d[100] for (s, _), d in pairs.items() if s == setting)
        for i, gap in enumerate(diffs):
            right.scatter(gap, j + (i - 4) * .065, s=31, color=teal, edgecolor="white", lw=.45)
    right.set_yticks(range(4), ["50% budget", "65% budget", "80% budget", "Higher ceilings"])
    right.set(ylim=(3.5, -.5), xlim=(0, 11))
    right.grid(axis="x", color="#dee5eb")
    right.set_xlabel("90% floor minus 100% floor (percentage points)", labelpad=10, color=ink)
    for axis in (ax, right):
        axis.set_axisbelow(True)
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, pad=6, colors=ink)
    fig.text(.055, .048, f"The 90% floor gave higher average minimum coverage in {count} of {len(pairs)} comparisons. "
             "Each dot represents one matched pair.", size=11, color=ink)
    fig.savefig(folder / "coverage.png")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plot(parser.parse_args().folder)
