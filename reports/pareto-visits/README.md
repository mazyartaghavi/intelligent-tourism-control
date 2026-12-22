# How much service can a planner gain for a higher operating cost?

**22 December 2026 · Multi-objective robust capacity planning · 2022–2025 replay**

The [previous study](../robust-visits/README.md) found that planning for simultaneous surges could reduce service. This study gives planners separate controls for forecast service and surge protection. It compares operating and adjustment cost, visits served and worst-case weighted shortage across 27 policies in each of four capacity settings.

**In the standard setting, the least costly tested Pareto policy that improved service at every park without increasing surge risk served 541,088 additional visit equivalents (+1.35%).** Operating and adjustment cost rose 2.49% and worst-case weighted shortage fell 0.77% relative to point planning. These are four-year totals from a simulation using observed visits. No field intervention took place.

![Standard capacity scenario showing cost, service, weighted shortage and annual differences](front.png)

[All outcomes](summary.csv) · [Replay front](front.csv) · [Decision screens](choices.csv) · [Quarterly results](quarters.csv) · [Individual allocations](decisions.csv)

## Two ways to choose among efficient policies

The comparison uses a **Pareto front**. A policy drops out if another costs no more, serves at least as many visit equivalents and has no greater surge shortage, with a strict improvement in at least one measure. Costs include reservations and changes between months. Shortage penalties are reported separately to make the trade-off visible. The previous study's combined cost included those penalties.

We applied two illustrative selection rules after the replay. Both require worst-case weighted shortage no higher than point planning. The first maximizes total service under a 2% cost increase limit. The second minimizes cost while requiring a strictly positive four-year service gain at each park. Both select from the sampled replay front.

| Standard setting | Cost change | Service change | Surge shortage change | Acadia | Shenandoah | Great Smoky Mountains |
|---|---:|---:|---:|---:|---:|---:|
| S99-P75 · 2% cost limit | +1.75% | +423,569 | −0.39% | +3,604 | −889 | +420,854 |
| S99-P100 · every park gains | +2.49% | +541,088 | −0.77% | +3,604 | +92,161 | +445,323 |

The extra protection shifted the largest incremental gain to Shenandoah. Across all three parks, S99-P100 delivered about 117,518 more visit equivalents than S99-P75 at an additional 289,045 modeled cost units. The difference between the rounded totals varies by one visit equivalent.

**Consistency over time.** S99-P100 increased aggregate service in each year relative to point planning. At quarterly resolution, five quarters gained service, three lost service and eight tied. Acadia's four-year gain came from one quarter. A manager requiring improvement every quarter would need a different criterion.

### What the original baselines achieved

All values below are four-year totals in millions. Cost and shortage are separate model quantities. Service is measured in visit equivalents. The **rolling-3** comparator is the earlier model that minimized the sum of cost and worst-case weighted shortage each quarter.

| Policy | Operating and adjustment cost ↓ | Service ↑ | Worst weighted shortage ↓ |
|---|---:|---:|---:|
| Point plan | 39.0000 | 40.0547 | 153.4630 |
| Rolling-3 | 39.0119 | 39.9893 | 153.1838 |
| S99-P75 | 39.6820 | 40.4783 | 152.8685 |
| S99-P100 | 39.9710 | 40.5958 | 152.2888 |

### Sensitivity to available capacity

The shared budget is a physical capacity limit. The 2% limit above applies to modeled operating and adjustment cost. All changes below refer to the corresponding point plan within the same setting.

| Capacity setting | Distinct replay front outcomes | Lowest-cost front policy with gains at every park and no higher risk | Cost change | Additional service | Surge shortage change |
|---|---:|---|---:|---:|---:|
| Tight · 50% budget | 25 | S99-P100 | +2.36% | +355,970 | −0.51% |
| Standard · 65% budget | 25 | S99-P100 | +2.49% | +541,088 | −0.77% |
| Loose · 80% budget | 23 | S97.5-P75 | +1.52% | +345,586 | −0.57% |
| Higher local ceilings · 65% budget | 27 | S99-P50 | +1.09% | +275,368 | −0.42% |

Most candidates traded off at least one objective. Only S95-P75 in the loose setting was strictly dominated, including by the point plan. Several policy labels yielded identical objective triples. The front file preserves ties, while the counts and chart collapse duplicates within each setting. Closely spaced points can overlap in the chart.

## Model and experimental design

