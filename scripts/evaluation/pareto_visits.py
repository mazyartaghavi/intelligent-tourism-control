"""Compare service floors and surge limits on matched historical quarters."""
import argparse
import csv
from math import fsum
from pathlib import Path

import numpy as np

from robust_visits import (CHANGE, OPERATING, PARKS, SETTINGS, TEST, WEIGHTS,
                           evaluate_allocation, inputs, load_panel, month,
                           solve_allocation, solve_robust)
from tourism_control.optimization.pareto import frontier_slice, nondominated

FLOORS = (0.90, 0.95, 0.975, 0.99, 1.0)
PROTECTION = (0, 0.25, 0.50, 0.75, 1.0)
GRID = [(f"S{s*100:g}-P{p*100:g}", s, p) for s in FLOORS for p in PROTECTION]
POLICIES = [("point", None, None), ("rolling-3", None, None)] + GRID
TOTALS = ("cost", "operations", "adjustment", "served", "risk", "forecast_served",
          "unused", "weighted_unmet", "acad", "shen", "grsm")


def plan(problem, radius, name, floor, protection):
    if floor is None:
        result = (solve_allocation(problem) if name == "point"
                  else solve_robust(problem, radius, 3))
        return dict(allocation=result["allocation"], service_floor="", risk_cap="", residual=0.)
    return frontier_slice(problem, radius, floor, [protection])[0]


def run(panel, *, policies=POLICIES, planner=plan):
    quarters, decisions = [], []
    for setting, fraction, multiplier in SETTINGS:
        for name, floor, protection in policies:
            previous = [0, 0, 0]
            for origin in range(TEST, 192, 3):
                history = {p: panel[p][:origin - 1] for p in PARKS}
                point, margins, typical = inputs(history, origin)
                radius = margins["rolling"]
                limits = [[multiplier * v for v in row] for row in typical]
                budget = [fraction * sum(1.1 * v for v in row) for row in typical]
                problem = dict(demand=point, capacity=limits, budget=budget,
                               initial_allocation=previous, unmet_penalty=[WEIGHTS] * 3,
                               operating_cost=[OPERATING] * 3, adjustment_cost=CHANGE)
                result = planner(problem, radius, name, floor, protection)
                x = np.array(result["allocation"])
                actual = [[panel[p][t] for p in PARKS] for t in range(origin, origin + 3)]
                scores = evaluate_allocation(dict(problem, demand=limits), x,
                                             realized_demand=actual)
                if not scores["feasible"]:
                    raise ArithmeticError("infeasible reservation")
                upper = np.array(point) + radius
                risk = float((np.maximum(upper - x, 0) * WEIGHTS).sum())
                service = np.minimum(actual, x).sum(axis=0)
                key = dict(setting=setting, policy=name, origin=month(origin))
                quarters.append(dict(**key, service_floor=result["service_floor"],
                                     risk_cap=result["risk_cap"],
                                     cost=scores["operating_cost"] + scores["adjustment_cost"],
                                     operations=scores["operating_cost"],
                                     adjustment=scores["adjustment_cost"],
                                     served=scores["served"], risk=risk,
                                     forecast_served=float(np.minimum(point, x).sum()),
                                     unused=scores["unused_service"],
                                     weighted_unmet=scores["weighted_unmet"],
                                     acad=service[0], shen=service[1], grsm=service[2],
                                     residual=max(result["residual"], scores["max_constraint_violation"])))
                for t in range(3):
                    for i, park in enumerate(PARKS):
                        decisions.append(dict(**key, target=month(origin + t), park=park,
                                              forecast=point[t][i], upper=upper[t, i],
                                              local_limit=limits[t][i], shared_limit=budget[t],
                                              previous=previous[i] if not t else x[t - 1, i],
                                              assigned=x[t, i], visits=actual[t][i]))
                previous = x[-1].tolist()
    return quarters, decisions


def summarize(quarters):
    for setting, _, _ in SETTINGS:
        rows = []
        for name, floor, protection in POLICIES:
            group = [q for q in quarters if q["setting"] == setting and q["policy"] == name]
            if len(group) != 16:
                raise ValueError("incomplete quarterly history")
            totals = {k: round(fsum(q[k] for q in group), 6) for k in TOTALS}
            rows.append(dict(setting=setting, policy=name, service_fraction=floor,
                             protection=protection, **totals,
                             max_residual=max(q["residual"] for q in group)))
        for key, metric in (("planning_front", "forecast_served"), ("replay_front", "served")):
            flags = nondominated([(r["cost"], r[metric], r["risk"]) for r in rows])
            for row, flag in zip(rows, flags):
                row[key] = flag
        yield from rows


def choices(summary):
    """Retrospective screens applied only after constructing the replay fronts."""
    for setting, _, _ in SETTINGS:
        group = [r for r in summary if r["setting"] == setting]
        point = next(r for r in group if r["policy"] == "point")
        safe = [r for r in group if r["replay_front"] and r["risk"] <= point["risk"]]
        for rule in ("cost_plus_2pct", "all_parks_gain"):
            if rule == "cost_plus_2pct":
                pool = [r for r in safe if r["cost"] <= 1.02 * point["cost"]]
                pick = min(pool, key=lambda r: (-r["served"], r["cost"], r["risk"]))
            else:
                pool = [r for r in safe if all(r[k] > point[k] for k in ("acad", "shen", "grsm"))]
                if not pool:
                    yield dict(setting=setting, rule=rule, policy="none", eligible=0)
                    continue
                pick = min(pool, key=lambda r: (r["cost"], -r["served"], r["risk"]))
            yield dict(setting=setting, rule=rule, policy=pick["policy"], eligible=len(pool),
                       **{k + "_pct": 100 * (pick[k] / point[k] - 1)
                          for k in ("cost", "served", "risk")},
                       **{k + "_delta": pick[k] - point[k] for k in ("served", "acad", "shen", "grsm")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    quarters, decisions = run(load_panel())
    summary = list(summarize(quarters))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("summary", summary), ("quarters", quarters), ("decisions", decisions),
                       ("choices", list(choices(summary))),
                       ("front", [r for r in summary if r["replay_front"]])):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            fields = list(dict.fromkeys(k for row in rows for k in row))
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(float(v), 6) if isinstance(v, float)
                                 and "residual" not in k else v for k, v in row.items()})


if __name__ == "__main__":
    main()
