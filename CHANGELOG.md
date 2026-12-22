# Changelog

Notable repository-level changes are documented in this file. The project follows a research-oriented development process; entries describe artifacts and milestones, not claims of validated performance.

## Unreleased

### Planned

- Validate the allocation assumptions with measured service limits and operational cost data.
- Integrate forecasting, sensing, pricing, recommendation, and grounded explanations through separately tested interfaces.

## 2026-12-22

- Published [distribution-shift-aware reinforcement learning](reports/shift-fairness/README.md) with matched training samples, rolling and park-mix signals, fallback diagnostics and sustained demand stress tests.

- Added [adaptive fairness control](reports/adaptive-fairness/README.md) with tabular fitted Q iteration, seven years of historical replay, a hindsight benchmark and published policy values and decisions.

- Added [fairness-constrained robust planning](reports/fair-visits/README.md) with six monthly reservation floors, 36 matched comparisons, a four-objective Pareto analysis and 31,104 simulated park-month decisions.

- Published a [multi-objective robust allocation study](reports/pareto-visits/README.md) covering 1,728 quarterly plans, sampled Pareto fronts, park-level outcomes and two retrospective decision rules.

- Added a [robust allocation study](reports/robust-visits/README.md) with 448 quarterly plans, six surge tests per plan, a historical replay, capacity sensitivity and reproducible decision records.

- Compared fixed and rolling seasonal prediction intervals using 252 observed park-months. Published [coverage, widths, scores and reproduction instructions](reports/visit-intervals/README.md) with the input panel, code, tests and chart.

## 2026-11-27

### Added

- Reviewed seasonal recreation forecasting and proposed matched-horizon, held-out comparisons of simple and decomposition-based methods. [Paper note](docs/related-work/papers/2003-chen-recreation-forecasting.md)

## 2026-11-26

### Added

- Reviewed pricing fairness criteria and proposed separate affordability, access, and revenue measures for capacity-limited public prices. [Paper note](docs/related-work/papers/2022-cohen-pricing-fairness.md)

## 2026-11-25

### Added

- Reviewed errors on person-free crowd-monitoring images and proposed testing false and missed capacity alerts separately. [Paper note](docs/related-work/papers/2021-wang-nwpu-crowd.md)

## 2026-11-24

### Added

- Reviewed listing-night price recommendations and proposed comparing bounded adjustments with revenue maximization under uncertain booking response and partial adoption. [Paper note](docs/related-work/papers/2018-ye-listing-night-pricing.md)

## 2026-11-23

### Added

- Reviewed monthly visitation estimation from mobility proxies and proposed separate tests for missing observations and future forecasts. [Paper note](docs/related-work/papers/2025-merrill-public-land-visitation.md)

## 2026-11-22

### Added

- Reviewed budgeted coefficient uncertainty and proposed measuring staffing overload against realized unmet demand. [Paper note](docs/related-work/papers/2004-bertsimas-price-of-robustness.md)

## 2026-11-18

### Added

- Reviewed EnbPI prediction intervals, distinguishing marginal coverage from peak-period and joint coverage and proposing chronological demand-calibration tests. [Paper note](docs/related-work/papers/2021-xu-ensemble-prediction-intervals.md)

## 2026-11-17

### Added

- Reviewed ALCE citation evaluation, linking evidence support to proposed tourism-assistance checks for freshness and consistency with numerical decisions. [Paper note](docs/related-work/papers/2023-gao-citation-evaluation.md)

## 2026-11-16

### Added

- Reviewed explicit price-elasticity learning for hotel occupancy, distinguishing predictive accuracy from causal response and proposing an inventory-constrained comparison. [Paper note](docs/related-work/papers/2022-zhu-hotel-price-elasticity.md)

## 2026-11-15

### Added

- A review of Bayesian crowd-counting loss (Ma et al., 2019), connecting point supervision to the proposed sensing comparison and annotation-error evaluation.

## 2026-11-11

### Added

- Reviewed how hotel upgrade fees affect premium room availability and proposed a test that holds booking rules constant. [Paper note](docs/related-work/papers/2024-jaillet-hotel-upgrade-pricing.md)

## 2026-11-10

### Added

- A paper note on individual counting from moving drones (Fan et al., 2025), connecting temporal density estimation to viewpoint changes, re-entry checks, and physical-zone arrival validation.

## 2026-11-09

### Added

- Milestone 01, dated 9 November 2026: a multi-period continuous allocation solver with explicit constraints, optional change limits, structured output, and independent numerical diagnostics.
- A reproducible synthetic benchmark: eight fixed cases, 200 paired forecast-error comparisons across 50 independent seeds, and ten sensitivity pairs; full JSON/CSV evidence, vector plots, pinned dependencies, and source fingerprints.
- A dated achievement report, literature synthesis, mathematical algorithm description, pseudocode, and experimental contract.
- Automated checks covering analytical and enumerated references, input validation, expected infeasibility, and reproduction of scientific results.
- A paper note on dual revised simplex (Huangfu and Hall, 2018), connecting sparse solver integration to numerical diagnostics and careful runtime comparisons.

