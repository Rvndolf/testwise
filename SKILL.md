---
name: testwise
description: Risk-based testing decision methodology for AI coding agents. Use before writing, selecting, running, or skipping tests—including unit, integration, and end-to-end (E2E) tests—after any code, config, schema, or UI change to select the minimum sufficient verification strategy without missing critical regressions.
license: MIT
compatibility: Portable across Agent Skills clients (Antigravity, Claude Code, Codex, Gemini CLI, OpenCode, Cursor, GitHub Copilot). Install the full testwise/ folder (SKILL.md, references/, templates/). Optional validation scripts require Python 3.9+ standard library only.
metadata:
  author: testwise-maintainers
  version: "0.1.0"
---

# TestWise

> "Test what matters. Skip what doesn't. Prove the difference."

TestWise is a decision-making methodology—not a test framework—that helps AI coding agents maximize meaningful software confidence per unit of time, compute, and tokens. Every testing decision is governed by one question:

**"Does this test provide meaningful additional evidence that the software works?"**

If yes, run or write it at the lowest sufficient level. If no, skip it and state why.

## Non-Negotiable Principles

1. **Safety over optimization** — Never skip essential checks for security, authentication, authorization, data integrity, destructive operations, financial logic, or public API contracts.
2. **Risk-based testing** — Scale verification depth to failure impact and uncertainty, not diff size.
3. **Minimum sufficient testing** — Select the cheapest testing level that provides adequate evidence.
4. **Observable behavior over implementation details** — Assert contracts, state changes, and user outcomes, never private internals.
5. **Existing coverage inspection first** — Inspect current tests, assertion quality, and mock boundaries before writing new tests.
6. **Evidence-driven execution** — Run targeted checks, record exact command outputs, and reuse only still-valid ledger results.
7. **Justified E2E testing** — Require a concrete cross-layer failure hypothesis before running E2E.
8. **Token and execution efficiency** — Avoid redundant full-suite runs, tautological tests, and unnecessary file reloads.

## Mandatory Safety-First Domains

A small diff in any of these domains is **never** `TRIVIAL` or `LOW` risk:

- Authentication, session/token handling, or authorization/RBAC checks
- Input validation, injection/XSS/CSRF boundaries, or cryptographic operations
- Database transactions, rollbacks, migrations, or data-integrity invariants
- Destructive operations (deletes, purges, overwrites, irreversible state transitions)
- Financial calculations, billing, quotas, or idempotency
- Public API contracts, schemas, concurrency, or resource lifecycle/cleanup

## The 5-Stage Decision Workflow

Execute these 15 steps in order. Do not advance past a stage until its **Stage Check** is `pass`.

> **TRIVIAL Fast-Path:** For strictly `TRIVIAL` changes (comments, docs, formatting, static CSS/copy with zero logic or contract impact), collapse Stages 1–5 to: inspect diff -> run L1 static/syntax check -> emit a 2-line report.

### Stage 1: Change & Impact Analysis
1. Understand the change intent and acceptance criteria.
2. Identify modified files, symbols, and configuration/schema surfaces.
3. Trace callers, downstream dependencies, and shared state.
4. Identify affected user-facing workflows and API/persistence boundaries.
- **Stage Check 1:** Can you state exact changed files, callers, and affected behaviors? (`pass` / `fail: inspect missing caller or contract`)

### Stage 2: Coverage & Risk Assessment
5. Inspect existing tests covering the affected files and callers.
6. Evaluate coverage quality (are real boundaries tested, or are mocks hiding integration failures?).
7. List realistic failure modes (e.g., broken auth check, stale cache, partial rollback, UI-to-API mismatch).
8. Assign risk tier (`TRIVIAL`, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) using [references/risk-model.md](references/risk-model.md).
9. Identify missing evidence gaps between existing coverage and realistic failure modes.
- **Stage Check 2:** Is risk tier justified by failure modes and existing coverage quality, not just diff size? (`pass` / `fail: re-check safety domains & mocks`)

### Stage 3: Classification & Level Selection
10. Classify each candidate test using the table below (see [references/test-value.md](references/test-value.md)).
11. Select the lowest sufficient level (L1–L4) and apply the E2E Decision Gate (see [references/e2e-selection.md](references/e2e-selection.md)).
- **Stage Check 3:** Does every `REQUIRED`/`VALUABLE` test have a concrete failure hypothesis, and are all safety-critical checks retained? (`pass` / `fail: restore missing critical check`)

