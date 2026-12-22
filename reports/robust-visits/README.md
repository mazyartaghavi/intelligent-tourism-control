# Does planning for demand surges improve service?

**22 December 2026 · Three national parks · January 2022 to December 2025**

The [forecast study](../visit-intervals/README.md) found that updating prediction intervals widened them by a factor of 2.58. Would a planner using those wider intervals allocate capacity differently?

**Local limits determined whether the interval choice mattered in this replay.** At the original ceilings, fixed and rolling intervals produced identical reservations for each protection level, across all three shared budgets. Raising local ceilings while holding the shared budget constant made the choice consequential. Planning for simultaneous surges using rolling intervals reduced worst-case cost by **2.48%** but increased cost against recorded visits by **2.56%** and served **4.43% fewer** visit equivalents.

![Changes in simulated surge cost, replay cost and service relative to point planning](tradeoffs.png)

[Model implementation](../../src/tourism_control/optimization/robust.py) · [Experiment](../../scripts/evaluation/robust_visits.py) · [Summary](summary.csv) · [Quarterly scores](quarters.csv) · [Individual decisions](decisions.csv) · [Tests](../../tests/unit/test_robust_visits.py)

## Reading the experiment

At each quarter's start, the planner reserves capacity for three months before observing visits. The **point** policy optimizes for the same month last year. Six **robust** policies use either fixed or rolling forecast errors and allow up to one, two or three parks to experience a surge each month. Each policy pays for the capacity it reserves and for changes from its own preceding allocation.

We score each plan twice. **Replay cost** uses historical visit counts as a proxy for demand. **Surge cost** uses the worst demand in a specified uncertainty set, holding that plan fixed. Both include operating costs, changes in reservations and weighted shortages. Served volume counts the smaller of visits and reservations in each park-month. Costs are synthetic objective units. All service outcomes are simulated.

### Original capacity assumptions

Local ceilings equal 110% of each park's median visits for that calendar month in 2010–2018. The shared monthly budget is 65% of their sum. The table uses a common all-park rolling surge test for every row. Totals are in millions over the four years.

| Policy | Replay cost ↓ | Served ↑ | Unused reservations ↓ | Surge cost ↓ |
|---|---:|---:|---:|---:|
| Point forecast | 104.2954 | 40.0547 | 0.0760 | 192.4630 |
| Fixed or rolling, up to 1 or 2 surges | 104.2824 | 40.0547 | 0.0760 | 192.4500 |
| Fixed or rolling, up to 3 surges | 104.2546 | 39.9893 | 0.1515 | 192.1957 |

- **Limited protection** reduced replay cost by 0.0124% with unchanged total service. Only one of 16 quarters contributed to that gain. About 3,604 visit equivalents shifted from Great Smoky Mountains to higher-weighted Acadia.
- **Full protection** reduced replay cost by 0.0391% while serving 65,471 fewer visit equivalents. Seven quarters had lower cost, two had higher cost and seven tied. Unused reservations nearly doubled.
- **Lower cost can conceal lower service.** Full protection increased service at Acadia and Shenandoah, but the reduction at Great Smoky Mountains outweighed both gains. The assigned shortage weights explain why the objective can still improve.

### Sensitivity to capacity

The table compares rolling intervals with three possible surges against point planning within each setting. Negative cost changes favor robust planning. Negative service changes mean fewer visit equivalents served.

| Shared budget | Local ceiling | Surge cost change | Replay cost change | Service change |
|---|---:|---:|---:|---:|
| 50% | 110% | −0.103% | +0.022% | −0.290% |
| 65% | 110% | −0.139% | −0.039% | −0.163% |
| 80% | 110% | −0.152% | −0.059% | −0.123% |
| 65% | 150% | −2.482% | +2.565% | −4.431% |

The shared budget always uses the **original** ceilings as its denominator. The last row is an exploratory follow-up prompted by the first three runs. The point forecast reached or exceeded the ceiling in 122 of 144 park-months under the original limits and 51 under the higher limits. Relaxing local constraints gave the optimizer more room to reserve capacity above the forecast.

With higher ceilings, the rolling full-protection plan left 2.105 million reservations unused, compared with 0.287 million for point planning. Its replay cost was higher in 12 of 16 quarters. Fixed full protection also raised replay cost (+1.32%) and reduced service (−3.18%). This provides a reason to measure local limits and the cost of unused reservations before choosing a protection level.

## Mathematical formulation

