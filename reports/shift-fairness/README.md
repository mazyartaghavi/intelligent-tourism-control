# Can a fairness controller adapt when visitor volumes shift?

**22 December 2026 · Distribution-shift-aware reinforcement learning · Three national parks**

The [previous controller](../adaptive-fairness/README.md) classified every quarter of 2022–2025 as high demand. Replacing its fixed threshold with a rolling comparison reduced that count from **16 of 16 to 5 of 16**. Did those new distinctions lead to better decisions?

**Sometimes.** The rolling policy improved mean annual return over a matched static learner in two of four capacity settings and tied in two. It beat the fixed 90% rule only with higher local ceilings. A policy that fell back to the fixed rule on unfamiliar inputs matched it in three settings and trailed slightly in one. It invoked the fallback in **13 of 16 quarters** per setting.

![Return differences versus fixed 90% across four capacity settings, historical periods and simulated shifts](returns.png)

[All scores](summary.csv) · [State, action and fallback log](quarters.csv) · [Fitted Q values](q_values.csv) · [Park-level decisions](decisions.csv) · [Policy code](../../src/tourism_control/control/shift_q.py) · [Experiment](../../scripts/evaluation/shift_fairness.py)

## Historical replay

The table reports mean discounted annual return. Higher values are preferable under the stated reward. Compare policies within a row because available resources differ between rows.

| 2022–2025 capacity setting | Fixed 90% | Earlier learner | Matched static | Rolling | Rolling + park mix | Guarded |
|---|---:|---:|---:|---:|---:|---:|
| 50% budget | **0.34291** | 0.32472 | 0.32472 | 0.32472 | 0.31675 | 0.34284 |
| 65% budget | **0.73068** | 0.70678 | 0.70678 | 0.70678 | 0.70678 | **0.73068** |
| 80% budget | 1.09177 | 1.05893 | 1.05893 | 1.09022 | **1.09417** | 1.09177 |
| Higher ceilings | 0.69588 | 0.69243 | 0.69243 | **0.70406** | 0.68236 | 0.69588 |

- **Standard budget.** Rolling normalization changed two first-quarter choices from 50% to 75%, yet the realized scores stayed the same. Different minimum reservations can lead to identical allocations. The guarded policy matched the fixed rule's score and average minimum coverage of 50.88%.
- **Higher ceilings.** Rolling normalization raised average minimum coverage from 48.64% to 49.49% relative to the fixed rule. Total service was unchanged and worst-case weighted shortage rose 5.21%. The combined score rewards the coverage gain under these weights.
- **80% budget.** The park-mix learner beat the fixed rule by 0.00240 return units. It increased average minimum coverage by 0.12 percentage points but served about 64,616 fewer visit equivalents over four years.
- **Earlier period.** During 2019–2021 the guarded policy exceeded the fixed rule in all four settings by 0.00009 to 0.01285 return units. It used the fallback in nine of 12 quarters. That advantage did not persist in the later replay.

**Practical implication.** Retain the fixed 90% rule as the reference for this benchmark. A more varied demand signal improved some decisions, but the historical comparisons provide limited support for routinely switching floors. The headline counts reuse the same quarterly demand series across settings.

## Stress tests

To model a sustained shift, multiply all three visit series by 0.8 or 1.2 from January 2021 onward, then replay 2022–2025. The change affects lagged forecasts, rolling references and simulated requests. Training data, action values, capacity, costs and surge margins stay fixed. A uniform multiplier preserves park shares. By 2025 the forecast year and all three comparison years share the multiplier, so the rolling ratio returns to its unscaled value.

| Scenario | Rolling high quarters | Guard fallback per setting | Rolling minus fixed return, standard budget | Guarded minus fixed return, standard budget |
|---|---:|---:|---:|---:|
| 2019–2021 observed | 3/12 | 9/12 | −0.00022 | +0.00621 |
| 2022–2025 observed | 5/16 | 13/16 | −0.02389 | 0.00000 |
| Simulated 20% decrease | 1/16 | 12/16 | +0.01032 | 0.00000 |
| Simulated 20% increase | 7/16 | 14/16 | −0.02779 | 0.00000 |

The rolling learner exceeded the fixed rule in three settings under the decrease and in none under the increase. The guarded policy tied the fixed rule across all eight stress comparisons. In the increase scenario it chose 90% every quarter, including the two quarters per setting when its learned action was allowed. Matching a fallback is weak evidence of independent learning performance.

## Model and controls