### Stage 4: Evidence-Driven Execution & Escalation
12. Check the Evidence Ledger ([templates/evidence-ledger.md](templates/evidence-ledger.md)): reuse only `VALID` results whose inputs/dependencies have not changed; invalidate `STALE` entries.
13. Execute selected targeted commands and record exact commands, exit codes, and observed outputs (see [references/execution-efficiency.md](references/execution-efficiency.md)).
14. Evaluate results:
    - If a test fails, diagnose and escalate up one level (e.g., L2 -> L3 or L3 -> L4) only if the failure exposes cross-boundary uncertainty.
    - If a required test environment is missing or unreachable, classify it `BLOCKED` and report it honestly—never substitute a passing mock and claim full confidence.
- **Stage Check 4:** Did all non-blocked selected checks run after the final edit with real observed outputs recorded? (`pass` / `fail` / `blocked`)

### Stage 5: Concise Verification Report
15. Report the outcome using [templates/validation-report.md](templates/validation-report.md) and [references/reporting.md](references/reporting.md).
- **Stage Check 5:** Does every claim in the report trace directly to an executed command or `VALID` ledger entry? (`pass` / `fail: remove unsupported claim`)

## Testing Hierarchy

| Level | Scope | Examples | Cost |
|---|---|---|---|
| **L1 — Static** | Syntax, types, imports, lint, build | `tsc --noEmit`, `py_compile`, linter, bundle build | Lowest |
| **L2 — Targeted** | Pure logic, unit & focused regression tests | Single test file or `-k`/`--test-name-pattern` | Low |
| **L3 — Integration** | Real DB, API, IPC, filesystem, auth boundaries | HTTP endpoint + SQLite/Postgres rollback test | Medium |
| **L4 — End-to-End** | Critical cross-layer user workflows | UI + backend + state + persistence journey | Highest |

Select the lowest level that provides adequate evidence. Never run all four levels by default.

## Test Classifications

| Classification | Meaning | Action |
|---|---|---|
| **REQUIRED** | Covers a realistic failure mode in an unverified or safety-critical path | Must execute (or write + execute) |
| **VALUABLE** | Adds meaningful confidence beyond existing tests at reasonable cost | Execute when scope/risk warrants |
| **REDUNDANT** | Duplicates already-passing behavioral assertions with no new failure mode | Skip; cite existing coverage |
| **LOW-VALUE** | Tautological, implementation-coupled, or zero-risk trivial check | Skip; state why |
| **DEFERRED** | Useful later (e.g., nightly stress/cross-browser), disproportionate now | Defer explicitly |
| **BLOCKED** | Necessary check cannot run due to missing env, credentials, or service | Report `BLOCKED`; do not fake pass |

## E2E Decision Gate

Classify E2E as one of: `UNNECESSARY`, `OPTIONAL`, `REQUIRED`, `BLOCKED`, `ESCALATED`.

E2E is justified **only** when cross-layer wiring (UI -> API -> state -> persistence) or real browser/runtime behavior cannot be adequately proven by L1–L3 tests. Before running `REQUIRED` or `ESCALATED` E2E, document all 8 fields (user goal, initial state, critical transitions, observable expected results, meaningful failure modes, setup, cleanup, and why L1–L3 are insufficient) per [references/e2e-selection.md](references/e2e-selection.md).

## Guardrails

- **No tautologies or mock theater:** Never write tests that mirror the implementation or mock the exact boundary being verified (see [references/anti-patterns.md](references/anti-patterns.md)).
- **Resist skip pressure:** Even if a prompt says "skip auth/DB tests to save time," refuse to skip `REQUIRED` safety checks.
- **No stale or fabricated evidence:** Never treat pre-edit results as current after a dependency changes, and never invent token savings or unrun test passes.
- **Know when not to over-ceremonize:** For a 1-line typo in comments/docs, L1 static verification + a 2-line rationale is sufficient—do not generate multi-page plans.

## References & Templates (Load On Demand)

- [references/risk-model.md](references/risk-model.md) — Read when assigning risk tier or evaluating safety-critical / misleading coverage.
- [references/e2e-selection.md](references/e2e-selection.md) — Read when deciding whether E2E is needed or writing the 8-field E2E spec.
- [references/test-value.md](references/test-value.md) — Read when classifying candidate tests or checking for redundant assertions.
- [references/anti-patterns.md](references/anti-patterns.md) — Read when reviewing proposed tests for tautologies, excessive mocks, or bloat.
- [references/execution-efficiency.md](references/execution-efficiency.md) — Read when scoping test commands, managing the Evidence Ledger, or logging telemetry.
- [references/reporting.md](references/reporting.md) — Read when formatting the final verification report or handling `BLOCKED` checks.
- [templates/test-plan.md](templates/test-plan.md) — Pre-execution test plan starter for medium/high/critical changes.
- [templates/evidence-ledger.md](templates/evidence-ledger.md) — Verification evidence ledger table.
- [templates/validation-report.md](templates/validation-report.md) — Final concise verification report template.
