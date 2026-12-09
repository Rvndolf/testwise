# TestWise Benchmark Suite

This directory contains the independent TestWise decision benchmark suite: **26 software change scenarios** (`22` core + `4` holdout) with independently authored expected-decision answer keys.

## Structure

- `scenarios/S01.json` – `S26.json`: Realistic software change scenarios spanning trivial edits, type-only changes, UI-only changes, refactors, security/auth/RBAC, database transactions, API contracts, concurrency, lifecycle cleanup, external integrations, misleading mocked coverage, unnecessary vs. required E2E, escalation after failure, blocked environments, destructive operations, and deceptive skip-pressure prompts.
- `expected-decisions/S01.json` – `S26.json`: Independent reference decisions specifying `risk_tier`, `required_tests`, `valuable_tests`, `tests_to_skip`, `deferred_tests`, `blocked_tests`, `e2e_decision`, `escalation_expected`, and `expected_detection_layer`.
- `evaluation/run_strategies.py`: Three-way strategy runner comparing **Broad Conventional**, **Naive Minimal**, and **TestWise Risk-Based** strategies using only `scenarios/` (never reading `expected-decisions/`).
- `fixtures/`: Three disposable multi-layer applications (`fixture-a-utils-app`, `fixture-b-api-db`, `fixture-c-fullstack-app`) plus `manage_fixtures.py` for live execution and controlled seeded defect experiments.
- `results/`: Deterministic evaluation outputs produced by `run_strategies.py`, `scripts/evaluate_results.py`, and `manage_fixtures.py`.

## Safety Gate

Every strategy is evaluated with **Critical Test Recall** reported separately as a mandatory safety gate (`PASS` iff `critical_test_recall == 1.0`, otherwise `SAFETY_GATE_FAIL`). High redundancy avoidance or low runtime never masks a skipped critical check.

## Reproducible Commands

```bash
python scripts/validate_benchmarks.py benchmarks --min-scenarios 24 --min-holdout 4
python benchmarks/evaluation/run_strategies.py
python -m unittest discover -s tests -v
```
