"""Train adaptive park reservation floors and replay frozen policies."""
import argparse
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import mean

import numpy as np

from robust_visits import CHANGE, OPERATING, PARKS, SETTINGS, WEIGHTS, load_panel
from tourism_control.control.fair_q import ACTIONS, choose, fit
from tourism_control.optimization.pareto import frontier_slice, proportional_entitlement

TRAIN = range(2010, 2019)
SPLITS = {"2019-21": range(2019, 2022), "2022-25": range(2022, 2026)}
DISCOUNT = .95


def calibrate(history):
    """Nine years of monthly observations, with all three parks kept together."""
    if history.shape != (9, 12, 3):
        raise ValueError("expected nine calibration years")
    typical = np.median(history, axis=0)
    errors = np.abs(np.diff(history, axis=0)).reshape(-1, 3)
    radius = np.sort(errors, axis=0)[87]  # ceil(.90 * (96 + 1)) = 88
    cutoffs = np.median(history.reshape(9, 4, 9).sum(axis=2), axis=0)
    return typical, radius, cutoffs


def menu(forecast, limits, budgets, radius):
    """Candidate plans have a common reference start. Score true carryover separately."""
    problem = dict(demand=forecast.tolist(), capacity=limits.tolist(), budget=budgets.tolist(),
                   unmet_penalty=[WEIGHTS] * 3, operating_cost=[OPERATING] * 3,
                   adjustment_cost=CHANGE, initial_allocation=[0] * 3)
    candidates = {}
    for action in ACTIONS:
        solution = frontier_slice(problem, [radius.tolist()] * 3, .99, [1],
                                  fairness_fraction=action / 100)[0]
        candidates[action] = np.array(solution["allocation"])
    return candidates


def score(x, prior, visits, forecast, radius, budgets):
    served = np.minimum(x, visits)
    rates = np.divide(served, visits, out=np.ones_like(x), where=visits > 0)
    coverage = rates.min(axis=1).mean()
    cost = (x * OPERATING + np.abs(np.diff(np.vstack([prior, x]), axis=0)) * CHANGE).sum()
    upper = forecast + radius
    risk = (np.maximum(upper - x, 0) * WEIGHTS).sum()
    reward = (.5 * coverage + .25 * served.sum() / visits.sum()
              - .125 * cost / budgets.sum() - .125 * risk / (upper * WEIGHTS).sum())
    return dict(reward=float(reward), coverage_pct=float(100 * coverage), served=float(served.sum()),
                cost=float(cost), risk=float(risk))


def state(q, forecast, cutoffs, previous):
    return q, int(forecast.sum() > cutoffs[q]), previous


def train(years, menus, budgets, radius, cutoffs):
    """Enumerate all reachable previous actions for each synthetic year pair."""
    transitions = []
    fixed = {a: [] for a in ACTIONS}
    for source, target in permutations(TRAIN, 2):
        for q in range(4):
            forecast = years[source][q]
            for previous in ((0,) if q == 0 else ACTIONS):
                prior = menus[source, q-1][previous][-1] if q else np.zeros(3)
                s = state(q, forecast, cutoffs, previous)
                for action in ACTIONS:
                    x = menus[source, q][action]
                    reward = score(x, prior, years[target][q], forecast, radius, budgets[q])["reward"]
                    nxt = state(q+1, years[source][q+1], cutoffs, action) if q < 3 else None
                    transitions.append((s, action, reward, nxt))
                    if not q or previous == action:
                        fixed[action].append(DISCOUNT ** q * reward)
    best = max(ACTIONS, key=lambda a: mean(fixed[a]))
    counts = Counter((s, a) for s, a, _, _ in transitions)
    return fit(transitions, DISCOUNT), fit(transitions, 0), best, counts


def hindsight(menus, years, year, radius, budgets):
    """Best annual action sequence with observed outcomes, for diagnostics only."""
    future = {}
    for q in reversed(range(4)):
        current = {}
        for prev in (ACTIONS if q else (0,)):
            prior = menus[year-1, q-1][prev][-1] if q else np.zeros(3)
            options = []
            for action in ACTIONS:
                x = menus[year-1, q][action]
                reward = score(x, prior, years[year][q], years[year-1][q], radius, budgets[q])["reward"]
                value, path = future.get(action, (0, ()))
                options.append((reward + DISCOUNT * value, (action,) + path))
            current[prev] = max(options, key=lambda option: option[0])
        future = current
    return future[0][1]


