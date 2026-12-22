"""Independent checks of timing, scores, and the published panel."""
import sys
import unittest
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/evaluation"))
import visit_intervals as vi


class IntervalTests(unittest.TestCase):
    def test_rank_and_clipping(self):
        history = [0] * 107
        for i in range(71, 107):
            history[i] = history[i - 12] + i - 70
        point, lo, hi, cutoff = next(vi.predict(history, 108, False))
        self.assertEqual((hi - point, cutoff), (34, "2018-11"))
        self.assertEqual(next(vi.predict([1] * 106 + [50], 108, True))[1], 1)
        self.assertEqual(next(vi.predict([100] * 95 + [0] * 12, 108, True))[1], 0)
        with self.assertRaises(ValueError):
            list(vi.predict(history + [999], 108, True))

    def test_unavailable_month_and_future_do_not_change_forecast(self):
        series = vi.load_panel()["ACAD"]
        def bounds(values):
            return [(r["forecast"], r["lower"], r["upper"]) for r in
                    vi.backtest({"ACAD": values}) if r["origin"] == "2022-01"]
        original = bounds(series)
        self.assertEqual(len(original), 6)
        self.assertEqual(original, bounds(series[:143] + [9999999] * 49))

    def test_score(self):
        self.assertEqual([vi.score(y, 5, 10) for y in (4, 5, 8, 10, 12)],
                         [25, 5, 5, 5, 45])

    def test_paired_results(self):
        rows = list(vi.backtest(vi.load_panel()))
        self.assertEqual(len(rows), 504)
        groups = {}
        for r in rows:
            key = (r["park"], r["target"])
            groups.setdefault(key, []).append(r)
        self.assertEqual(len(groups), 252)
        for pair in groups.values():
            self.assertEqual([r["method"] for r in pair], ["fixed", "rolling"])
            self.assertEqual(pair[0]["forecast"], pair[1]["forecast"])
        for mode, expected in (("fixed", 127), ("rolling", 139)):
            subset = [r for r in rows if r["target"] >= "2022-01" and r["method"] == mode]
            self.assertEqual(len(subset), 144)
            self.assertEqual(sum(r["lower"] <= r["observed"] <= r["upper"]
                                 for r in subset), expected)
            self.assertEqual(round(mean(abs(r["observed"] - r["forecast"])
                                        for r in subset)), 37223)
