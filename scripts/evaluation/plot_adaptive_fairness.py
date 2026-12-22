"""Visualize policy performance and the actual sequence of floor choices."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def plot(folder):
    def read(name):
        with (folder / name).open(encoding="utf-8") as stream:
            return [r for r in csv.DictReader(stream) if r["split"] == "2022-25"]

    scores = {(r["setting"], r["policy"]): float(r["mean_return"]) for r in read("summary.csv")}
    actions = read("quarters.csv")
    names = ["tight", "base", "loose", "headroom"]
    labels = ["50% budget", "65% budget", "80% budget", "Higher ceilings"]
    ink, gray, red, teal = "#142e46", "#466279", "#aa4924", "#00766c"
    fig = plt.figure(figsize=(13, 5.6), dpi=150, facecolor="white")
    fig.text(.045, .885, "Can a learned fairness rule outperform a fixed 90% floor?",
             fontsize=20, color=ink, weight="bold")
    fig.text(.045, .81, "Three parks   /   2022–2025 historical replay   /   Higher annual return is better",
             fontsize=12, color=gray)
    ax = fig.add_axes([.15, .23, .45, .43])
    ax.set_title("Annual return minus the fixed rule", loc="left", pad=18, color=ink,
                 weight="bold", fontsize=13)
    ax.axvline(0, color=gray, lw=1)
    ax.set_xlim(-.045, .026)
    ax.set_ylim(3.55, -.55)
    for j, setting in enumerate(names):
        for policy, color, offset in [("adaptive", red, -.16), ("hindsight", teal, .16)]:
            delta = scores[setting, policy] - scores[setting, "F90"]
            ax.barh(j + offset, delta, height=.25, color=color)
            ax.text(delta + (.001 if delta >= 0 else -.001), j + offset, f"{delta:+.4f}",
                    ha="left" if delta >= 0 else "right", va="center", size=10.5, color=color)
    ax.set_yticks(range(4), labels)
    ax.set_xticks([])
    ax.tick_params(length=0, colors=ink, labelsize=11)
    ax.spines[:].set_visible(False)
    fig.text(.165, .157, "Learned controller", color=red, weight="bold", size=11)
    fig.text(.377, .157, "Hindsight ceiling", color=teal, weight="bold", size=11)
    grid = fig.add_axes([.655, .23, .305, .43])
    grid.set_title("Floors chosen by the controller", loc="left", pad=18, color=ink,
                   weight="bold", fontsize=13)
    grid.set_xlim(0, 4)
    grid.set_ylim(4, 0)
    colors = {50: "#e9f1f7", 75: "#b2d2e2", 90: "#245779", 100: "#102e46"}
    for j, setting in enumerate(names):
        for q in range(4):
            choices = {int(r["action"]) for r in actions if r["setting"] == setting
                       and r["policy"] == "adaptive" and int(r["quarter"]) == q+1}
            if len(choices) != 1:
                raise ValueError("annual schedules differ")
            a = choices.pop()
            grid.add_patch(Rectangle((q+.025, j+.04), .95, .92, color=colors[a]))
            grid.text(q+.5, j+.5, f"{a}%", ha="center", va="center", weight="bold",
                      color=ink if a < 90 else "white", size=12)
    grid.set_xticks([.5, 1.5, 2.5, 3.5], ["Q1", "Q2", "Q3", "Q4"])
    grid.tick_params(length=0, pad=9, colors=ink, labelsize=11)
    grid.set_yticks([])
    grid.spines[:].set_visible(False)
    fig.text(.045, .055, "Each row shows one capacity setting. The learned schedule repeated each year. "
             "Hindsight uses future visits and is a diagnostic limit.", size=10.5, color=gray)
    fig.savefig(folder / "policy.png")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plot(parser.parse_args().folder)
