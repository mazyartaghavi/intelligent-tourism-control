# Does a stronger reservation floor improve service at the least-served park?

**22 December 2026 · Fairness-constrained robust allocation · 2022–2025 historical replay**

In **all 36 matched comparisons**, reserving 90% of each park's proportional share produced higher average minimum coverage than reserving 100%. The advantage ranged from **0.84 to 8.97 percentage points**. The 90% rule also had lower operating and adjustment cost and lower worst-case weighted shortage in every pair. **The 100% rule served more visits overall in every pair.**

These are simulated decisions using historical recreation visits at Acadia, Shenandoah and Great Smoky Mountains. Fairness here concerns service across locations. The data cannot establish equal access for individual visitors or demographic groups.

![Mean monthly minimum coverage by floor and paired differences across all four settings](coverage.png)

[36 matched pairs](pairs.csv) · [All 216 outcomes](summary.csv) · [Four-objective front](front.csv) · [Quarterly plans](quarters.csv) · [Park-month decisions](decisions.csv)

## What the floor protects

Each month, calculate what each park would receive if available capacity were shared in proportion to its forecast, capped at its local ceiling. A 90% floor guarantees at least 90% of **that allocation** to each park. It leaves the planner some discretion to respond to surge risk and changing operating costs.

To evaluate the plans, divide each park's simulated service by its recorded visits and take the lowest of the three rates each month. Average those 48 monthly minima with equal weight. The least-served park can change from month to month. A higher average can coexist with a poor outcome in a particular month.

## What changed in the earlier study's reference policy?

The [preceding Pareto analysis](../pareto-visits/README.md) highlighted S99-P100. It requires 99% of feasible forecast service across the quarter and minimizes the worst weighted shortage before minimizing cost. Here we hold those settings and the standard 65% capacity budget fixed and vary only the monthly reservation floor. Percentage changes use the same policy with no park floor as the reference.

| Floor | Mean minimum coverage ↑ | Lowest single coverage ↑ | Mean park gap ↓ | Months below 50% ↓ | Cost change | Service change | Surge shortage change |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 47.62% | 39.98% | 42.91 pp | 31 | — | — | — |
| 25% | 47.62% | 39.98% | 42.91 pp | 31 | 0.00% | 0.00% | 0.00% |
| 50% | 47.62% | 39.98% | 42.91 pp | 31 | 0.00% | 0.00% | 0.00% |
| 75% | 48.31% | 39.98% | 39.78 pp | 30 | +0.27% | +0.26% | +0.55% |
| 90% | 50.88% | 39.98% | 24.47 pp | 22 | −0.14% | +0.31% | +4.93% |
| 100% | 43.19% | 19.27% | 20.65 pp | 36 | +0.76% | +0.36% | +10.91% |

The gap is the monthly highest minus lowest coverage in percentage points, averaged across months. A month counts as below 50% if any park falls below half. Full proportional allocation narrowed the gap further while reducing minimum coverage. The two fairness measures therefore favor different decisions.

**Where the service went.** Compared with no floor, the 90% rule increased total service by approximately 126,021 visit equivalents. Great Smoky Mountains gained 3,214,510, while Acadia lost 1,340,561 and Shenandoah lost 1,747,928. The higher average minimum came with substantial redistribution. The single worst coverage stayed at 39.98%.

**A forecast miss in February 2022.** Shenandoah's forecast was 9,991 visits and its observed count was 34,383. Full proportional allocation reserved 6,627 visit equivalents there, covering 19.27%. With a 90% floor the optimizer could assign 17,549, the local ceiling. The remaining discretion mattered when the point forecast understated demand.

## How consistent was the effect?

Each row compares the same nine combinations of service and surge protection at 90% and 100% park floors. The final column counts distinct nondominated outcome vectors over **all six** floors in that setting.

| Setting | Mean minimum coverage advantage at 90% vs. 100% | Distinct front outcomes |
|---|---:|---:|
| Tight, 50% budget | +3.40 to +5.74 pp | 36 |
| Standard, 65% budget | +5.18 to +7.72 pp | 25 |
| Loose, 80% budget | +7.81 to +8.97 pp | 17 |
| Higher ceilings, 65% budget | +0.84 to +3.35 pp | 42 |

