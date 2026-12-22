"""Plot the standard-setting replay front and the selected policy's annual effects."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm


def plot(folder):
    def base(filename):
        with (folder / filename).open(encoding="utf-8") as stream:
            return [r for r in csv.DictReader(stream) if r["setting"] == "base"]

    front = base("front.csv")
    point = next(r for r in front if r["policy"] == "point")
    choice = next(r["policy"] for r in base("choices.csv") if r["rule"] == "all_parks_gain")
    quarters = base("quarters.csv")

    def coordinates(row):
        return (100 * (float(row["cost"]) / float(point["cost"]) - 1),
                (float(row["served"]) - float(point["served"])) / 1000,
                100 * (float(row["risk"]) / float(point["risk"]) - 1))

    points = {r["policy"]: coordinates(r) for r in front}
    x, y, risk = zip(*sorted(set(points.values())))
    ink, green = "#142e46", "#03786c"
    fig = plt.figure(figsize=(13, 6.2), dpi=150, facecolor="white")
    fig.text(.055, .906, "The cost of serving more visits under uncertainty",
             fontsize=22, color=ink, weight="bold")
    fig.text(.055, .847, "Three parks, 2022–2025    /    Change from point planning    /    65% shared capacity budget",
             fontsize=12, color="#41596d")
    ax = fig.add_axes([.095, .29, .46, .45])
    ax.set_title("25 distinct Pareto outcomes", loc="left", weight="bold", fontsize=14, color=ink, pad=12)
    ax.grid(color="#e3e9ed", lw=.7)
    ax.set_axisbelow(True)
    ax.axvline(0, color="#7990a1", lw=1)
    ax.axhline(0, color="#7990a1", lw=1)
    dots = ax.scatter(x, y, c=risk, cmap="BrBG_r", norm=TwoSlopeNorm(0, -1, 6),
                      s=72, edgecolors="#405169", linewidths=.55, zorder=3)
    ax.set(xlim=(-12, 4), ylim=(-3750, 1150), xlabel="Operating and adjustment cost change (%)",
           ylabel="Change in visits served (thousands)")
    for name, label, offset in [("point", "Point plan", (-110, 2)), (choice, choice, (-114, 18))]:
        a, b, _ = points[name]
        ax.scatter(a, b, facecolors="none", edgecolors=ink, s=155, linewidths=1.5, zorder=4)
        ax.annotate(label, (a, b), xytext=offset, textcoords="offset points", weight="bold",
                    color=ink, arrowprops=dict(arrowstyle="-", color=ink, shrinkB=6))
    bar = fig.colorbar(dots, cax=fig.add_axes([.116, .135, .41, .022]), orientation="horizontal",
                       ticks=[-1, 0, 2, 4, 6])
    bar.outline.set_visible(False)
    bar.set_label("Worst-case weighted shortage change (%)   ·   Lower is better", fontsize=10)
    right = fig.add_axes([.666, .29, .29, .45])
    right.set_title(f"{choice} vs. point plan", loc="left", weight="bold", fontsize=14, color=ink, pad=12)
    years = list(range(2022, 2026))
    def annual(name, year):
        return sum(float(q["served"]) for q in quarters
                   if q["policy"] == name and q["origin"].startswith(str(year)))
    gains = [annual(choice, year) - annual("point", year) for year in years]
    right.barh(range(4), gains, color=green, height=.55)
    right.set_yticks(range(4), years)
    right.set_xlim(0, max(gains) * 1.45)
    right.set_xticks([])
    right.invert_yaxis()
    for i, gain in enumerate(gains):
        right.text(gain + 4500, i, f"{gain:+,.0f}", va="center", color=ink, weight="bold", size=11)
    right.set_xlabel("Additional visit equivalents served", labelpad=10)
    for axis in (ax, right):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, pad=5, colors=ink)
    fig.text(.665, .139, f"{sum(gains):+,.0f} visits over four years", fontsize=13, weight="bold", color=green)
    fig.text(.665, .092, "Simulated allocations using recorded visits.", fontsize=10, color=ink)
    fig.savefig(folder / "front.png")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    plot(parser.parse_args().folder)
