"""Epsilon-constraint plans for simultaneous upward demand shocks."""
import numpy as np
from scipy.optimize import linprog

from .linear import (AllocationSolveError, SOLVER_TOLERANCE, TOLERANCE,
                     _array, validate_problem)


def service_maximum(f, capacity, budget):
    """Exact attainable forecast service without hard interperiod change limits."""
    return float(np.minimum(np.minimum(f, capacity).sum(axis=1), budget).sum())


def proportional_entitlement(f, capacity, budget):
    """Share each month's available service in proportion to capped forecasts."""
    eligible = np.minimum(f, capacity)
    total = eligible.sum(axis=1)
    share = np.divide(np.minimum(total, budget), total, out=np.zeros_like(total, dtype=float),
                      where=total > 0)
    return eligible * share[:, None]


def frontier_slice(problem, radius, service_fraction, protections, *, fairness_fraction=0.0):
    """Return cost-minimizing plans for one service floor and several risk caps.

    Protection interpolates from the least-cost plan's weighted surge shortage
    to the minimum achievable shortage conditional on both service floors.
    Optional park minima reserve a fraction of proportional entitlement.
    """
    p = validate_problem(problem)
    if p["max_change"] is not None:
        raise ValueError("hard change limits invalidate the service bound")
    protections = tuple(protections)
    if not protections or any(type(v) not in (float, int) or not 0 <= v <= 1
                              for v in (service_fraction, fairness_fraction, *protections)):
        raise ValueError("provide fractions in [0, 1] and at least one protection level")
    f = p["demand"]
    upper = f + _array(radius, "radius", f.shape)
    w = p["unmet_penalty"].ravel()
    periods, sites = f.shape
    n = f.size
    threshold = service_fraction * service_maximum(f, p["capacity"], p["budget"])
    # Variables in contiguous blocks: x (reserved), y (forecast served), a (change).
    lower = fairness_fraction * proportional_entitlement(f, p["capacity"], p["budget"])
    bounds = (list(zip(lower.ravel(), np.minimum(upper, p["capacity"]).ravel()))
              + [(0, v) for v in f.ravel()] + [(0, None)] * n)
    cost = np.r_[p["operating_cost"].ravel(), np.zeros(n), np.tile(p["adjustment_cost"], periods)]
    # With x <= upper, worst shortage is w @ upper + risk @ [x,y,a].
    risk = np.r_[-w, np.zeros(2 * n)]
    rows, rhs = [], []

    def add(terms, limit):
        row = np.zeros(3 * n)
        for index, coefficient in terms.items():
            row[index] = coefficient
        rows.append(row)
        rhs.append(limit)

    add({n + j: -1 for j in range(n)}, -threshold)
    for t in range(periods):
        add({t * sites + i: 1 for i in range(sites)}, p["budget"][t])
        for i in range(sites):
            j = t * sites + i
            add({n + j: 1, j: -1}, 0)
            for sign in (-1, 1):
                terms = {j: sign, 2 * n + j: -1}
                if t:
                    terms[j - sites] = -sign
                add(terms, 0 if t else sign * p["initial_allocation"][i])

    def optimize(objective, cap=None):
        a, b = (rows, rhs) if cap is None else (rows + [risk], rhs + [cap])
        # At the minimum-risk endpoint the cap can bind to machine precision.
        # Retry the identical LP without presolve if eliminations reject that face.
        for presolve in (True, False):
            res = linprog(objective, A_ub=a, b_ub=b, bounds=bounds, method="highs-ds",
                          options={"primal_feasibility_tolerance": 1e-8,
                                   "dual_feasibility_tolerance": SOLVER_TOLERANCE,
                                   "presolve": presolve})
            if res.success:
                break
        if not res.success:
            raise AllocationSolveError(res.status, res.message)
        return res

    cheap = optimize(cost)
    safest = optimize(risk)
    start = float(risk @ cheap.x)
    best = float(safest.fun)
    plans = []
    for level in protections:
        cap = (1 - level) * start + level * best
        result = cheap if level == 0 else optimize(cost, cap)
        x = result.x[:n].reshape(f.shape)
        changes = np.abs(np.diff(np.vstack((p["initial_allocation"], x)), axis=0))
        actual_cost = (p["operating_cost"] * x + p["adjustment_cost"] * changes).sum()
        risk_limit = float(w @ upper.ravel() + cap)
        loss = float(w @ np.maximum(upper - x, 0).ravel())
        served = float(np.minimum(f, x).sum())
        error = max(0., (lower - x).max(), (x - np.minimum(p["capacity"], upper)).max(),
                    (x.sum(axis=1) - p["budget"]).max(), threshold - served,
                    loss - risk_limit, abs(result.fun - actual_cost))
        if error > TOLERANCE:
            raise ArithmeticError(f"invalid plan, maximum residual {error}")
        plans.append(dict(allocation=x.tolist(), service_floor=threshold, risk_cap=risk_limit,
                          protection=level, residual=float(error)))
    return plans


def nondominated(points):
    """Mask for minimizing cost, maximizing service and minimizing risk.

    Equal triples retain all policy labels. Compare six-decimal published values.
    """
    values = np.asarray(points, dtype=float)
    if values.ndim != 2 or values.shape[1] != 3 or not np.isfinite(values).all():
        raise ValueError("expected finite (cost, service, risk) triples")
    v = np.round(values, 6) * [1, -1, 1]
    return [not np.any(np.all(v <= row, axis=1) & np.any(v < row, axis=1)) for row in v]