**Inputs.** The [archived monthly panel](../../data/processed/nps-recreation-visits-2010-2025.csv) comes from the [National Park Service visitor statistics release](https://doi.org/10.57830/2317666). For each calendar month, the local ceiling is 110% of the park's 2010–2018 median for that month, or 150% in the higher-ceiling setting. The shared budget always uses the sum of the original 110% ceilings as its reference. We retain the [prior cost coefficients and weights](../robust-visits/README.md#data-timing-and-controls).

**Information available.** Each quarterly plan uses only observations through the second month before its start. The forecast $f_{it}$ is the same month last year. The [rolling margin](../visit-intervals/README.md) $r_{it}$ is the 34th smallest of 36 available absolute year-over-year errors at that park. The stress test permits simultaneous upward deviations of up to those margins at all three sites. Because shortage increases with demand, the worst case occurs at $u=f+r$. There is no joint probability claim.

**Three objectives.** For site $i$ and month $t$, reserve $x_{it}$, bounded by the local ceiling and the surge upper endpoint. Reservations across sites cannot exceed monthly budget $B_t$. Each policy begins at zero and carries its own final reservation into the next quarter. With operating rates $c$, change charges $k$ and shortage weights $w$, define

$$
C(x)=\sum_{i,t}\left(c_i x_{it}+k_i |x_{it}-x_{i,t-1}|\right)
$$

$$
S(x;d)=\sum_{i,t}\min(x_{it},d_{it}),\qquad
R(x)=\sum_{i,t}w_i\max(0,u_{it}-x_{it}).
$$

Minimize $C$ and $R$ and maximize $S$. Risk here means the total weighted shortage under the surge scenario. It includes shortages that already exist under ordinary demand. To calculate planning service use $d=f$. For replay service use the recorded visits. Unused capacity is still charged.

### Epsilon-constraint algorithm

Each policy label encodes a service fraction and a protection fraction. **S99-P75** requires 99% of maximum feasible forecast service for the quarter and closes 75% of the available gap in worst-case shortage. The 99% refers to feasible service under the budget, and the 75% describes a trade-off between two plans. Neither is a forecast confidence level.

1. Compute the maximum feasible forecast service $M=\sum_t\min(B_t,\sum_i\min(f_{it},C_{it}^{local}))$. There are no hard intermonth change limits.
2. Require $S(x;f)\ge sM$ for $s$ in 90%, 95%, 97.5%, 99% or 100%. Solve once for minimum cost and once for minimum risk at this floor. Denote their shortage values by $R_0$ and $R_*$.
3. For protection $p$ in 0%, 25%, 50%, 75% or 100%, minimize cost subject to the same service floor and $R(x)\le(1-p)R_0+pR_*$. A zero protection setting retains the cost-minimizing plan. The cost endpoint uses the solver's returned optimum in a tie.
4. Commit the whole quarter, record outcomes and update the previous allocation. Repeat for 16 quarters using the same policy settings. Compare the 25 policies and two baselines within each capacity setting.
5. Filter four-year objective triples for dominance, once with forecast service and once with replay service. The two membership flags agree here. Comparisons use six-decimal totals. Selection rules use replay outcomes and are retrospective.

The [solver](../../src/tourism_control/optimization/pareto.py) uses linear auxiliary variables for absolute changes and forecast service. Service variables are bounded by reservations and forecasts, and their sum must meet the floor. Risk is linear under the upper bound on reservations. This allows an exact linear solve at each sampled constraint pair. The [multi-objective literature note](../../docs/related-work/papers/2002-deb-nsga-ii.md) gives background on nondominance. The finite policy grid and quarterly decisions yield a sampled front, with no guarantee of covering the continuous four-year frontier.

## Verification and limits

The experiment covers **108 policy-setting combinations, 1,728 quarterly plans and 15,552 park-month decisions**. The maximum recorded numerical check residual was below $5\times10^{-9}$ with an acceptance threshold of $10^{-7}$. The implementation checks physical limits, service floors, risk caps and reconstructed costs. At a binding risk endpoint it can retry the same problem without solver presolve. The [tests](../../tests/unit/test_pareto_visits.py) independently reconstruct costs, service, lagged margins, risk, previous allocations, both front memberships and the prior baseline results. CSV rounding is allowed for in the file checks.

All policies reuse the same historical period and synthetic operating assumptions. Recorded visits reflect access conditions and possible repeat visits. The comparison cannot identify unconstrained demand or establish real savings. The two decision screens were examined after seeing the results. A prospective evaluation would fix the rule before collecting new data and check service losses at each site over shorter periods.

### Reproduce

Use Python 3.13 and the [locked dependencies](../../requirements-milestone-lock.txt) from the repository root. The [runner](../../scripts/evaluation/pareto_visits.py) and [plot script](../../scripts/evaluation/plot_pareto_visits.py) use the included panel.

~~~sh
python -m pip install -r requirements-milestone-lock.txt
python scripts/evaluation/pareto_visits.py --output reports/local-reproduction/pareto-visits
python scripts/evaluation/plot_pareto_visits.py reports/local-reproduction/pareto-visits
python -m unittest discover -s tests/unit
~~~

The five CSV files and chart reproduced byte for byte in a second local run. Rendering and solver tie choices can vary across environments.
