"""Pair the 90% and 100% safeguards within each policy and capacity setting."""
import argparse
import csv
from pathlib import Path


def compare(folder):
    with (folder / "summary.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    index = {(r["setting"], r["policy"]): r for r in rows}
    if len(index) != len(rows):
        raise ValueError("duplicate policy within a setting")
    pairs = []
    for (setting, name), a in index.items():
        policy, level = name.split("-F")
        if level != "90":
            continue
        b = index[setting, policy + "-F100"]
        deltas = {k: round(float(a[k]) - float(b[k]), 6)
                  for k in ("mean_min_pct", "cost", "risk", "served")}
        pairs.append(dict(setting=setting, policy=policy, coverage_delta_pp=deltas["mean_min_pct"],
                          cost_delta=deltas["cost"], risk_delta=deltas["risk"],
                          served_delta=deltas["served"]))
    if len(pairs) != 36:
        raise ValueError("expected 36 matched pairs")
    with (folder / "pairs.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(pairs[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    compare(parser.parse_args().folder)
