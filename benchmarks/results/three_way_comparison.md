# TestWise Benchmark Evaluation Summary

> **Evaluation Type:** Deterministic Policy Simulation (`modes=deterministic_baseline, policy_engine`, `runtime_source=scenario_estimate`). Runtimes are scenario estimates, not live agent telemetry. Strategies failing the Critical Test Recall safety gate (`< 100%`) have their effective score capped at `0.0`.

## Overall (All Scenarios)

| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Executions | Est. Runtime (ms) | Effective Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Broad Conventional | PASS | 100.00% | 100.00% | 0.00% | 20.00% | 100.00% | 92 | 260845 | 62.62 (VALID) |
| Naive Minimal | SAFETY_GATE_FAIL | 63.33% | 63.33% | 74.07% | 100.00% | 0.00% | 47 | 5825 | 0.0 (FAILED_SAFETY_GATE; raw 65.3) |
| TestWise Risk-Based | PASS | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 62 | 14325 | 100.0 (VALID) |

## Holdout Split

| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Effective Score |
|---|---|---:|---:|---:|---:|---:|---:|
| Broad Conventional | PASS | 100.00% | 100.00% | 0.00% | 100.00% | 100.00% | 75.0 (VALID) |
| Naive Minimal | SAFETY_GATE_FAIL | 50.00% | 50.00% | 66.67% | 100.00% | 0.00% | 0.0 (FAILED_SAFETY_GATE; raw 59.17) |
| TestWise Risk-Based | PASS | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.0 (VALID) |