## 2026-11-06

### Added

- A paper note on uncertainty-guided crowd annotation (Ranjan et al., 2021; ACCV 2020), connecting sample selection to camera adaptation, annotation effort, and uncertainty validation.

## 2026-11-05

### Added

- A paper note on NSGA-II (Deb et al., 2002), connecting Pareto trade-offs to allocation comparisons, feasibility checks, and an enumerable reference experiment.

## 2026-11-04

### Added

- A paper note on hotel demand learning and pricing (Zhu et al., 2024), connecting grouped prediction and online evidence to sparse bookings, causal interpretation, and inventory checks.

## 2026-10-29

### Added

- A paper note on DM-Count (Wang et al., 2020), connecting spatial counting supervision to aerial evaluation and occupancy-threshold errors.

## 2026-10-28

### Added

- A paper note on crowd-aware itinerary coordination (Liu et al., 2025), connecting simulated queue reductions to recommendation feedback, individual outcomes, and visitor adherence.

## 2026-10-26

### Added

- A paper note on RAGAs (Es et al., 2024), linking automated language evaluation to human agreement, source freshness, and consistency with numerical decisions.

## 2026-10-25

### Added

- A paper note on demand-disaggregated hotel pricing (Bandalouski et al., 2021), connecting quadratic optimization to demand assumptions, category sparsity, and booking-capacity checks.

## 2026-10-24

### Added

- A paper note on the DroneCrowd benchmark (Wen et al., 2021), connecting aerial counting and tracking evaluation to occupancy-observation errors.

## 2026-10-23

### Added

- A paper note on offline network pricing (Hausenblas et al., 2025), linking shared-inventory decisions to logged-data coverage and distinguishing simulation evidence from deployment guarantees.

## 2026-10-21

### Added

- A paper note on hierarchical Poisson-mixture forecasting (Olivares et al., 2024), connecting tourism-demand evidence to coherent joint scenarios and separate calibration checks.

## 2026-10-20

### Added

- A paper note on Smart "Predict, then Optimize" (Elmachtoub and Grigas, 2022), connecting forecast assessment to decision losses and proposing a fixed-constraint allocation experiment.

## 2026-10-19

### Added

- A paper note on hotel price-response estimation (Garcia et al., 2022), linking causal demand assumptions and recommendation logs to future dynamic-pricing evaluation.

## 2026-10-18

### Added

- A paper note on multi-modal crowd counting (Meng et al., 2025), connecting UAV-assisted sensing to observation-error evaluation while distinguishing benchmark findings from proposed control experiments.

## 2026-10-17

### Added

- A dedicated related-work index, review guidelines, and a paper note on congestion-aware route recommendation (Yi et al., 2024).
- A paper note on Temporal Fusion Transformers (Lim et al., 2021), including input availability and uncertainty considerations.
- A paper note on Constrained Policy Optimization (Achiam et al., 2017), distinguishing expected-cost constraints from operational capacity limits.
- A paper note on Retrieval-Augmented Generation (Lewis et al., 2020), connecting evidence retrieval to structured decision explanations.
- Five versioned synthetic allocation scenarios covering scarce and surplus budgets, zero demand, zero budget, and a closed location.
- A standard-library scenario runner with Markdown and JSON reports for allocation totals, unmet demand, unused budget, and feasibility.
- Tests for known fixture outcomes, repeatability, invalid inputs, and both command-line output formats.
- A visible README results table and documented configuration schema and feasibility tolerance.

## 2026-10-11

### Added

- A mathematical framework for forecasting, constrained objectives, sequential pricing, congestion-aware recommendation, and grounded language interfaces.
- An explicit linear capacity-allocation model with unmet-demand and adjustment variables, linked to the current proportional heuristic.
- An evaluation protocol covering metric definitions, reference methods, temporal validation, ablations, and reproducible reporting.
- A README scientific-foundations section linking the new specifications.

### Clarified

- The assumptions under which proportional allocation already minimizes total unmet demand.
- The distinction between interval service capacity and concurrent occupancy, plus zero-demand metric handling and objective scaling.
- The implementation status of the specified methods; no new solver or experimental results are included.

## 2026-10-09

### Added

- A runnable proportional-allocation heuristic with JSON output and input validation, using only the Python standard library.
- Tests for scarce and surplus budgets, zero cases, invalid inputs, and feasibility across 100 seeded synthetic cases.
- A README quick start and documented assumptions for the heuristic comparator.

## 2026-10-07

### Added

- A public roadmap and workstream status table in the README.
- A technical specification for the next mathematical optimization milestone.
- Explicit validation criteria for feasibility, reproducibility, and baseline comparison.

### Clarified

- The distinction between established repository structure, current design work, and planned implementation.
- The interpretation of status labels to avoid implying unreported empirical results.

## 2026-08-27

### Added

- Initial research-oriented repository structure.
- Research vision, module descriptions, architecture, and reproducibility objectives.