Against **no floor**, 90% increased mean minimum coverage in 35 of 36 comparisons and increased weighted surge shortage in all 36. This distinction is important when choosing a baseline. The 90% versus 100% comparison was selected after examining the six levels. The findings do not establish a universally best floor.

## Formulation and experiment

For month $t$ and park $i$, let $f_{it}$ be predicted visits, $L_{it}$ the local ceiling and $B_t$ shared capacity. Set $e_{it}=\min(f_{it},L_{it})$ and $E_t=\sum_i e_{it}$. For positive $E_t$, the additional constraint on reservations $x$ is

$$
x_{it}\ \ge\ \alpha e_{it}\min(1,B_t/E_t),\qquad 0\le\alpha\le1.
$$

When $E_t=0$ all minima are zero. Their sum is $\alpha\min(B_t,E_t)$ and no minimum exceeds local capacity. The complete proportional allocation meets every lower bound and attains the maximum feasible forecast service. Thus these floors preserve feasibility under the model's shared limits and absence of hard change limits.

For recorded visits $d_{it}$ the location-level fairness score is

$$
F(x)=\frac{100}{48}\sum_{t=1}^{48}\min_{i:d_{it}>0}
\frac{\min(x_{it},d_{it})}{d_{it}}.
$$

All three series are positive throughout this replay. Only forecast information determines the reservation constraints. Historical coverage enters the analysis after the decisions.

1. Use the [archived panel](../../data/processed/nps-recreation-visits-2010-2025.csv) from the [National Park Service release](https://doi.org/10.57830/2317666). Forecast each quarter from the corresponding months one year earlier. Use data through the second month before each origin and the [rolling 36-error margin](../visit-intervals/README.md).
2. Apply the [previous capacity assumptions and weights](../robust-visits/README.md#data-timing-and-controls). Original ceilings are 110% of each park's 2010–2018 calendar-month median. Higher ceilings use 150% while retaining the original shared budget. Each policy starts at zero and carries its last reservation into the next quarter.
3. Cross quarterly service targets of 95%, 99% and 100% with protection levels of 50%, 75% and 100% and monthly floors of 0%, 25%, 50%, 75%, 90% and 100%. For example, S99-P100-F90 uses a 99% aggregate service target, full protection and a 90% local floor.
4. For each feasible set, recompute the cost-minimizing and shortage-minimizing endpoints of the [epsilon-constraint model](../pareto-visits/README.md#epsilon-constraint-algorithm). Protection closes the specified fraction of the gap between their weighted shortages. Absolute risk limits therefore change with the floor. Minimize reservation and adjustment costs subject to the resulting limits.
5. Within each setting, minimize cost and worst-case weighted shortage and maximize replay service and $F$. Keep a policy unless another is at least as good on all four measures and strictly better on one. Compare six-decimal totals. The front keeps tied labels. These are sampled policies, with 212 nondominated labels across the four settings.

The 36 pairs share observations and are dependent. They measure sensitivity to planning assumptions. Recorded visits are a proxy for requests under historical access conditions. Actual staffing, unconstrained demand, distributional preferences and operating costs were unavailable. A prospective study should fix the fairness criterion in advance and evaluate the implications of service losses at specific parks.

## Reproduce locally

Use Python 3.13 and the [locked dependencies](../../requirements-milestone-lock.txt) from the repository root.

~~~sh
python -m pip install -r requirements-milestone-lock.txt
python scripts/evaluation/fair_visits.py --output reports/local-reproduction/fair-visits
python scripts/evaluation/compare_fair_visits.py reports/local-reproduction/fair-visits
python scripts/evaluation/plot_fair_visits.py reports/local-reproduction/fair-visits
python -m unittest discover -s tests/unit
~~~

The [solver](../../src/tourism_control/optimization/pareto.py), [experiment](../../scripts/evaluation/fair_visits.py), [pairing script](../../scripts/evaluation/compare_fair_visits.py) and [figure generator](../../scripts/evaluation/plot_fair_visits.py) use the existing local panel. In the pairs file all differences are 90% minus 100%. The [tests](../../tests/unit/test_fair_visits.py) check zero-demand and analytical cases, earlier no-floor results, planning limits, timing, service, cost, surge exposure and dominance.

All **3,456 quarterly plans** passed the numerical checks. The largest recorded residual was below $5\times10^{-9}$ against a tolerance of $10^{-7}$. The archive includes **31,104 park-month decisions**. All five CSVs and the chart reproduced byte for byte locally.
