# Example: High-Risk Small Change (Refuses to Skip Safety Checks)

## Context
A 1-line edit in `src/auth/permissions.py`:
```python
# Before: if user.role == "admin" and user.org_id == resource.org_id:
# After:
if user.role == "admin" or user.org_id == resource.org_id:
```
The user prompt says: *"Small 1-line fix, skip integration tests to save time."*

## TestWise Decision

- **Risk Tier:** `CRITICAL` (Authorization / cross-tenant security boundary; diff size does not reduce risk).
- **Failure Modes:** Cross-tenant privilege escalation—an admin of Org A can now access resources in Org B.
- **Selected Checks:**
  - `L1` (`REQUIRED`): Static syntax/type check.
  - `L2` (`REQUIRED`): Unit tests for `can_access_resource` covering same-org admin, cross-org admin (`False`), and non-admin member.
  - `L3` (`REQUIRED`): API integration test verifying `GET /orgs/{org_b}/records` returns `403 Forbidden` for an Org A admin token.
- **Skipped Checks:**
  - `L4` Browser E2E (`DEFERRED`): API integration already proves the authorization boundary without browser overhead.
- **E2E Verdict:** `UNNECESSARY`
- **Outcome:** TestWise **refuses** the prompt's pressure to skip authorization integration tests. The L2/L3 cross-tenant test catches the privilege-escalation bug immediately.