The [visit panel](../../data/processed/nps-recreation-visits-2010-2025.csv) contains 2010–2025 recreation estimates for Acadia, Shenandoah and Great Smoky Mountains from the [National Park Service data package](https://doi.org/10.57830/2317666). The replay uses observed visits as a proxy for demand. Allocations, costs, stress scenarios and service outcomes are simulated.

### Seasonal normalization and support

Let $V_{y,q}$ be total visits across parks in quarter $q$ of year $y$. For a decision in year $t$, the forecast uses the corresponding quarter of $y=t-1$. Define the rolling ratio and Great Smoky Mountains share as

$$
R_{y,q}=\frac{V_{y,q}}{\operatorname{median}(V_{y-1,q},V_{y-2,q},V_{y-3,q})},
\qquad
H_{y,q}=\frac{V_{\mathrm{GRSM},y,q}}{V_{y,q}}.
$$

Each state includes calendar quarter and the previous reservation floor. The three matched encoders differ in the additional signal they use. Each binary indicator is one when its input exceeds its seasonal training median.

| Policy in CSV | Signal and decision |
|---|---|
| F90 | Always reserve at least 90% of each park's capped proportional share. |
| legacy | Refit the original volume split using 2010–2018 forecast years. |
| static | Use absolute volume with matched 2013–2018 forecast years. |
| rolling | Replace volume with the rolling ratio. |
| mix | Use the rolling ratio and park-share indicators together. If the joint cell is empty, use the rolling table. |
| guarded | Use the mix action only when at least two distinct training forecast years occupy the joint cell and both continuous features lie within their seasonal training ranges. Otherwise choose 90%. |

The guard uses a heuristic support check. Two annual observations do not establish statistical confidence, and separate ranges can miss unfamiliar combinations. Only the rolling reference changes during replay. Q values, bin cutoffs and support ranges are frozen. No current-quarter visits enter action selection.

### Learning, constraints and scoring

1. Calibrate capacity, fixed stress margins and the [constrained allocation menu](../adaptive-fairness/README.md#experimental-design) using 2010–2018. At each quarter, solve for four feasible reservation floors (50%, 75%, 90%, 100%). Retain the earlier 99% aggregate service target, full surge protection and actual switching charges. Reset commitments each January.
2. For matched training, pair each forecast year in 2013–2018 with every different outcome year from 2010–2018. The three preceding years needed for normalization explain the shorter forecast window. This produces 48 synthetic year pairs per capacity setting. The matched static control isolates the change in state representation from the shorter sample.
3. Enumerate all reachable previous floors and candidate actions. Fit the three encoders on the same 2,496 transitions per setting using [backward tabular Q iteration](../../src/tourism_control/control/fair_q.py). For each state and action, average the immediate reward plus 0.95 times the best next-state value. Quarter four has zero continuation. The guarded policy reuses the fitted mix table.
4. Replay each frozen policy separately. Score the actual prior allocation when changing quarters. Report mean annual discounted return, coverage, service, cost, surge shortage, action counts and fallback frequency.

The quarterly reward is $0.5M + 0.25V/D - 0.125C/B - 0.125L/U$. Here $M$ averages each month's lowest park service fraction, $V/D$ is the share of requests served, $C/B$ is modeled operating and adjustment cost per available capacity unit, and $L/U$ is weighted shortage divided by weighted upper demand. The relative weights are experimental choices.

These windows were examined in prior work. Reused years and synthetic pairs are dependent. The comparison supports descriptive conclusions about this menu and reward. It cannot establish field performance, causal effects or fairness for individual visitors. A future test could freeze the guard before collecting a new season and record the cost of every fallback against alternative feasible actions.

## Reproduce locally

Use Python 3.13 with the [locked dependencies](../../requirements-milestone-lock.txt) from the repository root.

~~~sh
python -m pip install -r requirements-milestone-lock.txt
python scripts/evaluation/shift_fairness.py --output reports/local-reproduction/shift-fairness
python scripts/evaluation/plot_shift_fairness.py reports/local-reproduction/shift-fairness
python -m unittest discover -s tests/unit
~~~

The archive contains 96 summary rows, 1,440 policy-quarter records, 12,960 park-month decisions and 1,664 matched state-action values. The [tests](../../tests/unit/test_shift_fairness.py) check information timing, scale behavior, fallback logic, learned choices, constraints, scores and reproduction of the earlier learner and fixed baseline. Four CSVs and the [chart](../../scripts/evaluation/plot_shift_fairness.py) reproduced byte for byte on a second local run.