For park $i$ and month $t$, let $f_{it}$ denote the point forecast, $r_{it}$ its upper error margin, $x_{it}$ reserved capacity and $w_i$ the shortage penalty. The monthly uncertainty set permits at most $\Gamma$ upward shocks. Each shock can add up to its margin. Worst-case shortage is monotone in demand, so the upper endpoints suffice. Downward errors are reflected in the historical replay through unused reservations.

$$
\min_{x,z}\ \sum_t \left[z_t+\sum_i\left(c_i x_{it}+k_i|x_{it}-x_{i,t-1}|\right)\right]
$$

Subject to $0\le x_{it}\le C_{it}$, $\sum_i x_{it}\le B_t$ and $z_t\ge0$, add one constraint per nonempty subset $S$ of parks in each month.

$$
z_t \ge \sum_{i\in S} w_i(f_{it}-x_{it}) +
\operatorname{TopSum}_{\Gamma}\{w_i r_{it}:i\in S\}
$$

The last term sums up to the largest $\Gamma$ entries in the subset. A sum of positive shortages equals the maximum signed shortage sum over all subsets, including the empty one. Maximizing over shock locations within each subset therefore gives the exact worst-case shortage. Absolute changes use two linear inequalities. With three parks the model needs seven subset rows per month. This implementation limits enumeration to small networks.

The point benchmark uses the [existing linear program](../../src/tourism_control/optimization/linear.py), which caps reservations at the forecast. Robust plans may reserve above it. Removing the forecast cap at zero protection preserved the point objective in all 64 matched quarterly checks. Each operating coefficient exceeds twice the change penalty, so reserving above a known point demand cannot pay for itself through smoother transitions.

The protection budget follows the idea in [Bertsimas and Sim (2004)](../../docs/related-work/papers/2004-bertsimas-price-of-robustness.md). Here it applies to demand inside a shortage objective. It gives no probability guarantee for simultaneous shocks.

## Data, timing and controls

The [archived panel](../../data/processed/nps-recreation-visits-2010-2025.csv) contains monthly recreation visit estimates from the [National Park Service data package](https://doi.org/10.57830/2317666). The [earlier allocation benchmark](https://github.com/mazyartaghavi/intelligent-tourism-control/blob/6739df90e13183f2c89afa1f3322b4c3a58733ff/reports/observed-visitation-2026-11-22/README.md) supplies the baseline and coefficients.

| Park | Shortage weight | Operating cost | Change penalty |
|---|---:|---:|---:|
| Acadia | 5.0 | 0.80 | 0.35 |
| Shenandoah | 3.0 | 0.85 | 0.35 |
| Great Smoky Mountains | 1.5 | 0.90 | 0.35 |

1. Start each policy at zero in January 2022. At each quarterly origin use records through two months before the origin. The source is a finalized release with an assumed reporting lag.
2. Compute the 34th smallest of 36 absolute year-over-year errors per park using the [interval code](../../scripts/evaluation/visit_intervals.py). Fixed margins use December 2015 to November 2018. Rolling margins use the latest 36 available months.
3. Solve for all three months, carry the final reservation into the next quarter and score against the observed panel and six common surge scenarios. Future forecast histories remain the recorded series under all scenarios.
4. Sum quarterly costs and service by policy and setting. Each column such as **rolling_g3** in the summary scores every policy under the same shock rule. Compare rows within a column. The chart uses rolling_g3 for both policies.

These are paired historical comparisons on previously examined years. The 448 plans reuse the same 16 quarters. They are dependent observations. Recorded visits reflect actual access conditions and can include repeat visits. True unconstrained demand, capacities, staffing costs and visitor responses were unavailable. No field savings, causal effects or statistical significance are inferred.

## Reproduce locally

Use Python 3.13 with the [locked packages](../../requirements-milestone-lock.txt). From the repository root, run

~~~sh
python -m pip install -r requirements-milestone-lock.txt
python -m unittest discover -s tests/unit
python scripts/evaluation/robust_visits.py --output reports/local-reproduction/robust-visits
python scripts/evaluation/plot_robust_visits.py reports/local-reproduction/robust-visits
~~~

The study covers 7 policies × 4 settings × 16 quarters = **448 plans** and **4,032 park-month decisions**. All plans passed feasibility checks with maximum physical violation below $10^{-9}$ against a tolerance of $10^{-7}$. The tests include exact small cases, exhaustive shock scoring, the reporting lag, independent cost reconstruction and regression against the earlier point benchmark. The three CSV files and figure reproduced byte for byte locally. Displayed values are rounded from unrounded totals. CSV results retain six decimals for costs and quantities, with residuals recorded separately.
