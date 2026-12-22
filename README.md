# Intelligent Tourism Control

A research-oriented framework for intelligent control in sustainable tourism management using reinforcement learning, mathematical optimization, predictive modeling, recommendation systems, retrieval-augmented generation, generative AI, autonomous sensing, and intelligent robotics.

## Reinforcement learning under shifting visitor demand · 22 December 2026

**Does a rolling demand signal improve capacity decisions?** The earlier learner classified all 16 quarters of 2022–2025 as high demand. A rolling three-year comparison classified **5 of 16** as high. It improved mean annual return in two capacity settings and tied in two against a learner trained on the same years with a fixed volume threshold.

The rolling policy beat a fixed 90% reservation floor in only one of four settings. A guarded controller matched the fixed rule in three settings but used its fallback in **13 of 16 quarters**. The study compares six policies using recorded visits and simulated demand shifts of ±20%. All allocations and costs are simulated.

![Return differences from the fixed rule across observed and simulated demand scenarios](reports/shift-fairness/returns.png)

**[Read the study](reports/shift-fairness/README.md)** · [Compare results](reports/shift-fairness/summary.csv) · [Inspect decisions and fallbacks](reports/shift-fairness/quarters.csv) · [Policy code](src/tourism_control/control/shift_q.py) · [Reproduce locally](reports/shift-fairness/README.md#reproduce-locally)

## Adaptive fairness with reinforcement learning · 22 December 2026

**Should the reservation floor change each quarter?** A fixed 90% floor earned a higher average annual return than the learned controller in **all four capacity settings** across both historical replay windows. In the standard 2022–2025 setting, the two served the same total volume. The learned policy lowered minimum coverage by **1.09 percentage points** and raised weighted surge shortage by **3.80%**.

The controller classified all 16 later quarters as high demand and repeated a seasonal schedule. The study compares four fixed rules, tabular reinforcement learning, an immediate-reward policy and a hindsight ceiling using simulated allocations and recorded park visits.

![Annual returns relative to the fixed rule and the controller's quarterly choices](reports/adaptive-fairness/policy.png)

**[Read the experiment](reports/adaptive-fairness/README.md)** · [Compare results](reports/adaptive-fairness/summary.csv) · [Inspect learned values](reports/adaptive-fairness/q_values.csv) · [Learning code](src/tourism_control/control/fair_q.py) · [Reproduce locally](reports/adaptive-fairness/README.md#reproduce-locally)

## Fairness in visitor allocation · 22 December 2026

**Does a stricter allocation rule help the least-served park?** Across **36 matched comparisons**, reserving 90% of each park’s proportional share gave higher average minimum coverage than reserving 100%. The advantage ranged from **0.84 to 8.97 percentage points**. The 90% rule also reduced cost and weighted surge shortages in every pair. The 100% rule served more visits overall in every pair.

The experiment compares 54 policies under four capacity settings. Each month, coverage is the share of recorded visits served at the least-served park. The study averages that figure over 2022–2025. Reservations, costs and service outcomes are simulated.

![Park-level coverage across six reservation floors and 36 matched comparisons](reports/fair-visits/coverage.png)

**[Read the fairness study](reports/fair-visits/README.md)** · [Compare 36 pairs](reports/fair-visits/pairs.csv) · [Explore the four-objective front](reports/fair-visits/front.csv) · [Inspect the solver](src/tourism_control/optimization/pareto.py) · [Reproduce the results](reports/fair-visits/README.md#reproduce-locally)

## Pareto analysis of cost, visitor service and surge risk · 22 December 2026

**What would it cost to improve service at all three parks?** At the standard capacity budget, the least costly tested Pareto policy that increased service at each park without raising surge risk served **541,088 more visit equivalents (+1.35%)** than point planning. Operating and adjustment cost rose **2.49%**, while worst-case weighted shortage fell **0.77%**.

The study compares **27 policies across four capacity settings** using 2022–2025 recorded visits. Allocations, costs and service outcomes are simulated. Gains are four-year totals and vary by quarter.

![Cost, service and surge risk on the sampled Pareto front with annual service differences](reports/pareto-visits/front.png)

**[Read the Pareto study](reports/pareto-visits/README.md)** · [Compare decision rules](reports/pareto-visits/choices.csv) · [Explore the front](reports/pareto-visits/front.csv) · [Python solver](src/tourism_control/optimization/pareto.py) · [Reproduce the experiment](reports/pareto-visits/README.md#reproduce)

## Robust capacity planning under uncertain demand · 22 December 2026

**Does preparing for a surge improve service?** We compared seven allocation policies across four capacity settings using monthly visits to three national parks from 2022 to 2025. At the original limits, planning for simultaneous surges lowered modeled cost by **0.039%** but served **65,471 fewer visit equivalents** than point forecasting alone.

With higher local ceilings and the same shared budget, full protection using rolling intervals lowered worst-case cost by **2.48%**. When replayed against recorded visits, the same plans cost **2.56% more** and served **4.43% fewer** visit equivalents. These are simulated allocation outcomes.

![Robust planning versus point forecasts across four capacity settings](reports/robust-visits/tradeoffs.png)

**[Read the experiment and mathematical formulation](reports/robust-visits/README.md)** · [Compare all 28 results](reports/robust-visits/summary.csv) · [Inspect 4,032 decisions](reports/robust-visits/decisions.csv) · [Python solver](src/tourism_control/optimization/robust.py) · [Tests](tests/unit/test_robust_visits.py)

## Forecast uncertainty across three national parks · 22 December 2026

**How much uncertainty does a seasonal forecast hide?** In 2022–2025, fixed 90% prediction intervals covered 88.2% of monthly observations overall but only 68.8% at Great Smoky Mountains. Quarterly updates cut total misses from **17 to 5** across 144 park-months. The intervals became **2.58 times as wide** on average, and the interval score worsened at all three parks.

![Coverage and width of fixed and rolling prediction intervals](reports/visit-intervals/coverage.svg)

[Read the study](reports/visit-intervals/README.md) · [Inspect each prediction](reports/visit-intervals/predictions.csv) · [Run the Python experiment](scripts/evaluation/visit_intervals.py) · [Review the tests](tests/unit/test_visit_intervals.py)

## Milestone 01 — 9 November 2026

**A working constrained allocator and a reproducible decision-evaluation package are now available.**

| Literature | Executable evidence | Verification |
|:---:|:---:|:---:|
| **18 reviewed papers** | **218 successful LP solves** | **25 automated tests passed** |

- **Optimization:** multi-period capacity allocation with explicit budgets, costs, adjustment penalties, and optional change limits.
- **Evaluation:** eight fixed cases, 200 paired forecast-error comparisons from 50 independent trajectories, and ten sensitivity pairs; full inputs, code, CSV/JSON outputs, and numerical diagnostics are published.

The synthetic study found a **17.18% lower aggregate weighted objective with exact demand**, falling to **6.20% under the strongest forecast noise**. Unweighted unmet demand increased, and one noisy trajectory favored the heuristic. These are documented trade-offs under synthetic assumptions, not field-performance claims.

**[Read the dated achievement report](reports/milestone-2026-11-09/README.md)** · [Model and pseudocode](docs/methodology/allocation-algorithm.md) · [Literature synthesis](docs/related-work/synthesis.md) · [Raw results](reports/milestone-2026-11-09/results.json)

![Allocation milestone results](reports/milestone-2026-11-09/figures/results-overview.svg)

### Run the milestone

Using Python 3.13 in an isolated environment:

```sh
python -m pip install -r requirements-milestone-lock.txt
python src/tourism_control/optimization/linear.py configs/optimization/milestone-example.json
python scripts/evaluation/verify_milestone.py
```

The verifier runs the tests and reproduces the stored scientific results. To generate separate outputs, run `python scripts/evaluation/run_milestone.py --output reports/local-reproduction`.

## Try the Capacity Allocation Baseline

A first executable heuristic distributes a shared budget in proportion to demand capped by local capacity. Run this synthetic example from the repository root with Python 3.10 or later; no additional packages are required:

```sh
python src/tourism_control/optimization/proportional.py --demand 80 40 30 --capacity 60 50 30 --budget 90
```

The JSON output reports allocations (approximately `41.54`, `27.69`, and `20.77`), unmet demand, and unused budget. These are divisible capacity units for one time period. See the [model assumptions and implementation status](docs/research/optimization-milestone.md).

Run the baseline checks with:

```sh
python -m unittest discover -s tests/unit -p test_proportional.py -v
```

## Reproduce the Scenario Checks

The baseline now includes five fixed synthetic scenarios covering scarce resources, surplus resources, zero demand, zero budget, and a closed location. Run the suite with Python 3.10 or later and no additional packages:

```sh
python scripts/evaluation/run_allocation_scenarios.py
```

| Scenario | Served | Unmet demand | Unused budget | Feasible |
|---|---:|---:|---:|:---:|
| scarce_budget | 90.00 | 60.00 | 0.00 | yes |
| surplus_budget | 50.00 | 50.00 | 50.00 | yes |
| zero_demand | 0.00 | 0.00 | 10.00 | yes |
| zero_budget | 0.00 | 30.00 | 0.00 | yes |
| closed_location | 20.00 | 30.00 | 20.00 | yes |

These are reproducible fixture results in divisible service-capacity units, not comparative performance evidence. For per-location allocations, unmet demand, and constraint residuals, append `--format json`. The [scenario configuration](configs/optimization/allocation-scenarios.json) and [evaluation protocol](docs/experiments/evaluation-protocol.md#available-scenario-runner) explain the inputs and feasibility tolerance.

## Scientific Foundations

The scientific documentation defines the equations, assumptions, and evaluation criteria for implemented allocation methods and planned decision-making modules:

- [Mathematical framework](docs/methodology/mathematical-framework.md): demand forecasting, uncertainty, constrained objectives, pricing policies, congestion-aware recommendation, and grounded language interfaces.
- [Optimization milestone](docs/research/optimization-milestone.md#deterministic-allocation-formulation): an explicit linear allocation model and its relationship to the implemented proportional heuristic.
- [Evaluation protocol](docs/experiments/evaluation-protocol.md): reference methods, metric definitions, temporal validation, ablations, and reproducibility requirements.

The proportional heuristic and constrained linear allocator have been evaluated on synthetic scenarios. Seasonal forecasts and prediction intervals feed a [robust allocation experiment](reports/robust-visits/README.md) using observed monthly visits and simulated capacity. Pricing, recommendation, and language interfaces remain specifications.

## Related Work and Literature Review

The [literature review](docs/related-work/README.md) collects concise, source-checked paper notes connecting published research to the repository's scientific modules. Each entry separates the paper's findings, applicability, limitations, and a proposed experiment. Papers are added individually, with their evidence and publication status recorded.

## Research Vision

This project treats tourism management as a large-scale intelligent control problem.

The tourism ecosystem is modeled as a dynamic environment in which:

* sensing systems observe visitor flows and destination conditions,
* forecasting models estimate future system states,
* optimization algorithms determine management actions,
* reinforcement learning adapts policies through interaction,
* recommendation systems influence visitor behavior,
* large language models provide multilingual and explainable interaction,
* intelligent robotic systems can provide embodied assistance to visitors.

The long-term objective is to develop a closed-loop intelligent control architecture capable of continuously observing, predicting, optimizing, acting, and learning under dynamic and uncertain tourism conditions.

## Core Research Areas

### 1. UAV-Assisted Tourism Monitoring

Research on autonomous and adaptive sensing for tourism environments, including:

* UAV-assisted monitoring,
* fixed and mobile sensor integration,
* tourist-density estimation,
* computer vision,
* edge computing,
* multi-UAV coordination,
* adaptive sensing,
* coverage optimization,
* resource allocation.

### 2. Predictive Modeling of Tourist Flows

Development of predictive models for tourism demand and mobility, including:

* tourism-demand forecasting,
* spatio-temporal visitor-flow prediction,
* airport arrival forecasting,
* port and cruise arrival forecasting,
* deep learning,
* probabilistic forecasting,
* Bayesian forecasting,
* uncertainty quantification.

### 3. Reinforcement Learning for Dynamic Pricing

Development of adaptive pricing mechanisms for tourism systems, including:

* price elasticity modeling,
* capacity-constrained decision making,
* Markov Decision Process formulation,
* reinforcement learning,
* multi-objective optimization,
* congestion mitigation,
* visitor-flow redistribution,
* sustainability-aware pricing.

### 4. Intelligent Recommendation Systems

Development of recommendation mechanisms that balance personalization and destination-level objectives, including:

* visitor-profile modeling,
* context-aware recommendation,
* preference learning,
* reinforcement learning-based recommendation,
* multi-objective recommendation,
* overcrowding-aware recommendation,
* adaptive feedback mechanisms.

### 5. Large Language Models and Generative AI

Development of domain-oriented language intelligence for tourism applications, including:

* open-source large language models,
* domain adaptation,
* multilingual interaction,
* generative AI,
* explainable recommendations,
* personalized tourism assistance,
* cultural storytelling.

### 6. Retrieval-Augmented Generation

Development of grounded and knowledge-aware language services, including:

* regional knowledge bases,
* tourism corpus construction,
* semantic retrieval,
* vector databases,
* geographic retrieval,
* Retrieval-Augmented Generation,
* response grounding,
* RAG evaluation.

### 7. Mathematical Optimization

Optimization methods support multiple components of the intelligent control framework, including:

* constrained optimization,
* multi-objective optimization,
* resource allocation,
* capacity management,
* route and coverage optimization,
* congestion reduction,
* decision making under uncertainty.

### 8. Intelligent Robotics

Investigation of embodied AI systems for tourism environments, including:

* intelligent robotic tour assistants,
* multilingual human-robot interaction,
* LLM-enabled conversational robots,
* reinforcement learning for adaptive interaction,
* navigation and visitor guidance,
* context-aware robotic recommendation,
* personalized cultural storytelling.

## Intelligent Control Architecture

The project follows a closed-loop architecture:

```text
UAVs + Fixed Sensors
        |
        v
Monitoring and State Estimation
        |
        v
Predictive Analytics and Forecasting
        |
        v
Reinforcement Learning + Optimization
        |
        v
Dynamic Pricing and Decision Policies
        |
        v
Intelligent Recommendation
        |
        v
LLM / RAG Interaction
        |
        v
Tourist Behaviour and Feedback
        |
        +--------------------------+
                                   |
                                   v
                         Monitoring Update
```

This architecture follows the general intelligent-control principle:

```text
Observe -> Predict -> Decide -> Act -> Evaluate -> Learn
```

## Repository Structure

```text
intelligent-tourism-control/
|
|-- app/
|   |-- backend/
|   `-- frontend/
|
|-- configs/
|   |-- forecasting/
|   |-- llm/
|   |-- monitoring/
|   |-- optimization/
|   |-- recommendation/
|   `-- reinforcement_learning/
|
|-- data/
|   |-- external/
|   |-- interim/
|   |-- processed/
|   |-- raw/
|   `-- synthetic/
|
|-- docs/
|   |-- architecture/
|   |-- experiments/
|   |-- methodology/
|   |-- publications/
|   `-- research/
|
|-- experiments/
|   |-- dynamic_pricing/
|   |-- forecasting/
|   |-- integrated_system/
|   |-- monitoring/
|   |-- rag/
|   `-- recommendation/
|
|-- models/
|   |-- forecasting/
|   |-- llm/
|   |-- recommendation/
|   `-- reinforcement_learning/
|
|-- notebooks/
|   |-- forecasting/
|   |-- llm_rag/
|   |-- monitoring/
|   |-- optimization/
|   |-- recommendation/
|   `-- reinforcement_learning/
|
|-- scripts/
|   |-- data/
|   |-- deployment/
|   |-- evaluation/
|   `-- training/
|
|-- src/
|   `-- tourism_control/
|       |-- api/
|       |-- computer_vision/
|       |-- evaluation/
|       |-- forecasting/
|       |-- knowledge_base/
|       |-- llm/
|       |-- monitoring/
|       |-- optimization/
|       |-- pricing/
|       |-- rag/
|       |-- recommendation/
|       |-- reinforcement_learning/
|       |-- robotics/
|       |-- simulation/
|       |-- uav/
|       `-- utils/
|
|-- tests/
|   |-- integration/
|   |-- system/
|   `-- unit/
|
|-- .github/
|   |-- ISSUE_TEMPLATE/
|   `-- workflows/
|
|-- .env.example
|-- .gitignore
|-- LICENSE
|-- pyproject.toml
|-- README.md
`-- requirements-dev.txt
```

## Development Philosophy

The repository is designed as a research-engineering project rather than a collection of isolated notebooks.

The intended workflow is:

```text
Exploration
    |
    v
notebooks/
    |
    v
Reusable implementation
    |
    v
src/
    |
    v
Testing
    |
    v
tests/
    |
    v
Reproducible experiments
    |
    v
experiments/
```

Research code will gradually evolve from exploratory prototypes into tested and reusable modules.

## Research Modules

The repository will be developed incrementally.

### Monitoring

Location:

```text
src/tourism_control/monitoring/
src/tourism_control/uav/
src/tourism_control/computer_vision/
```

### Forecasting

Location:

```text
src/tourism_control/forecasting/
```

### Optimization

Location:

```text
src/tourism_control/optimization/
```

### Reinforcement Learning

Location:

```text
src/tourism_control/reinforcement_learning/
```

### Dynamic Pricing

Location:

```text
src/tourism_control/pricing/
```

### Recommendation Systems

Location:

```text
src/tourism_control/recommendation/
```

### Large Language Models

Location:

```text
src/tourism_control/llm/
```

### Retrieval-Augmented Generation

Location:

```text
src/tourism_control/rag/
src/tourism_control/knowledge_base/
```

### Intelligent Robotics

Location:

```text
src/tourism_control/robotics/
```

### Integrated Simulation

Location:

```text
src/tourism_control/simulation/
experiments/integrated_system/
```

## Research Objectives

The project aims to investigate how intelligent control methods can support sustainable tourism management through:

1. adaptive sensing and monitoring,
2. forecasting of future visitor flows,
3. reinforcement learning-based decision making,
4. mathematical optimization,
5. dynamic pricing,
6. sustainable recommendation,
7. multilingual AI interaction,
8. knowledge-grounded generative AI,
9. embodied intelligent tourism assistance,
10. closed-loop integration of all system components.

## Project Status

The [first allocation milestone](reports/milestone-2026-11-09/README.md) established a synthetic benchmark. The [observed-visit study](reports/robust-visits/README.md) connects forecast uncertainty to capacity planning. Field validation requires measured operating costs and service limits.

| Workstream | Status | Current focus |
|---|---|---|
| Research architecture | Established | Maintaining clear interfaces between sensing, forecasting, optimization, recommendation, and language components |
| LLM and RAG | Design | Defining grounded interaction, retrieval, and evaluation interfaces |
| Mathematical optimization | Implemented and tested | Deterministic and robust linear programs, capacity sensitivity and [multi-objective Pareto analysis](reports/pareto-visits/README.md) |
| Reinforcement learning | Implemented and evaluated | [Adaptive fairness floors](reports/adaptive-fairness/README.md), [rolling demand signals and fallback policies](reports/shift-fairness/README.md) |
| Integrated evaluation | Allocation benchmark complete | Paired forecast-error stress tests, sensitivity analysis, and archived outputs; broader system evaluation planned |

Status labels describe repository maturity rather than validated scientific performance. See the [dated achievement report](reports/milestone-2026-11-09/README.md) for evidence and limits and [CHANGELOG.md](CHANGELOG.md) for notable repository updates.

## Roadmap

- [x] Define the research vision and modular repository structure.
- [x] Document the principal scientific workstreams and intended integration path.
- [x] Specify the first optimization milestone, its assumptions, and validation criteria.
- [x] Implement a transparent proportional-allocation heuristic with feasibility tests.
- [x] Document the mathematical framework, explicit allocation model, and evaluation protocol.
- [x] Add versioned synthetic scenario fixtures and a runnable allocation evaluation report.
- [x] Implement a deterministic optimization baseline for comparison.
- [x] Add synthetic scenario generation, configuration files, and unit tests.
- [x] Report feasibility, objective value, runtime, and sensitivity results.
- [x] Connect seasonal point forecasts and uncertainty margins to [quarterly capacity planning](scripts/evaluation/robust_visits.py).
- [x] Compare [cost, service and worst-case shortage](reports/pareto-visits/README.md) across four capacity settings.
- [x] Test [monthly park-level allocation floors](reports/fair-visits/README.md) and evaluate their effect on minimum service coverage.
- [x] Evaluate learned reservation floors against fixed rules and a hindsight optimizer.
- [x] Test rolling normalization, park-level demand shares and a fallback policy under [sustained demand shifts](reports/shift-fairness/README.md).

Roadmap items may be refined as assumptions, data availability, and experimental evidence evolve.

## Reproducibility

The milestone includes pinned dependencies, configuration-driven experiments, seeded scenarios, automated tests, and archived results. Further development will extend:

* reproducible environments,
* configuration-driven experiments,
* deterministic random seeds where applicable,
* automated testing,
* experiment tracking,
* model evaluation,
* dataset documentation,
* continuous integration,
* research documentation.

## License

This project is released under the MIT License.

