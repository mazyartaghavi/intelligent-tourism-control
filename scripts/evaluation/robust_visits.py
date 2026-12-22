"""Matched quarterly allocation backtest on the archived monthly visit panel."""
import argparse
import csv
import sys
from pathlib import Path
from statistics import median

import numpy as np

from visit_intervals import PARKS, ROOT, TEST, load_panel, month, predict

sys.path.insert(0, str(ROOT / "src"))
from tourism_control.optimization.linear import evaluate_allocation, solve_allocation
from tourism_control.optimization.robust import solve_robust, stress_loss

# Fractions always reference the original ceilings, even in the headroom test.
SETTINGS = (("tight", 0.50, 1.1), ("base", 0.65, 1.1),
            ("loose", 0.80, 1.1), ("headroom", 0.65, 1.5))
MODES = ("fixed", "rolling")
POLICIES = [("point", 0)] + [(mode, g) for mode in MODES for g in (1, 2, 3)]
WEIGHTS = [5, 3, 1.5]
OPERATING = [0.8, 0.85, 0.9]
CHANGE = [0.35] * 3


def inputs(history, origin):
    """Only observations available at decision time enter this function."""
    typical = [[median(history[p][i % 12:108:12]) for p in PARKS]
              for i in range(origin, origin + 3)]
    radii = {}
    for mode in MODES:
        forecasts = [list(predict(history[p], origin, mode == "rolling")) for p in PARKS]
        point = [[site[h][0] for site in forecasts] for h in range(3)]
        radii[mode] = [[site[h][2] - site[h][0] for site in forecasts] for h in range(3)]
    return point, radii, typical


def run(panel):
    records, decisions = [], []
    for setting, fraction, multiplier in SETTINGS:
        for mode, gamma in POLICIES:
            previous = [0, 0, 0]
            for origin in range(TEST, 192, 3):
                history = {p: panel[p][:origin - 1] for p in PARKS}
                point, radii, typical = inputs(history, origin)
                limits = [[multiplier * visits for visits in row] for row in typical]
                problem = dict(demand=point, capacity=limits, initial_allocation=previous,
                               budget=[fraction * sum(1.1 * v for v in row) for row in typical],
                               unmet_penalty=[WEIGHTS] * 3, operating_cost=[OPERATING] * 3,
                               adjustment_cost=CHANGE)
                if gamma:
                    solution = solve_robust(problem, radii[mode], gamma)
                else:
                    solution = solve_allocation(problem)
                x = solution["allocation"]
                observed = [[panel[p][i] for p in PARKS] for i in range(origin, origin + 3)]
                physical = dict(problem, demand=limits)
                result = evaluate_allocation(physical, x, realized_demand=observed)
                if not result["feasible"]:
                    raise ArithmeticError("infeasible allocation")
                key = dict(setting=setting, policy=mode if not gamma else f"{mode}-{gamma}",
                           origin=month(origin))
                costs = result["operating_cost"] + result["adjustment_cost"]
                stress = {}
                for calibration in MODES:
                    for g in (1, 2, 3):
                        loss = stress_loss(np.array(point), np.array(radii[calibration]),
                                           np.array(problem["unmet_penalty"]), np.array(x), g)
                        stress[f"{calibration}_g{g}"] = float(loss.sum() + costs)
                metrics = {k: result[k] for k in ("objective", "served", "unmet", "unused_service",
                                                  "weighted_unmet", "operating_cost", "adjustment_cost")}
                records.append(dict(**key, **metrics, **stress,
                                    violation=result["max_constraint_violation"]))
                for t in range(3):
                    for i, park in enumerate(PARKS):
                        decisions.append(dict(**key, target=month(origin + t), park=park,
                                              point=point[t][i], fixed_radius=radii["fixed"][t][i],
                                              rolling_radius=radii["rolling"][t][i],
                                              ceiling=limits[t][i], shared_limit=problem["budget"][t],
                                              previous=previous[i] if not t else x[t - 1][i],
                                              assigned=x[t][i], observed=observed[t][i]))
                previous = x[-1]
    return records, decisions


def summarize(records):
    for setting, fraction, multiplier in SETTINGS:
        for policy in dict.fromkeys(r["policy"] for r in records):
            group = [r for r in records if r["setting"] == setting and r["policy"] == policy]
            totals = {k: sum(r[k] for r in group) for k in group[0]
                      if k not in ("setting", "policy", "origin", "violation")}
            yield dict(setting=setting, fraction=fraction, multiplier=multiplier, policy=policy, **totals,
                       max_violation=max(r["violation"] for r in group))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    records, decisions = run(load_panel())
    summary = list(summarize(records))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("summary", summary), ("quarters", records), ("decisions", decisions)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 6) if isinstance(v, float) and "violation" not in k else v
                                 for k, v in row.items()})


if __name__ == "__main__":
    main()
