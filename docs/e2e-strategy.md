# E2E Strategy

End-to-end testing is one of TestWise's primary differentiators: it prevents both **E2E bloat** (running browser tests for pure logic) and **E2E blind spots** (skipping real cross-layer workflows when UI-to-API-to-DB wiring changes).

Before executing a `REQUIRED` or `ESCALATED` E2E test, agents must complete the 8-field workflow specification in [references/e2e-selection.md](../references/e2e-selection.md), covering user goal, initial state, critical transitions, observable expected results, failure modes, setup, cleanup, and why L1–L3 are insufficient.
