# How reliable are seasonal visit forecasts?

**22 December 2026 · Prediction intervals for three national parks**

A single coverage figure hides a local problem. In 2022–2025, a fixed 90% interval covered 127 of 144 monthly observations (88.2%), yet missed **15 of 48 months at Great Smoky Mountains**. Updating the interval each quarter reduced those misses to three. The wider intervals also made the forecasts less precise.

![Fixed and rolling interval coverage and mean widths by park](coverage.svg)

## What changed when the interval was updated?

Both methods predict the same visit count for each park and month. Only the dates used to estimate the error margin change. A useful interval should cover observations without becoming unnecessarily wide. The interval score penalizes both width and misses, with lower scores preferred.

| Period | Calibration | Covered | Coverage | Mean width (visits) | Mean interval score |
|---|---|---:|---:|---:|---:|
| 2019–2021 | Fixed | 71/108 | 65.7% | 154,475 | 1,116,368 |
| 2019–2021 | Rolling | 82/108 | 75.9% | 274,470 | 963,223 |
| 2022–2025 | Fixed | 127/144 | 88.2% | 156,987 | 275,959 |
| 2022–2025 | Rolling | 139/144 | 96.5% | 405,340 | 434,175 |

The score ranking reversed between periods. During 2019–2021, which includes the pandemic disruption, both methods fell short of 90% coverage. During 2022–2025 the rolling intervals were **2.58 times as wide** on average and scored worse at every park. Rolling calibration gained 12 covered months at Great Smoky Mountains and one at Shenandoah, while losing one at Acadia. For capacity planning, a manager relying on the upper endpoint would need to assess the cost of reserving extra capacity. This experiment measures forecast uncertainty only.

## Backtest design

The [earlier forecast comparison](https://github.com/mazyartaghavi/intelligent-tourism-control/blob/6739df90e13183f2c89afa1f3322b4c3a58733ff/reports/observed-visitation-2026-11-22/README.md) motivated a closer look at the same-month-last-year predictor. Its 2022–2025 mean absolute error of 37,223 visits is reproduced here. Those years were already examined, so this is an exploratory follow-up on historical data. Neither period is an independent confirmation.

1. At the start of each quarter, use only records through the second preceding month. For January–March 2022, the latest available observation is November 2021. Predict each target from its value twelve months earlier.
2. Within each park, compute absolute year-over-year errors for 36 consecutive months. Fixed calibration always uses December 2015 through November 2018. Rolling calibration uses the latest 36 available months. Both start with identical information.
3. Use the 34th smallest error, given by $\lceil 0.90(36+1)\rceil$, as radius $q$. For forecast $f$, set $L=\max(0,f-q)$ and $U=f+q$. Keep the same radius throughout the quarter.
4. Count a hit when $L\le y\le U$. Score each interval as $U-L+20\max(L-y,y-U,0)$. Average over park-months. Larger parks can have more influence on absolute scores. See the [park-level breakdown](summary.csv).

The [review of Xu and Xie](../../docs/related-work/papers/2021-xu-ensemble-prediction-intervals.md) motivated checking local coverage and updating residuals. This simpler baseline uses seasonal errors without bootstrap ensembles. Serial dependence, seasonality and changes in travel patterns make 90% a nominal target. The results carry no formal coverage guarantee. The 252 park-months share calendar shocks and overlapping calibration windows.

## Data and reproduction

The [included panel](../../data/processed/nps-recreation-visits-2010-2025.csv) contains 192 months per park from 2010–2025. Source: Ziesler (2026), [National Park Service 2025 Visitor Use Statistics Data Package](https://doi.org/10.57830/2317666), CC0. The panel preserves the earlier extraction of Total Recreation Visits for ACAD, SHEN and GRSM. These estimates include repeat visits and reflect access conditions. The reporting lag is assumed because historical release snapshots were unavailable.

Run from the repository root using Python 3.13. The [experiment](../../scripts/evaluation/visit_intervals.py) and [four tests](../../tests/unit/test_visit_intervals.py) use only the standard library.

```sh
python -m unittest discover -s tests/unit -p test_visit_intervals.py
python scripts/evaluation/visit_intervals.py --output reports/local-reproduction/visit-intervals
```

Compare the generated files with the [504 forecast records](predictions.csv), [summary](summary.csv) and [figure](coverage.svg). Each target appears once per method. The tests check the calibration rank, nonnegative bounds, information cutoff, score penalties, matched targets and reported hit counts.