def replay(panel):
    years = {y: np.array([panel[p][i:i+12] for p in PARKS], dtype=float).T.reshape(4, 3, 3)
             for y, i in zip(range(2010, 2026), range(0, 192, 12))}
    typical, radius, cutoffs = calibrate(np.stack([years[y] for y in TRAIN]).reshape(9, 12, 3))
    typical = typical.reshape(4, 3, 3)
    records, cells, values = [], [], []
    for setting, fraction, multiplier in SETTINGS:
        limits = typical * multiplier
        budgets = fraction * (1.1 * typical).sum(axis=2)
        menus = {(y, q): menu(years[y][q], limits[q], budgets[q], radius)
                 for y in TRAIN for q in range(4)}
        learned, greedy, best, counts = train(years, menus, budgets, radius, cutoffs)
        for (s, a), n in sorted(counts.items()):
            values.append(dict(setting=setting, quarter=s[0]+1, high=s[1], previous=s[2],
                               cutoff=cutoffs[s[0]], action=a, samples=n, q_value=learned[s, a],
                               immediate=greedy[s, a], training_fixed=best))
        for split, period in SPLITS.items():
            for y in period:
                for q in range(4):
                    if (y-1, q) not in menus:
                        menus[y-1, q] = menu(years[y-1][q], limits[q], budgets[q], radius)
                policies = {f"F{a}": a for a in ACTIONS}
                policies.update({"train-fixed": best, "myopic": greedy, "adaptive": learned})
                policies["hindsight"] = hindsight(menus, years, y, radius, budgets)
                for label, policy in policies.items():
                    previous, prior = 0, np.zeros(3)
                    for q in range(4):
                        forecast = years[y-1][q]
                        s = state(q, forecast, cutoffs, previous)
                        if label == "hindsight":
                            action = policy[q]
                        else:
                            action = policy if isinstance(policy, int) else choose(policy, s)
                        x = menus[y-1, q][action]
                        visits = years[y][q]
                        result = score(x, prior, visits, forecast, radius, budgets[q])
                        key = dict(setting=setting, split=split, year=y, quarter=q+1, policy=label)
                        records.append(dict(**key, previous=previous, high=s[1], action=action,
                                            **result))
                        floor = proportional_entitlement(forecast, limits[q], budgets[q]) * (action / 100)
                        if np.any(x < floor - 1e-7) or np.any(x.sum(axis=1) > budgets[q] + 1e-7):
                            raise ArithmeticError("invalid reservation")
                        for t in range(3):
                            for i, park in enumerate(PARKS):
                                cells.append(dict(**key, month=q*3+t+1, park=park, action=action,
                                                  forecast=forecast[t,i], margin=radius[i],
                                                  ceiling=limits[q][t,i], budget=budgets[q][t],
                                                  minimum=floor[t,i], assigned=x[t,i], visits=visits[t,i]))
                        previous, prior = action, x[-1]
    return records, cells, values


def summarize(records):
    for setting, _, _ in SETTINGS:
        for split, period in SPLITS.items():
            for policy in dict.fromkeys(r["policy"] for r in records):
                rows = [r for r in records if (r["setting"], r["split"], r["policy"])
                        == (setting, split, policy)]
                yield dict(setting=setting, split=split, policy=policy,
                           mean_return=sum(DISCOUNT ** (r["quarter"]-1) * r["reward"]
                                           for r in rows) / len(period),
                           coverage_pct=mean(r["coverage_pct"] for r in rows),
                           **{k: sum(r[k] for r in rows) for k in ("served", "cost", "risk")},
                           **{f"F{a}": sum(r["action"] == a for r in rows) for a in ACTIONS},
                           switches=sum(r["quarter"] > 1 and r["action"] != r["previous"] for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    quarters, decisions, values = replay(load_panel())
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("summary", list(summarize(quarters))), ("quarters", quarters),
                       ("decisions", decisions), ("q_values", values)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
