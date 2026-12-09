# Test Selection

In Stage 3, every candidate test is assigned one of six classifications: `REQUIRED`, `VALUABLE`, `REDUNDANT`, `LOW-VALUE`, `DEFERRED`, or `BLOCKED`.

Selection is governed by two rules:
1. **Failure-Hypothesis Rule:** Every `REQUIRED` or `VALUABLE` test must name a concrete bug it can catch.
2. **Existing-Coverage-First Rule:** Run strong existing targeted tests instead of generating duplicate tests.

Full classification criteria: [references/test-value.md](../references/test-value.md).
