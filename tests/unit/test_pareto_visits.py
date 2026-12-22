"""Analytical LP cases and independent audit of the published Pareto replay."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evaluation"))
import pareto_visits as study


def read(name):
    with (ROOT / "reports" / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def example():
    return dict(demand=[[5, 5]], capacity=[[10, 10]], budget=[10],
                initial_allocation=[0, 0], unmet_penalty=[[3, 1]],
                operating_cost=[[2, 1]], adjustment_cost=[0, 0])


class ParetoTests(unittest.TestCase):
    def test_analytical_front(self):
        # Minimum cost at service 8 is (3,5), maximum surge coverage at (7,3).
        plans = study.frontier_slice(example(), [[5, 5]], .8, [0, .5, 1])
        np.testing.assert_allclose([p["risk_cap"] for p in plans], [26, 21, 16])
        # At the midpoint 3x1+x2 >= 19 and x2 >= 3 (the first site serves at
        # most five). Thus 2x1+x2 >= (2*19+3)/3, attained at (16/3, 3).
        np.testing.assert_allclose([p["allocation"][0] for p in plans],
                                   [[3, 5], [16 / 3, 3], [7, 3]])

    def test_zero_budget_and_invalid_floors(self):
        p = dict(example(), budget=[0])
        self.assertEqual(study.frontier_slice(p, [[1, 1]], 1, [1])[0]["service_floor"], 0)
        for floor, levels in [(1.1, [0]), (0, []), (-1, [1]), (1, [float("nan")])]:
            with self.assertRaises(ValueError):
                study.frontier_slice(p, [[1, 1]], floor, levels)
        with self.assertRaises(ValueError):
            study.frontier_slice(dict(p, max_change=[1, 2]), [[1, 1]], 1, [0])

    def test_dominance_directions_and_equal_labels(self):
        points = [[3, 8, 5], [3, 8, 5], [4, 8, 5], [3, 7, 5], [3, 8, 6], [2, 4, 8]]
        self.assertEqual(study.nondominated(points), [True, True, False, False, False, True])

    def test_published_decisions(self):
        data = read("pareto-visits/decisions.csv")
        self.assertEqual(len(data), 15552)
        previous = defaultdict(float)
        by_quarter = defaultdict(list)
        panel = study.load_panel()
        for d in data:
            key = d["setting"], d["policy"], d["park"]
            self.assertAlmostEqual(float(d["previous"]), previous[key], places=5)
            x = previous[key] = float(d["assigned"])
            self.assertGreaterEqual(x, -1e-6)
            self.assertLessEqual(x, float(d["local_limit"]) + 1e-6)
            year, month = map(int, d["target"].split("-"))
            i = (year - 2010) * 12 + month - 1
            series = panel[d["park"]]
            self.assertEqual(float(d["visits"]), series[i])
            self.assertEqual(float(d["forecast"]), series[i - 12])
            end = i - (i % 3) - 1
            margin = sorted(abs(series[j] - series[j-12]) for j in range(end-36, end))[33]
            self.assertEqual(float(d["upper"]), series[i - 12] + margin)
            by_quarter[key[:2] + (d["origin"],)].append(d)
        quarters = read("pareto-visits/quarters.csv")
        self.assertEqual(len(quarters), 1728)
        totals = defaultdict(lambda: np.zeros(3))
        for q in quarters:
            key = q["setting"], q["policy"]
            group = by_quarter[key + (q["origin"],)]
            self.assertEqual(len(group), 9)
            cost = service = risk = predicted = 0.
            for t in range(0, 9, 3):
                batch = group[t:t+3]
                self.assertLessEqual(sum(float(d["assigned"]) for d in batch),
                                     float(batch[0]["shared_limit"]) + 3e-6)
                for d, weight, rate in zip(batch, (5, 3, 1.5), (.8, .85, .9)):
                    x = float(d["assigned"])
                    cost += rate * x + .35 * abs(x - float(d["previous"]))
                    service += min(x, float(d["visits"]))
                    predicted += min(x, float(d["forecast"]))
                    risk += weight * max(0, float(d["upper"]) - x)
            if q["service_floor"]:
                self.assertGreaterEqual(predicted, float(q["service_floor"]) - 1e-5)
                self.assertLessEqual(risk, float(q["risk_cap"]) + 2e-5)
            actual = [cost, service, risk]
            np.testing.assert_allclose(actual, [float(q[k]) for k in ("cost", "served", "risk")],
                                       atol=2e-5, rtol=0)
            totals[key] += actual
        for row in read("pareto-visits/summary.csv"):
            np.testing.assert_allclose(totals[row["setting"], row["policy"]],
                                       [float(row[k]) for k in ("cost", "served", "risk")],
                                       atol=.0004, rtol=0)

    def test_front_and_prior_benchmarks(self):
        rows = read("pareto-visits/summary.csv")
        self.assertEqual(len(rows), 108)
        prior = {(r["setting"], r["policy"]): r for r in read("robust-visits/summary.csv")}
        published = {(r["setting"], r["policy"]) for r in read("pareto-visits/front.csv")}
        for r in rows:
            key = r["setting"], r["policy"]
            if key in prior:
                old = prior[key]
                cost = float(old["operating_cost"]) + float(old["adjustment_cost"])
                self.assertAlmostEqual(float(r["cost"]), cost, places=4)
                self.assertAlmostEqual(float(r["served"]), float(old["served"]), places=4)
                self.assertAlmostEqual(float(r["risk"]), float(old["rolling_g3"]) - cost, places=4)
            for flag, metric in (("planning_front", "forecast_served"), ("replay_front", "served")):
                def better(a, b):
                    pairs = [(float(a[k]) * sign, float(b[k]) * sign)
                             for k, sign in (("cost", 1), (metric, -1), ("risk", 1))]
                    return all(x <= y for x, y in pairs) and any(x < y for x, y in pairs)
                efficient = not any(a["setting"] == r["setting"] and better(a, r) for a in rows)
                self.assertEqual(r[flag] == "True", efficient)
            self.assertEqual(key in published, r["replay_front"] == "True")
