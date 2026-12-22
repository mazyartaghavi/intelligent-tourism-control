# When does learning to switch fairness floors help?

**22 December 2026 · Offline reinforcement learning for quarterly visitor capacity**

A fixed 90% reservation floor earned a higher mean annual return than the learned controller in **all four capacity settings** during 2022–2025. The same ordering held in 2019–2021. Training selected 90% from four fixed options before the replay. The adaptive and one-quarter policies made identical choices in all 112 matched setting-quarters.

**Decision for this benchmark.** Retain the fixed 90% rule as the reference. The learned controller sometimes improved one component, but its switches did not improve the combined outcome. In the standard setting, even perfect knowledge of future visits could add only 0.00256 return units over the fixed rule using these choices.

![Annual return differences and actual quarterly schedules by capacity setting](policy.png)

[Learned values and sample counts](q_values.csv) · [All policy scores](summary.csv) · [Quarterly choices](quarters.csv) · [Park-month allocations](decisions.csv) · [Learning code](../../src/tourism_control/control/fair_q.py) · [Experiment](../../scripts/evaluation/adaptive_fairness.py)

## Results

Higher return is preferable. The last two columns compare adaptive control with the fixed 90% rule. Coverage is the average of the lowest park service rate each month. Shortage measures exposure to simultaneous demand surges under the assigned park weights.

| 2022–2025 setting | Fixed 90% | Adaptive | Hindsight ceiling | Coverage change (pp) | Weighted shortage change |
|---|---:|---:|---:|---:|---:|
| 50% shared budget | 0.34291 | 0.32472 | 0.34361 | −0.84 | +2.39% |
| 65% shared budget | 0.73068 | 0.70678 | 0.73324 | −1.09 | +3.80% |
| 80% shared budget | 1.09177 | 1.05893 | 1.09828 | −1.58 | +5.28% |
| Higher local ceilings | 0.69588 | 0.69243 | 0.71146 | +0.42 | +6.70% |

**Standard setting.** Both policies served 40.722 million visit equivalents. The learned schedule reduced modeled operating and adjustment costs by about 24,848 units (0.062%). Average minimum coverage fell from 50.88% to 49.79% and weighted surge shortage rose from 103.48 to 107.41 million units. The fixed rule earned a higher return in each of the four years.

**Earlier replay.** In 2019–2021, the standard-setting scores were much closer, 0.68006 for the learned controller and 0.68028 for the fixed rule. The learned policy gained 0.24 percentage points of minimum coverage but incurred 4.84% more weighted surge shortage. The two windows share one historical time series.

### Why adaptation was limited

The state splits forecast volume at each calendar quarter's training median. Only four of the nine calibration years lie above each median. In replay, **27 of 28 quarters** were above their corresponding cutoffs, including all 16 quarters in 2022–2025. The controller consequently followed the same seasonal schedule each year in that later window. At the standard budget it chose 50%, 90%, 100% and 90% in quarters one through four.

This is evidence of a coarse demand signal under a change in visitation levels. It does not establish that all adaptive policies would fail. Previous choices can affect adjustment costs, but looking ahead did not change the actions relative to immediate reward maximization here. Future work could test a rolling demand ratio and richer state on a new time period, with the scoring weights fixed before evaluation.

## Experimental design

