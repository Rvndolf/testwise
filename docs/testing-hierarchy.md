# Testing Hierarchy

TestWise organizes verification into four cost-ordered levels. Always select the **lowest level** that provides adequate evidence for the identified failure modes:

1. **Level 1 — Static Verification:** Syntax checks, type checking, linting, import resolution, and production builds. Lowest cost; sufficient for `TRIVIAL` changes.
2. **Level 2 — Targeted Testing:** Focused unit and regression tests exercising isolated logic with concrete domain assertions.
3. **Level 3 — Integration Testing:** Real database transactions, HTTP/API contracts, filesystem/IPC boundaries, and authentication/authorization middleware without mocking out the boundary under test.
4. **Level 4 — End-to-End (E2E) Testing:** Full cross-layer user workflows (UI -> API -> state -> persistence). Reserved for changes where cheaper levels leave cross-layer wiring unverified.

For E2E justification rules, see [references/e2e-selection.md](../references/e2e-selection.md).
