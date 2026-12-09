# Risk Assessment

TestWise decouples **risk** from **diff size**. A 1-line authorization or SQL transaction change is `CRITICAL`, whereas a 20-file internal symbol rename verified by a strict type checker may be `LOW`.

Key steps in Stage 2:
1. Check whether the change touches a **Mandatory Safety-First Domain** (auth, RBAC, security, data integrity/transactions, destructive operations, financial logic, public API contracts, concurrency/lifecycle).
2. Inspect existing tests for **misleading coverage** (mocked-out DB/auth boundaries, mock-call assertions, happy-path-only checks).
3. Assign one of five tiers: `TRIVIAL`, `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`.

Full rubric: [references/risk-model.md](../references/risk-model.md).
