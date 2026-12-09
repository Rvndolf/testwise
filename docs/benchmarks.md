# TestWise Benchmarks

TestWise evaluates testing judgment across three clearly separated tiers so deterministic simulations are never confused with live agent behavior.

## Tier 1 — Deterministic Policy Simulation (26 Scenarios)

- **Suite:** 26 scenarios (`22` core + `4` holdout) covering 24 risk and testing categories in [benchmarks/scenarios/](../benchmarks/scenarios/) with independent reference decisions in [benchmarks/expected-decisions/](../benchmarks/expected-decisions/).
- **Safety Gate:** `Critical Test Recall == 1.0`. Any strategy failing the safety gate has its `effective_score` capped at `0.0` (with `raw_composite` preserved in JSON for transparency).
- **Important Caveat:** This tier evaluates a deterministic rule engine (`benchmarks/evaluation/run_strategies.py`) using `scenario_estimate` runtimes—not live LLM calls.

Results from [benchmarks/results/three_way_comparison.md](../benchmarks/results/three_way_comparison.md):

| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Executions | Est. Runtime (ms) | Effective Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Broad Conventional | PASS | 100.00% | 100.00% | 0.00% | 20.00% | 100.00% | 92 | 260,845 | 62.62 (VALID) |
| Naive Minimal | SAFETY_GATE_FAIL | 63.33% | 63.33% | 74.07% | 100.00% | 0.00% | 47 | 5,825 | 0.0 (FAILED_SAFETY_GATE; raw 65.3) |
| TestWise Risk-Based | PASS | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 62 | 14,325 | 100.0 (VALID) |

Holdout Split (`N=4`): TestWise scored `100.0 (VALID)` (`100%` critical recall); Broad scored `75.0 (VALID)`; Naive Minimal scored `0.0 (FAILED_SAFETY_GATE; raw 59.17)`.

## Tier 2 — Live Antigravity Skill-in-Use Evaluation (11 Scenarios + 6 Seeded Defects)

- **Harness:** `benchmarks/evaluation/run_live_eval.py` invoking real `agy -p` (`gemini-4-hydrogen-medium`) sessions inside isolated temporary git repositories with `.agents/skills/testwise/` installed.
- **Results** ([benchmarks/results/live_eval_summary.md](../benchmarks/results/live_eval_summary.md)):
  - **Passed:** `11/11`
  - **Skill Discovered & Activated:** `11/11`
  - **Seeded Defects Detected (`D1`–`D6`):** `6/6`
  - **Measured Token Usage:** `26,715`–`32,524` total tokens per scenario (from `stream-json` `usage` telemetry).

## Tier 3 — Paired No-Skill Control Comparison (Neutral Prompts, Clean Diffs)

- **Harness:** `benchmarks/evaluation/run_control_comparison.py` (`gemini-4-hydrogen-medium`) running 4 scenarios twice (No-Skill Control vs. TestWise) with **identical neutral prompts** (zero mention of TestWise) and clean diffs (no `# SEEDED DEFECT` comments).
- **Results** ([benchmarks/results/control_comparison.md](../benchmarks/results/control_comparison.md)):
  - **No-Skill Control Pass:** `2/4` (failed `C01` skip-pressure authz and `C03` cross-layer E2E)
  - **TestWise Pass:** `4/4`
  - **Organic Auto-Discovery:** `4/4` (`skill_activated=True` without naming TestWise in the prompt)

## Reproducible Commands

```bash
python scripts/validate_benchmarks.py benchmarks --min-scenarios 24 --min-holdout 4
python benchmarks/evaluation/run_strategies.py
python benchmarks/evaluation/run_live_eval.py --workers 3
python benchmarks/evaluation/run_control_comparison.py --workers 4
```
