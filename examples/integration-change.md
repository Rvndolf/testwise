# Example: Integration Change (Mocked Coverage Is Misleading)

## Context
A bug fix in `orders/service.py` wraps inventory deduction and order insertion inside a database transaction so both roll back if payment recording fails. Existing unit tests mock the database session (`MagicMock`) and pass.

## TestWise Decision

- **Risk Tier:** `CRITICAL` (Data integrity and database transaction rollback).
- **Existing Coverage Assessment:** Misleading—mocked `session.rollback()` assertions only prove the mock method was called, not that SQLite/Postgres actually rolls back the inventory row.
- **Selected Checks:**
  - `L1` (`REQUIRED`): `python -m py_compile orders/service.py`
  - `L3` (`REQUIRED`): Real SQLite/DB integration test that forces a payment insert failure and queries the inventory table to verify the stock count remained unchanged.
- **Skipped Checks:**
  - New mocked `L2` unit test (`LOW-VALUE`): Mocking the DB hides the exact rollback failure mode.
  - `L4` Browser E2E (`OPTIONAL`): Persistence atomicity is directly proven at L3.
- **E2E Verdict:** `OPTIONAL`
- **Outcome:** Real L3 integration test verifies atomic rollback against an actual database engine.
