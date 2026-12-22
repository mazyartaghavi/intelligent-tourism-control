"""Policy timing, analytical learning example and independent replay checks."""
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evaluation"))
import adaptive_fairness as af


def read(name):
    with (ROOT / "reports/adaptive-fairness" / (name + ".csv")).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class AdaptiveTests(unittest.TestCase):
    def test_delayed_reward(self):
        transitions = []
        for q in range(4):
            for prev in (af.ACTIONS if q else (0,)):
                for a in af.ACTIONS:
                    reward = float(q == 0 and a == 50) + 2 * (q == 1 and prev == 90)
                    nxt = (q+1, 0, a) if q < 3 else None
                    transitions.append(((q, 0, prev), a, reward, nxt))
        start = (0, 0, 0)
        self.assertEqual(af.choose(af.fit(transitions, 0), start), 50)
        self.assertEqual(af.choose(af.fit(transitions), start), 90)
        with self.assertRaises(ValueError):
            af.fit([(start, 50, 0, None)])

    def test_calibration_boundary(self):
        with self.assertRaises(ValueError):
            af.calibrate(np.zeros((10, 12, 3)))
        history = np.arange(9 * 36).reshape(9, 12, 3)
        typical, margin, cutoff = af.calibrate(history)
        np.testing.assert_array_equal(typical, history[4])
        np.testing.assert_array_equal(margin, [36] * 3)
        np.testing.assert_array_equal(cutoff, history[4].reshape(4, 9).sum(axis=1))

    def test_replay(self):
        panel = af.load_panel()
        cells = defaultdict(list)
        for d in read("decisions"):
            key = (d["setting"], int(d["year"]), d["policy"], int(d["quarter"]))
            cells[key].append(d)
        qvalues = defaultdict(dict)
        for r in read("q_values"):
            key = (r["setting"], int(r["quarter"]), int(r["high"]), int(r["previous"]))
            qvalues[key][int(r["action"])] = float(r["q_value"])
        settings = {s: (b, m) for s, b, m in af.SETTINGS}
        history = np.array([panel[p][:108] for p in af.PARKS]).T.reshape(9, 12, 3)
        typical, radius, cutoffs = af.calibrate(history)
        prev, prev_action = {}, {}
        annual = defaultdict(list)
        quarters = read("quarters")
        self.assertEqual(len(quarters), 4 * 7 * 8 * 4)
        for r in quarters:
            setting, year, label = r["setting"], int(r["year"]), r["policy"]
            q = int(r["quarter"])
            a = int(r["action"])
            path = (setting, year, label)
            group = cells[path + (q,)]
            self.assertEqual(len(group), 9)
            last = prev.get(path, [0.] * 3)
            self.assertEqual(prev_action.get(path, 0), int(r["previous"]))
            prev_action[path] = a
            coverage, cost, risk, upper, served, total, capacity, pred = 0., 0., 0., 0., 0., 0., 0., 0.
            for t in range(3):
                batch = group[t*3:t*3+3]
                m = (q-1)*3+t
                i = (year-2010)*12+m
                limit = typical[m] * settings[setting][1]
                budget = sum(typical[m]) * 1.1 * settings[setting][0]
                capacity += budget
                f = [panel[p][i-12] for p in af.PARKS]
                pred += sum(f)
                capped = np.minimum(f, limit)
                minimum = a / 100 * capped * min(1., budget / sum(capped))
                x = [float(d["assigned"]) for d in batch]
                self.assertLessEqual(sum(x), budget + 1e-7)
                rates = []
                for j, d in enumerate(batch):
                    self.assertEqual(float(d["forecast"]), f[j])
                    self.assertGreaterEqual(x[j] + 1e-7, minimum[j])
                    self.assertLessEqual(x[j], limit[j] + 1e-7)
                    self.assertAlmostEqual(float(d["minimum"]), minimum[j], places=6)
                    y = panel[af.PARKS[j]][i]
                    self.assertEqual(float(d["visits"]), y)
                    rates.append(min(1, x[j] / y) if y else 1.)
                    cost += (.8, .85, .9)[j] * x[j] + .35 * abs(x[j] - last[j])
                    risk += (5, 3, 1.5)[j] * max(f[j]+radius[j]-x[j], 0)
                    upper += (5, 3, 1.5)[j] * (f[j]+radius[j])
                    total += y
                    served += min(x[j], y)
                coverage += min(rates) / 3
                last = x
            prev[path] = last
            self.assertEqual(int(pred > cutoffs[q-1]), int(r["high"]))
            if label == "adaptive":
                table = qvalues[setting, q, int(r["high"]), int(r["previous"])]
                self.assertEqual(a, max(sorted(table), key=table.get))
            reward = .5*coverage + .25*served/total - .125*(cost/capacity + risk/upper)
            self.assertAlmostEqual(float(r["reward"]), reward, places=10)
            for k, v in zip(("cost", "risk", "served", "coverage_pct"), (cost, risk, served, coverage*100)):
                self.assertAlmostEqual(float(r[k]), v, places=6)
            annual[path].append(.95**(q-1) * reward)
        for (setting, year, policy), rewards in annual.items():
            self.assertLessEqual(sum(rewards), sum(annual[setting, year, "hindsight"]) + 1e-9)

    def test_exhaustive_annual_ceiling(self):
        # Fixed policies expose all menu choices. Reprice each boundary for switches.
        by = defaultdict(list)
        for r in read("decisions"):
            if r["setting"] == "base" and r["year"] == "2024" and r["policy"].startswith("F"):
                by[int(r["quarter"]), int(r["action"])].append(r)
        rewards = {}
        for (q, action), batch in by.items():
            def matrix(key):
                return np.array([float(r[key]) for r in batch]).reshape(3, 3)
            for prev in (af.ACTIONS if q > 1 else (0,)):
                last = [float(d["assigned"]) for d in by[q-1, prev][-3:]] if prev else [0]*3
                rewards[q, prev, action] = af.score(matrix("assigned"), np.array(last), matrix("visits"),
                    matrix("forecast"), matrix("margin")[0], matrix("budget")[:, 0])["reward"]
        maximum = max(sum(.95**i * rewards[i+1, path[i-1] if i else 0, a]
                          for i, a in enumerate(path)) for path in product(af.ACTIONS, repeat=4))
        observed = sum(.95**(int(r["quarter"])-1)*float(r["reward"]) for r in read("quarters")
                       if r["setting"] == "base" and r["year"] == "2024" and r["policy"] == "hindsight")
        self.assertAlmostEqual(maximum, observed, places=10)
