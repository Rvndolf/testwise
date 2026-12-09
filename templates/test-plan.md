# TestWise Test Plan

- **Change Summary:** `<brief description of code/config/UI change>`
- **Affected Files & Callers:** `<files, functions, routes, schemas>`
- **Existing Coverage Assessment:** `<what existing tests cover, and whether mocks hide boundaries>`
- **Realistic Failure Modes:** `<concrete bugs that could occur>`
- **Assigned Risk Tier:** `TRIVIAL | LOW | MEDIUM | HIGH | CRITICAL`

## Candidate Tests

| ID | Target / Description | Level (L1–L4) | Classification | Failure Hypothesis / Rationale |
|---|---|---|---|---|
| T1 | `<command or test>` | `L1` | `REQUIRED` | `<what failure mode this proves or why skipped>` |

## E2E Decision Gate

- **E2E Verdict:** `UNNECESSARY | OPTIONAL | REQUIRED | BLOCKED | ESCALATED`
- **Rationale:** `<why L1–L3 is sufficient or insufficient>`

*(If `REQUIRED` or `ESCALATED`, include the 8-field E2E Workflow Specification below.)*

1. **User goal:**
2. **Initial state:**
3. **Critical transitions:**
4. **Observable expected results:**
5. **Meaningful failure modes:**
6. **Required setup:**
7. **Cleanup:**
8. **Why L1–L3 are insufficient:**
