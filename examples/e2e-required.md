# Example: E2E Required (Cross-Layer Workflow)

## Context
A change updates the frontend task-submission form (`ui/app.js` changing payload field `dueDate` -> `due_date`) and the backend handler (`api/server.py`) plus persistence (`db/tasks.py`) to store and render task deadlines.

## TestWise Decision

- **Risk Tier:** `HIGH` (Cross-layer contract + persistence + UI state).
- **Selected Checks:**
  - `L1` (`REQUIRED`): Static syntax/lint checks for JS and Python.
  - `L3` (`REQUIRED`): API + DB integration test for `POST /tasks` with `due_date`.
  - `L4` (`REQUIRED`): Cross-layer E2E workflow.
- **E2E Verdict:** `REQUIRED`

### 8-Field E2E Workflow Specification
1. **User goal:** Create a task with a due date in the UI and see it persist across reload.
2. **Initial state:** Clean database, server running on local test port, empty task list.
3. **Critical transitions:** Open app -> fill title + due date -> submit form -> reload page.
4. **Observable expected results:** `POST /tasks` returns `201`, task appears in DOM with formatted due date, and remains visible after reload.
5. **Meaningful failure modes:** Frontend sending `dueDate` while backend expects `due_date`; UI failing to clear/refresh state after `201`.
6. **Required setup:** Start local test server with isolated temp SQLite DB.
7. **Cleanup:** Stop server process and delete temporary SQLite DB file.
8. **Why L1–L3 are insufficient:** Unit tests mock `fetch`, and API tests construct JSON directly—neither catches a field-name mismatch between the real browser form and the backend parser.
