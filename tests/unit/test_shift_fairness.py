"""Independent checks of the shifted replay and training boundary."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evaluation"))
import shift_fairness as study


def read(name):
    with (ROOT / "reports" / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def panel():
    data = study.af.load_panel()
    return {y: np.array([data[p][i:i+12] for p in study.af.PARKS], dtype=float).T.reshape(4, 3, 3)
            for y, i in zip(range(2010, 2026), range(0, 192, 12))}


class ShiftTests(unittest.TestCase):
    def test_no_target_or_future_input(self):
        years = panel()
        encoder = study.Encoder.calibrate(years)
        obs = study.features(years, 2021, 2)
        for y in range(2022, 2026):
            years[y][:] = 0
        self.assertEqual(obs, study.features(years, 2021, 2))
        for y in range(2019, 2022):
            years[y][:] = 0
        self.assertEqual(encoder, study.Encoder.calibrate(years))

    def test_level_shift_and_guard(self):
        years = panel()
        shifted = study.shifted(years, 1.2)
        self.assertTrue(np.array_equal(years[2020], shifted[2020]))
        a = study.features(years, 2024, 1)
        b = study.features(shifted, 2024, 1)
        self.assertAlmostEqual(a[0] * 1.2, b[0])
        np.testing.assert_allclose(a[1:], b[1:])
        enc = study.Encoder.calibrate(years)
        self.assertEqual(enc.decide({}, "guarded", 0, (1., 100., .8), 0), (90, "fixed-fallback"))

    def test_previous_benchmarks_and_returns(self):
        prior = {(r["setting"], r["split"], r["policy"]): r
                 for r in read("adaptive-fairness/summary.csv")}
        scores = read("shift-fairness/summary.csv")
        self.assertEqual(len(scores), 96)
        annual = defaultdict(float)
        for r in read("shift-fairness/quarters.csv"):
            annual[r["setting"], r["scenario"], r["policy"]] += .95**(int(r["quarter"])-1)*float(r["reward"])
        for r in scores:
            s, c, p = r["setting"], r["scenario"], r["policy"]
            self.assertAlmostEqual(float(r["mean_return"]), annual[s, c, p] / (3 if c == "early" else 4))
            if c in ("early", "recent") and p in ("legacy", "F90"):
                old = prior[s, "2019-21" if c == "early" else "2022-25", "adaptive" if p == "legacy" else p]
                for key in ("mean_return", "coverage_pct", "served", "cost", "risk"):
                    self.assertAlmostEqual(float(old[key]), float(r[key]), places=6)

    def test_policy_actions_and_feasibility(self):
        data = panel()
        typical, radius, _ = study.af.calibrate(np.stack([data[y] for y in range(2010, 2019)]).reshape(9,12,3))
        settings = {s: (b, m) for s, b, m in study.af.SETTINGS}
        table = defaultdict(dict)
        for r in read("shift-fairness/q_values.csv"):
            table[r["setting"], r["encoder"], int(r["quarter"]), int(r["code"]),
                  int(r["previous"])][int(r["action"])] = float(r["value"])
        cells = defaultdict(list)
        for d in read("shift-fairness/decisions.csv"):
            cells[d["setting"], d["scenario"], d["policy"], d["year"], d["quarter"]].append(d)
        records = read("shift-fairness/quarters.csv")
        self.assertEqual(len(records), 1440)
        last = {}
        for r in records:
            path = r["setting"], r["scenario"], r["policy"], r["year"]
            s, case, policy, year = path
            q, action, prev = int(r["quarter"]), int(r["action"]), int(r["previous"])
            b, m = settings[s]
            prior, previous = last.get(path, (np.zeros(3), 0))
            self.assertEqual(prev, previous)
            batch = cells[path + (r["quarter"],)]
            self.assertEqual(len(batch), 9)
            def matrix(key):
                return np.array([float(d[key]) for d in batch]).reshape(3,3)
            factor = {"up20":1.2, "down20":.8}.get(case, 1.)
            def forecast(y):
                return data[y][q-1] * (factor if y >= 2021 else 1.)
            source = int(year) - 1
            f, y = forecast(source), forecast(source+1)
            np.testing.assert_allclose(f, matrix("forecast"))
            np.testing.assert_allclose(y, matrix("visits"))
            self.assertAlmostEqual(float(r["ratio"]), f.sum()/median(forecast(source-i).sum() for i in (1,2,3)))
            self.assertAlmostEqual(float(r["grsm_share"]), f[:,2].sum()/f.sum())
            if policy == "guarded" and (r["outside"] == "True" or int(r["support"]) < 2):
                self.assertEqual((r["used"], action), ("fixed-fallback", 90))
            elif policy in ("static", "rolling", "mix", "guarded"):
                mode = r["used"]
                values = table[s, mode, q, int(r[mode]), prev]
                self.assertEqual(action, max(sorted(values), key=values.get))
            limits = typical[3*q-3:3*q]
            budgets = 1.1*b*limits.sum(axis=1)
            x = matrix("assigned")
            eligible = np.minimum(f, limits*m)
            lower = eligible * np.minimum(1., budgets/eligible.sum(axis=1))[:,None]*action/100
            self.assertTrue((x >= lower - 1e-7).all() and (x <= m*limits + 1e-7).all())
            self.assertTrue((x.sum(axis=1) <= budgets + 1e-7).all())
            metrics = study.af.score(x, prior, y, f, radius, budgets)
            for k in metrics:
                self.assertAlmostEqual(float(r[k]), metrics[k], places=6)
            last[path] = x[-1], action
