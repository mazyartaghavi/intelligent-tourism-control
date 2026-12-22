"""Replay monthly reservation floors over a common robust policy grid."""
import argparse
import csv
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import mean

from pareto_visits import PARKS, frontier_slice, load_panel, run

LEVELS = (0, 25, 50, 75, 90, 100)
POLICIES = [(f"S{s}-P{p}-F{a}", s / 100, p / 100)
            for s in (95, 99, 100) for p in (50, 75, 100) for a in LEVELS]


def fraction(name):
    return int(name.split("-F")[1]) / 100


def plan(problem, radius, name, floor, protection):
    return frontier_slice(problem, radius, floor, [protection],
                          fairness_fraction=fraction(name))[0]


def coverage(rows):
    """Annotate monthly reservations and measure realized demand coverage."""
    months = defaultdict(list)
    for row in rows:
        months[row["target"]].append(row)
    minima, gaps = [], []
    for batch in months.values():
        if len(batch) != len(PARKS) or {d["park"] for d in batch} != set(PARKS):
            raise ValueError("incomplete monthly park panel")
        eligible = [min(d["forecast"], d["local_limit"]) for d in batch]
        ratio = min(1., batch[0]["shared_limit"] / sum(eligible)) if sum(eligible) else 0.
        rates = []
        for d, amount in zip(batch, eligible):
            d["minimum"] = fraction(d["policy"]) * amount * ratio
            if d["assigned"] + 1e-7 < d["minimum"]:
                raise ArithmeticError("monthly reservation below required minimum")
            d["served"] = min(d["assigned"], d["visits"])
            if d["visits"]:
                rates.append(d["served"] / d["visits"])
        if rates:
            minima.append(min(rates))
            gaps.append(max(rates) - min(rates))
    return dict(mean_min_pct=100 * mean(minima), worst_pct=100 * min(minima),
                mean_gap_pp=100 * mean(gaps), months_below_half=sum(m < .5 for m in minima))


def efficient(row, group):
    """Minimize cost and shortage, maximize service and mean minimum coverage."""
    def vector(r):
        return r["cost"], r["risk"], -r["served"], -r["mean_min_pct"]
    target = vector(row)
    return not any(vector(other) != target and all(a <= b for a, b in zip(vector(other), target))
                   for other in group)


def summarize(quarters, decisions):
    q, d = defaultdict(list), defaultdict(list)
    for rows, index in ((quarters, q), (decisions, d)):
        for row in rows:
            index[row["setting"], row["policy"]].append(row)
    results = []
    for (setting, name), batch in q.items():
        cells = d[setting, name]
        if len(batch) != 16 or len(cells) != 144:
            raise ValueError("incomplete replay")
        metrics = coverage(cells)
        totals = {key: fsum(r[key] for r in batch) for key in
                  ("cost", "served", "risk", "acad", "shen", "grsm", "unused")}
        result = dict(setting=setting, policy=name, floor_pct=round(100 * fraction(name)),
                      **totals, **metrics, max_residual=max(r["residual"] for r in batch))
        results.append(rounded(result))
    for row in results:
        row["front"] = efficient(row, [r for r in results if r["setting"] == row["setting"]])
    return results


def rounded(row):
    return {k: round(float(v), 6) if isinstance(v, float) and "residual" not in k else v
            for k, v in row.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    quarters, decisions = run(load_panel(), policies=POLICIES, planner=plan)
    summary = summarize(quarters, decisions)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("summary", summary), ("front", [r for r in summary if r["front"]]),
                       ("quarters", quarters), ("decisions", decisions)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(map(rounded, rows))


if __name__ == "__main__":
    main()