**Data and timing.** The [monthly panel](../../data/processed/nps-recreation-visits-2010-2025.csv) comes from the [National Park Service recreation visit estimates](https://doi.org/10.57830/2317666) for Acadia, Shenandoah and Great Smoky Mountains. The controller uses the corresponding quarter of the previous year as its forecast. All forecast inputs are available before each commitment. Current visits enter only after choosing the action, except for the explicitly labeled hindsight calculation.

**Training.** Each of the 72 ordered pairs of distinct years in 2010–2018 supplies a synthetic annual episode. One year provides the forecast and the other provides the realized visits. Whole years preserve seasonality and simultaneous changes across parks. Recombining years does not preserve actual annual transitions. These pairs reuse nine years of observations. They are not 72 independent samples.

**Feasible actions.** Each action reserves at least 50%, 75%, 90% or 100% of each park's [capped proportional allocation](../fair-visits/README.md#formulation-and-experiment). The percentage applies to that allocation, not to observed visits. A [robust linear program](../../src/tourism_control/optimization/pareto.py) requires 99% of feasible quarterly forecast service, minimizes weighted surge shortage, then minimizes cost at that shortage level. Local ceilings and monthly shared capacity are hard constraints. No claim is made about demographic fairness.

The four capacity settings and cost coefficients follow the [earlier robust allocation study](../robust-visits/README.md#data-timing-and-controls). Original local limits use 110% of calendar-month medians. The higher-ceiling setting uses 150% and the original 65% shared budget. Every candidate plan uses a zero reference allocation during proposal generation. Evaluation charges the actual change from the prior quarter's last reservation, starting from zero each January. This keeps the candidate menu common across policies and makes switching consequential.

For a fixed training-only stress margin, take the 88th smallest of 96 absolute year-over-year monthly errors per park in 2010–2018. Add it to the point forecast for each month. Annual resets, fixed margins and the common proposal menu differ from the previous rolling-margin experiment. Compare scores within this study.

### Learning and evaluation

The tabular state contains calendar quarter, a binary forecast-volume indicator and the previous floor (zero at the start of an episode). A separate table is fitted per capacity setting. Let $M$ be mean monthly minimum coverage as a fraction, $V$ served visits, $D$ recorded visits, $C$ operating plus adjustment cost, $B$ total available capacity, $R$ weighted shortage at the surge upper bounds and $U$ weighted upper-bound demand. All quantities refer to a quarter. Higher reward is better.

$$
r=0.50M+0.25V/D-0.125C/B-0.125R/U.
$$

These weights express an experimental preference for minimum coverage. They are not inferred from stakeholder data. A zero-visit park is treated as fully covered for that month. Every evaluated quarter has positive total visits, capacity and weighted upper demand.

1. Enumerate all actions for each simulated quarter and possible previous floor. Recompute service, shortage and switching costs. This gives 14,976 training transitions across four settings.
2. Fit tabular action values backwards from quarter four. Average the observed targets in each state-action group, with zero continuation at year end.
3. Freeze the tables. Choose the highest-valued action, breaking exact ties toward the lower floor. Evaluate the same schedules against recorded visits in 2019–2021 and 2022–2025.
4. Compare four fixed rules, their training-selected winner, the immediate-reward policy, the learned policy and a hindsight ceiling. The winner duplicates the F90 row. The ceiling uses dynamic programming with future visits over the same four choices. It cannot be used online.

$$
Q_t(s,a)=\operatorname{mean}_{j:(s_j,a_j)=(s,a)}
\left[r_j+0.95\max_b Q_{t+1}(s'_j,b)\right],\qquad Q_5=0.
$$

The immediate-reward comparator uses zero discount for training. All reported returns use the same discount of 0.95 and average the four-quarter discounted sum over years. Forecast bins and prior actions compress the history, so this is an approximate decision model. A next state's previous floor reflects the chosen action. The observed visit trajectory is exogenous.

The study uses simulated allocations, coefficients and capacity limits. Recorded visits proxy requests and may include repeat visits. Earlier studies examined these years. This is a retrospective comparison with a chronological training boundary, not prospective evidence of field performance.

## Reproduce locally

Use Python 3.13 with the [locked packages](../../requirements-milestone-lock.txt) from the repository root.

~~~sh
python -m pip install -r requirements-milestone-lock.txt
python scripts/evaluation/adaptive_fairness.py --output reports/local-reproduction/adaptive-fairness
python scripts/evaluation/plot_adaptive_fairness.py reports/local-reproduction/adaptive-fairness
python -m unittest discover -s tests/unit
~~~

The [tests](../../tests/unit/test_adaptive_fairness.py) include a delayed-reward example, calibration cutoffs, replay of all 896 policy-quarter records and 8,064 park-month decisions, and an exhaustive check of all 256 annual action sequences in the standard setting for 2024. The four CSVs and [figure](../../scripts/evaluation/plot_adaptive_fairness.py) reproduced byte for byte locally. No online services or paid compute are required for the experiments.
