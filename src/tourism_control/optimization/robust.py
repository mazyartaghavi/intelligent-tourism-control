"""Exact small-network robust counterpart for monthly demand surges."""
from itertools import combinations

import numpy as np
from scipy.optimize import linprog

from .linear import (AllocationSolveError, SOLVER_TOLERANCE, TOLERANCE,
                     _array, evaluate_allocation, validate_problem)


def stress_loss(forecast, radius, weights, allocation, gamma):
    """Independent scoring: add the largest increases in weighted shortage."""
    base = np.maximum(forecast - allocation, 0)
    surge = np.maximum(forecast + radius - allocation, 0)
    increments = np.sort(weights * (surge - base), axis=1)
    return (weights * base).sum(axis=1) + increments[:, forecast.shape[1] - gamma:].sum(axis=1)


def solve_robust(problem, radius, gamma):
    """Minimize worst cost over at most gamma upward shocks per period.

    Demand is the point forecast. Reservations may exceed it up to physical
    capacity. The subset formulation is intended for small planning windows.
    """
    p = validate_problem(problem)
    f = p["demand"]
    periods, sites = f.shape
    if type(gamma) is not int or not 0 <= gamma <= sites:
        raise ValueError("gamma must be an integer from zero to the site count")
    if sites > 8 or periods > 12 or p["max_change"] is not None:
        raise ValueError("supports up to 8 sites, 12 periods and no hard change limits")
    r = _array(radius, "radius", f.shape)
    w = p["unmet_penalty"]
    n = f.size
    # Variables: reservations, absolute changes, worst weighted shortage per month.
    c = np.r_[p["operating_cost"].ravel(), np.tile(p["adjustment_cost"], periods),
              np.ones(periods)]
    bounds = [(0, cap) for cap in p["capacity"].ravel()] + [(0, None)] * (n + periods)
    rows, rhs = [], []

    def add(coefficients, limit):
        row = np.zeros(len(c))
        for col, value in coefficients.items():
            row[col] = value
        rows.append(row)
        rhs.append(limit)

    for t in range(periods):
        start = t * sites
        add({start + i: 1 for i in range(sites)}, p["budget"][t])
        for i in range(sites):
            j = start + i
            for sign in (-1, 1):
                terms = {j: sign, n + j: -1}
                if t:
                    terms[j - sites] = -sign
                add(terms, 0 if t else sign * p["initial_allocation"][i])
        # Positive-part sums equal the maximum over all subsets of sites.
        # On each subset the adversary picks the gamma largest weighted radii.
        for size in range(1, sites + 1):
            for subset in combinations(range(sites), size):
                terms = {start + i: -w[t, i] for i in subset}
                terms[2 * n + t] = -1
                impacts = sorted((w[t, i] * r[t, i] for i in subset), reverse=True)
                add(terms, -sum(w[t, i] * f[t, i] for i in subset) - sum(impacts[:gamma]))

    result = linprog(c, A_ub=rows, b_ub=rhs, bounds=bounds, method="highs-ds",
                     options={"primal_feasibility_tolerance": SOLVER_TOLERANCE,
                              "dual_feasibility_tolerance": SOLVER_TOLERANCE})
    if not result.success:
        raise AllocationSolveError(result.status, result.message)
    x = result.x[:n].reshape(f.shape)
    check = evaluate_allocation(dict(problem, demand=problem["capacity"]), x,
                                realized_demand=problem["demand"])
    worst = stress_loss(f, r, w, x, gamma).sum()
    cost = worst + check["operating_cost"] + check["adjustment_cost"]
    residual = max(check["max_constraint_violation"], np.max(np.asarray(rows) @ result.x - rhs))
    if residual > TOLERANCE or abs(cost - result.fun) > TOLERANCE:
        raise ArithmeticError("robust solution failed independent feasibility or cost check")
    return {"allocation": x.tolist(), "objective": float(cost), "residual": float(residual)}
