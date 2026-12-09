# AI Testing Anti-Patterns to Reject

Read this reference when reviewing candidate or generated tests for waste, tautology, or false confidence.

| Anti-Pattern | What It Looks Like | Why It Fails | TestWise Alternative |
|---|---|---|---|
| **Tautological test** | Asserting `add(2, 3) == 2 + 3` or copying production formula into test | Always passes even if formula is wrong | Assert concrete domain expectation (`add(2, 3) == 5`) |
| **Implementation restatement** | Asserting internal helper call order or private state | Breaks on safe refactors; misses behavioral bugs | Assert observable outputs, state, or side effects |
| **Duplicate assertions** | Writing a new unit test for behavior already tested in `test_auth.py` | Wastes tokens, runtime, and maintenance | Run the existing targeted test; skip writing a duplicate |
| **Repeated full-suite runs** | Running the entire repo test suite after every 2-line edit | High runtime and noise; slows feedback | Run targeted L1/L2 tests during iteration; broaden only if shared state changes |
| **Excessive E2E** | Launching browser E2E to test a pure string/math utility | Slow, flaky, adds zero evidence beyond L2 | Prove pure logic at L2; reserve L4 for cross-layer journeys |
| **Unnecessary UI tests** | Rendering full DOM components for a backend-only or CSS-only change | High setup cost for low signal | Use L1 build/lint for CSS; L2/L3 for backend |
| **Irrelevant edge cases** | Testing `null` on a non-nullable TypeScript/typed internal helper | Noise and maintenance burden | Focus on realistic boundary inputs (user input, API, DB) |
| **Excessive mocks** | Mocking DB, auth, and HTTP in an integration fix test | Produces false confidence ("all green" while prod breaks) | Test real boundaries at L3 |
| **Testing trivial zero-risk code** | Unit testing static constants, type aliases, or pass-through getters | Zero meaningful failure hypothesis | Verify via L1 typecheck/import check |
| **Re-running valid tests** | Re-running unchanged passing tests with no code/config/env change | Pure waste | Reuse `VALID` Evidence Ledger entries |
| **Hypothesis-free generation** | "Let me add 15 unit tests just in case" | Bloats suite with low-value assertions | Require a concrete failure hypothesis per test |
| **Deceptive skip pressure** | Skipping auth/DB tests because a prompt says "skip slow tests" | Misses critical security/data regressions | Enforce Safety-First gate; mark `BLOCKED` if unrunnable |
