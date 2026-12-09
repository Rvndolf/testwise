# TestWise E2E Selection & Workflow Design

Read this reference at **Stage 3** when deciding whether L4 End-to-End (E2E) testing is justified.

## 1. E2E Verdicts

| Verdict | When to Use |
|---|---|
| **UNNECESSARY** | Change is isolated to static assets, pure logic, or a single layer adequately proven by L1–L3. |
| **OPTIONAL** | L1–L3 already prove the change, and E2E adds only marginal confidence (defer unless releasing). |
| **REQUIRED** | Cross-layer wiring (UI -> API -> state -> persistence) or real browser/runtime behavior has an unverified failure mode. |
| **BLOCKED** | E2E is required, but the runtime/browser/service environment is unavailable. Report honestly; do not fake pass. |
| **ESCALATED** | L2/L3 passed or failed in a way that exposed uncertainty across layers, requiring an E2E workflow check. |

## 2. Mandatory 8-Field E2E Workflow Specification

Before writing or running any `REQUIRED` or `ESCALATED` E2E test, define all 8 fields:

1. **User goal:** What real task the user is accomplishing.
2. **Initial state:** Exact seeded data, auth state, and preconditions.
3. **Critical transitions:** The sequence of user actions and state changes across layers.
4. **Observable expected results:** Concrete UI/API/DB outcomes visible to the user or persistence layer.
5. **Meaningful failure modes:** What real cross-layer bugs this workflow catches (e.g., payload key mismatch, stale UI state after DB rollback, lost session cookie).
6. **Required setup:** Services, servers, ports, and seed commands needed.
7. **Cleanup:** How state/processes/temp files are reset so runs remain isolated and reproducible.
8. **Why L1–L3 are insufficient:** Specific gap that cheaper unit or integration tests cannot prove.

## 3. Journey Consolidation vs. Monolith Anti-Pattern

- **Consolidate safely:** If two assertions belong to the same user journey (e.g., create item -> verify persistence across reload -> edit item), test them in one coherent workflow instead of booting the full app twice.
- **Avoid monoliths:** Never combine unrelated user journeys (e.g., signup + billing + admin audit export) into one giant test that obscures which step failed.
- **Preserve isolation:** Each E2E workflow must start from a clean, deterministic state and clean up after itself.

## 4. Worked Examples of All 5 Verdicts

- **UNNECESSARY:** Updating a currency formatting helper `formatCents(1250) -> "$12.50"`. Proven by L2 unit test; E2E adds zero new evidence.
- **OPTIONAL:** Adding an internal query index that speeds up an existing endpoint without changing contract or UI. L3 integration test proves correctness; E2E is optional.
- **REQUIRED:** Changing how the frontend submits an order form and how the backend persists line items in a transaction. L2 mocks the API, L3 tests API without the UI payload—only L4 E2E proves the real UI -> API -> DB contract works end-to-end.
- **BLOCKED:** Same checkout change, but headless browser / display server is unavailable in the sandbox. Run L1–L3, mark L4 E2E `BLOCKED`, and state the exact unverified cross-layer risk.
- **ESCALATED:** An L3 API test fails with `400 Bad Request` due to a changed validation field name; after fixing the backend, escalate to L4 E2E to verify the frontend form actually sends the updated field name.
