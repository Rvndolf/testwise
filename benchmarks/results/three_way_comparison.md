# TestWise Benchmark Evaluation Summary

| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Executions | Runtime (ms) | Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Broad Conventional | PASS | 100.00% | 100.00% | 0.00% | 20.00% | 100.00% | 92 | 260845 | 62.62 (VALID) |
| Naive Minimal | SAFETY_GATE_FAIL | 63.33% | 63.33% | 74.07% | 100.00% | 0.00% | 47 | 5825 | 65.3 (FAILED_SAFETY_GATE) |
| TestWise Risk-Based | PASS | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 62 | 14325 | 100.0 (VALID) |
