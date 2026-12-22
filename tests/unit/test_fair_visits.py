"""Check the allocation floors, archived decisions and four-objective front."""
import csv
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evaluation"))
import fair_visits as study
from tourism_control.optimization.pareto import proportional_entitlement


def read(name):
    with (ROOT / "reports" / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class FairTests(unittest.TestCase):
    def test_capped_shares_and_zero_demand(self):
        f = np.array([[8, 4], [0, 0], [3, 5], [1, 1]])
        actual = proportional_entitlement(f, np.array([[4, 8]] * 4), np.array([6, 2, 12, 0]))
        np.testing.assert_allclose(actual, [[3, 3], [0, 0], [3, 5], [0, 0]])

    def test_floors_change_the_allocation(self):
        p = dict(demand=[[10, 10]], capacity=[[10, 10]], budget=[10],
                 initial_allocation=[0, 0], unmet_penalty=[[3, 1]],
                 operating_cost=[[2, 1]], adjustment_cost=[0, 0])
        for alpha in [0, .5, 1]:
            plan = study.frontier_slice(p, [[1, 1]], 1, [1], fairness_fraction=alpha)[0]
            np.testing.assert_allclose(plan["allocation"], [[10 - alpha * 5, alpha * 5]])
        for invalid in (-.01, 1.01, float("nan"), True):
            with self.assertRaises(ValueError):
                study.frontier_slice(p, [[1, 1]], 1, [1], fairness_fraction=invalid)

    def test_archived_plans(self):
        data = read("fair-visits/decisions.csv")
        self.assertEqual(len(data), 31104)
        months, quarters, last = defaultdict(list), defaultdict(list), defaultdict(float)
        panel = study.load_panel()
        for r in data:
            key = r["setting"], r["policy"]
            months[key + (r["target"],)].append(r)
            quarters[key + (r["origin"],)].append(r)
            site = key + (r["park"],)
            self.assertAlmostEqual(float(r["previous"]), last[site], places=5)
            last[site] = float(r["assigned"])
            year, m = map(int, r["target"].split("-"))
            index = (year - 2010) * 12 + m - 1
            history = panel[r["park"]]
            self.assertEqual(int(r["visits"]), history[index])
            self.assertEqual(int(r["forecast"]), history[index-12])
            end = index - index % 3 - 1
            radius = sorted(abs(history[i] - history[i-12]) for i in range(end-36, end))[33]
            self.assertEqual(float(r["upper"]), history[index-12] + radius)
        self.assertEqual(len(months), 10368)
        minima, gaps = defaultdict(list), defaultdict(list)
        for (setting, policy, _), batch in months.items():
            self.assertEqual([r["park"] for r in batch], list(study.PARKS))
            cap = float(batch[0]["shared_limit"])
            self.assertLessEqual(sum(float(r["assigned"]) for r in batch), cap + 3e-6)
            eligible = [min(float(r["forecast"]), float(r["local_limit"])) for r in batch]
            rates = []
            for r, amount in zip(batch, eligible):
                minimum = int(policy.split("-F")[1]) / 100 * amount * min(1, cap / sum(eligible))
                self.assertAlmostEqual(minimum, float(r["minimum"]), places=5)
                x, y = float(r["assigned"]), float(r["visits"])
                self.assertGreaterEqual(x + 2e-6, minimum)
                self.assertLessEqual(x, float(r["local_limit"]) + 1e-6)
                if y:
                    rates.append(min(x, y) / y)
            minima[setting, policy].append(100 * min(rates))
            gaps[setting, policy].append(100 * (max(rates) - min(rates)))
        totals = defaultdict(lambda: np.zeros(3))
        records = read("fair-visits/quarters.csv")
        self.assertEqual(len(records), 3456)
        for q in records:
            key = q["setting"], q["policy"]
            batch = quarters[key + (q["origin"],)]
            self.assertEqual(len(batch), 9)
            service = cost = risk = forecast_service = 0.
            for d in batch:
                i = study.PARKS.index(d["park"])
                x = float(d["assigned"])
                cost += (.8, .85, .9)[i] * x + .35 * abs(x - float(d["previous"]))
                service += min(x, float(d["visits"]))
                risk += (5, 3, 1.5)[i] * max(0, float(d["upper"]) - x)
                forecast_service += min(x, float(d["forecast"]))
            self.assertLessEqual(risk, float(q["risk_cap"]) + .00002)
            self.assertGreaterEqual(forecast_service + .00001, float(q["service_floor"]))
            totals[key] += [cost, service, risk]
        for row in read("fair-visits/summary.csv"):
            key = row["setting"], row["policy"]
            self.assertEqual(len(minima[key]), 48)
            self.assertAlmostEqual(mean(minima[key]), float(row["mean_min_pct"]), places=5)
            self.assertAlmostEqual(mean(gaps[key]), float(row["mean_gap_pp"]), places=5)
            self.assertAlmostEqual(min(minima[key]), float(row["worst_pct"]), places=5)
            np.testing.assert_allclose(totals[key], [float(row[k]) for k in ("cost", "served", "risk")],
                                       atol=.0004, rtol=0)

    def test_prior_results_and_dominance(self):
        old = {(r["setting"], r["policy"]): r for r in read("pareto-visits/summary.csv")}
        rows = read("fair-visits/summary.csv")
        self.assertEqual(len(rows), 216)
        front = {(r["setting"], r["policy"]) for r in read("fair-visits/front.csv")}
        for row in rows:
            if row["floor_pct"] == "0":
                before = old[row["setting"], row["policy"].split("-F")[0]]
                for k in ("cost", "served", "risk", "acad", "shen", "grsm"):
                    self.assertAlmostEqual(float(row[k]), float(before[k]), places=5)
            group = [r for r in rows if r["setting"] == row["setting"]]
            def vector(r):
                return [float(r["cost"]), -float(r["served"]), float(r["risk"]),
                        -float(r["mean_min_pct"])]
            matrix, target = np.array([vector(r) for r in group]), np.array(vector(row))
            dominated = np.any(np.all(matrix <= target, axis=1) & np.any(matrix < target, axis=1))
            self.assertEqual(not dominated, row["front"] == "True")
            self.assertEqual(not dominated, (row["setting"], row["policy"]) in front)
