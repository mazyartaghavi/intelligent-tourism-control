"""Independent small-instance checks and regression tests for the park replay."""
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evaluation"))
import robust_visits as rv
from tourism_control.optimization.linear import solve_allocation
from tourism_control.optimization.robust import solve_robust, stress_loss


def example():
    return dict(demand=[[2, 2]], capacity=[[5, 5]], initial_allocation=[0, 0],
                budget=[6], unmet_penalty=[[2, 2]], operating_cost=[[0.1, 0.1]],
                adjustment_cost=[0, 0])


class RobustTests(unittest.TestCase):
    def test_invalid_inputs(self):
        for radius, gamma in [([[-1, 1]], 1), ([[1]], 1), ([[1, 1]], 3),
                              ([[1, 1]], -1), ([[1, 1]], True), ([[1, 1]], 1.5)]:
            with self.assertRaises(ValueError):
                solve_robust(example(), radius, gamma)

    def test_single_surge_hedges_both_sites(self):
        # Two spare units. A symmetric split uniquely minimizes the larger shortage.
        sol = solve_robust(example(), [[3, 3]], 1)
        np.testing.assert_allclose(sol["allocation"], [[3, 3]])
        self.assertAlmostEqual(sol["objective"], 4.6)

    def test_zero_and_full_protection_match_deterministic_endpoints(self):
        p = example()
        p.update(demand=[[2, 2], [1, 4]], capacity=[[5, 5]] * 2, budget=[6, 6],
                 unmet_penalty=[[2, 3]] * 2, operating_cost=[[0.6, 0.7]] * 2,
                 adjustment_cost=[0.2, 0.2], initial_allocation=[1, 2])
        for gamma, demand in [(0, p["demand"]), (2, [[5, 5], [4, 7]])]:
            sol = solve_robust(p, [[3, 3]] * 2, gamma)
            reference = solve_allocation(dict(p, demand=demand))
            self.assertAlmostEqual(sol["objective"], reference["metrics"]["objective"])

    def test_exhaustive_shock_scoring(self):
        f = np.array([[1, 6, 8]])
        radii = np.array([[6, 2, 4]])
        weights = np.array([[5, 3, 1.5]])
        for gamma in range(4):
            for x in product((0, 4, 8, 11), repeat=3):
                losses = [sum(w * max(0, d + shock * r - a)
                              for d, r, a, w, shock in zip(f[0], radii[0], x, weights[0], z))
                          for z in product((0, 1), repeat=3) if sum(z) <= gamma]
                self.assertAlmostEqual(stress_loss(f, radii, weights, np.array([x]), gamma)[0],
                                       max(losses))

    def test_timing(self):
        panel = rv.load_panel()
        histories = {k: v[:143] for k, v in panel.items()}
        point, radii, typical = rv.inputs(histories, 144)
        self.assertEqual(point[0], [panel[p][132] for p in rv.PARKS])
        for i, p in enumerate(rv.PARKS):
            self.assertEqual(typical[0][i], sorted(panel[p][:108:12])[4])
            self.assertEqual(radii["rolling"][0][i],
                             sorted(abs(panel[p][j] - panel[p][j - 12])
                                    for j in range(107, 143))[33])
        with self.assertRaises(ValueError):
            rv.inputs({k: v[:144] for k, v in panel.items()}, 144)

    def test_replay_and_baseline(self):
        records, decisions = rv.run(rv.load_panel())
        self.assertEqual(len(records), 448)
        self.assertEqual(len(decisions), 4032)
        self.assertLessEqual(max(r["violation"] for r in records), 1e-7)
        summary = {(r["setting"], r["policy"]): r for r in rv.summarize(records)}
        point = summary["base", "point"]
        self.assertAlmostEqual(point["objective"], 104295406.6435, places=5)
        self.assertAlmostEqual(point["served"], 40054745.83, places=5)
        for row in summary.values():
            self.assertAlmostEqual(row["served"] + row["unmet"], 72273853, places=5)
        def budgets(setting):
            return {(r["target"], r["park"], r["policy"]): r["shared_limit"]
                    for r in decisions if r["setting"] == setting}

        self.assertEqual(budgets("base"), budgets("headroom"))
        by_quarter = {}
        for d in decisions:
            by_quarter.setdefault((d["setting"], d["policy"], d["origin"]), []).append(d)
        for record in records:
            group = by_quarter[record["setting"], record["policy"], record["origin"]]
            self.assertEqual(len(group), 9)
            cost = 0
            for d in group:
                i = rv.PARKS.index(d["park"])
                cost += (rv.WEIGHTS[i] * max(d["observed"] - d["assigned"], 0)
                         + rv.OPERATING[i] * d["assigned"]
                         + rv.CHANGE[i] * abs(d["assigned"] - d["previous"]))
            self.assertAlmostEqual(cost, record["objective"], places=6)
            if record["policy"] == "point":
                # Is the point policy disadvantaged by its tighter reservation cap?
                p = dict(demand=[[d["point"] for d in group[t:t + 3]] for t in (0, 3, 6)],
                         capacity=[[d["ceiling"] for d in group[t:t + 3]] for t in (0, 3, 6)],
                         initial_allocation=[d["previous"] for d in group[:3]],
                         budget=[d["shared_limit"] for d in group[::3]],
                         unmet_penalty=[rv.WEIGHTS] * 3, operating_cost=[rv.OPERATING] * 3,
                         adjustment_cost=rv.CHANGE)
                free = solve_robust(p, [[0] * 3] * 3, 0)
                nominal = sum(rv.WEIGHTS[rv.PARKS.index(d["park"])] * (d["point"] - d["assigned"])
                              for d in group)
                expected = nominal + record["operating_cost"] + record["adjustment_cost"]
                self.assertAlmostEqual(free["objective"], expected, places=6)
