"""Frozen Q policies under historical and persistent level shifts."""
import argparse
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import mean

import numpy as np

import adaptive_fairness as af
from tourism_control.control.shift_q import ENCODERS, SOURCES, Encoder, features

CASES = (("early", 2019, 2022, 1.), ("recent", 2022, 2026, 1.),
         ("down20", 2022, 2026, .8), ("up20", 2022, 2026, 1.2))
POLICIES = ("F90", "legacy", *ENCODERS, "guarded")


def fit_matched(years, menus, budgets, radius, encoder):
    """Same source-target pairs, plans, rewards and backups for all encoders."""
    batches = {key: [] for key in ENCODERS}
    for source, target in permutations(af.TRAIN, 2):
        if source not in SOURCES:
            continue
        obs = [features(years, source, q) for q in range(4)]
        codes = {m: [encoder.code(m, q, obs[q]) for q in range(4)] for m in ENCODERS}
        for q in range(4):
            for prev in (af.ACTIONS if q else (0,)):
                prior = menus[source, q-1][prev][-1] if q else np.zeros(3)
                for action in af.ACTIONS:
                    x = menus[source, q][action]
                    reward = af.score(x, prior, years[target][q], years[source][q],
                                      radius, budgets[q])["reward"]
                    for mode, codes_q in codes.items():
                        key = (q, codes_q[q], prev)
                        nxt = (q+1, codes_q[q+1], action) if q < 3 else None
                        batches[mode].append((key, action, reward, nxt))
    tables = {m: af.fit(batch, af.DISCOUNT) for m, batch in batches.items()}
    counts = {m: Counter((s, a) for s, a, _, _ in batch) for m, batch in batches.items()}
    return tables, counts


def shifted(years, factor):
    return {y: data * factor if y >= 2021 else data for y, data in years.items()}


def run(panel):
    years = {y: np.array([panel[p][i:i+12] for p in af.PARKS], dtype=float).T.reshape(4, 3, 3)
             for y, i in zip(range(2010, 2026), range(0, 192, 12))}
    typical, radius, cutoffs = af.calibrate(np.stack([years[y] for y in af.TRAIN]).reshape(9, 12, 3))
    typical = typical.reshape(4, 3, 3)
    encoder = Encoder.calibrate(years)
    records, values, decisions = [], [], []
    for setting, fraction, multiplier in af.SETTINGS:
        limits = typical * multiplier
        budgets = fraction * (1.1 * typical).sum(axis=2)
        menus = {(y, q): af.menu(years[y][q], limits[q], budgets[q], radius)
                 for y in af.TRAIN for q in range(4)}
        legacy, _, _, _ = af.train(years, menus, budgets, radius, cutoffs)
        tables, counts = fit_matched(years, menus, budgets, radius, encoder)
        for mode, table in tables.items():
            for (s, a), value in sorted(table.items()):
                values.append(dict(setting=setting, encoder=mode, quarter=s[0]+1, code=s[1],
                                   previous=s[2], action=a, samples=counts[mode][s, a], value=value))
        for case, start, stop, factor in CASES:
            data = shifted(years, factor)
            for year in range(start, stop):
                source = year - 1
                choices = [af.menu(data[source][q], limits[q], budgets[q], radius) for q in range(4)]
                for policy in POLICIES:
                    previous, prior = 0, np.zeros(3)
                    for q in range(4):
                        forecast = data[source][q]
                        obs = features(data, source, q)
                        count, outside = encoder.support(q, obs)
                        if policy == "F90":
                            action, used = 90, "F90"
                        elif policy == "legacy":
                            action = af.choose(legacy, af.state(q, forecast, cutoffs, previous))
                            used = "legacy"
                        else:
                            action, used = encoder.decide(tables, policy, q, obs, previous)
                        x = choices[q][action]
                        floor = af.proportional_entitlement(forecast, limits[q], budgets[q]) * (action / 100)
                        if (np.any(x < floor - 1e-7) or np.any(x > limits[q] + 1e-7)
                                or np.any(x.sum(axis=1) > budgets[q] + 1e-7)):
                            raise ArithmeticError("reservation outside planning bounds")
                        visits = data[year][q]
                        scores = af.score(x, prior, visits, forecast, radius, budgets[q])
                        key = dict(setting=setting, scenario=case, year=year, quarter=q+1, policy=policy)
                        records.append(dict(**key, previous=previous, action=action, used=used,
                                            volume=obs[0], ratio=obs[1], grsm_share=obs[2],
                                            legacy_high=int(obs[0] > cutoffs[q]),
                                            **{m: encoder.code(m, q, obs) for m in ENCODERS},
                                            support=count, outside=outside, **scores))
                        for t in range(3):
                            for i, park in enumerate(af.PARKS):
                                decisions.append(dict(**key, month=3*q+t+1, park=park,
                                                      forecast=forecast[t,i], margin=radius[i],
                                                      minimum=floor[t,i], assigned=x[t,i],
                                                      visits=visits[t,i]))
                        previous, prior = action, x[-1]
    return records, values, decisions


def summarize(records):
    for setting, _, _ in af.SETTINGS:
        for case, start, stop, _ in CASES:
            for policy in POLICIES:
                group = [r for r in records if (r["setting"], r["scenario"], r["policy"])
                         == (setting, case, policy)]
                if len(group) != (stop - start)*4:
                    raise ValueError("incomplete replay")
                yield dict(setting=setting, scenario=case, policy=policy,
                           mean_return=sum(r["reward"] * af.DISCOUNT**(r["quarter"]-1)
                                           for r in group) / (stop-start),
                           coverage_pct=mean(r["coverage_pct"] for r in group),
                           **{k: sum(r[k] for r in group) for k in ("served", "cost", "risk")},
                           fallback=sum(r["used"] == "fixed-fallback" for r in group),
                           **{f"F{a}": sum(r["action"] == a for r in group) for a in af.ACTIONS})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    records, values, decisions = run(af.load_panel())
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("summary", list(summarize(records))), ("quarters", records),
                       ("q_values", values), ("decisions", decisions)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
