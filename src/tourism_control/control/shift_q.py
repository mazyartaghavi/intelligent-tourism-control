"""Seasonal state encoding and support checks for offline allocation policies."""
from dataclasses import dataclass
from statistics import median

from .fair_q import choose

SOURCES = range(2013, 2019)
ENCODERS = ("static", "rolling", "mix")


def features(years, source, quarter):
    """Use the forecast year and its three predecessors, never the target year."""
    forecast = years[source][quarter]
    volume = float(forecast.sum())
    reference = median(float(years[y][quarter].sum()) for y in range(source - 3, source))
    if reference <= 0 or volume <= 0:
        raise ValueError("quarterly forecast and seasonal reference must be positive")
    return volume, volume / reference, float(forecast[:, 2].sum()) / volume


@dataclass(frozen=True)
class Encoder:
    samples: tuple
    cutoffs: tuple

    @classmethod
    def calibrate(cls, years):
        samples = tuple(tuple(features(years, y, q) for y in SOURCES) for q in range(4))
        cutoffs = tuple(tuple(median(column) for column in zip(*group)) for group in samples)
        return cls(samples, cutoffs)

    def code(self, mode, q, values):
        high, growth, share = (int(x > c) for x, c in zip(values, self.cutoffs[q]))
        return {"static": high, "rolling": growth, "mix": 2 * growth + share}[mode]

    def support(self, q, values):
        code = self.code("mix", q, values)
        count = sum(self.code("mix", q, v) == code for v in self.samples[q])
        outside = any(values[i] < min(v[i] for v in self.samples[q]) or
                      values[i] > max(v[i] for v in self.samples[q]) for i in (1, 2))
        return count, outside

    def decide(self, tables, mode, q, values, previous):
        count, outside = self.support(q, values)
        if mode == "guarded" and (count < 2 or outside):
            return 90, "fixed-fallback"
        used = "mix" if mode == "guarded" else mode
        if used == "mix" and count == 0:
            used = "rolling"
        state = (q, self.code(used, q, values), previous)
        return choose(tables[used], state), used
