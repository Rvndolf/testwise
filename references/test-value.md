# TestWise Test Value & Classification Rubric

Read this reference at **Stage 3** when classifying candidate tests or deciding whether to write a new test.

## 1. The Failure-Hypothesis Rule

Never generate or run a test without stating a **concrete failure hypothesis**:
> *"If [specific bug] exists in [changed component], this test will fail by observing [specific outcome]."*

If you cannot state a realistic failure hypothesis, the test is `LOW-VALUE` or `REDUNDANT`.

## 2. Classification Decision Table

| Classification | Decision Criteria |
|---|---|
| **REQUIRED** | Targets a realistic failure mode in a `MEDIUM`/`HIGH`/`CRITICAL` change with no equivalent valid coverage, OR covers a mandatory safety domain. |
| **VALUABLE** | Covers a plausible secondary failure mode or regression risk at low execution cost and is not duplicated elsewhere. |
| **REDUNDANT** | Asserts the exact same observable behavior already verified by an existing passing test (or a `VALID` Evidence Ledger entry) with no new failure mode. |
| **LOW-VALUE** | Tests trivial language/framework guarantees (getters/setters, constant literals), mirrors implementation internals, or tests unreachable/irrelevant edge cases. |
| **DEFERRED** | Valid check (e.g., load test, cross-browser matrix, soak test) whose cost/scope belongs in CI/release rather than the current edit loop. |
| **BLOCKED** | Required or valuable check that cannot execute because a dependency, service, credential, or runtime is unavailable. |

## 3. Existing Coverage Inspection Checklist

Before writing any new test:
1. Search existing test files for the changed symbol, route, or component.
2. Check whether an existing test already exercises the changed behavior.
3. If an existing test covers it **with real assertions** (not mocks hiding the change), run that targeted test instead of writing a duplicate.
4. If an existing test covers the happy path only, add a focused test for the uncovered failure mode (e.g., unauthorized access, invalid input, rollback) rather than rewriting the happy path.
5. For bug fixes: verify that a test reproduces the bug before the fix (or would fail if the fix were reverted) and passes after the fix.
