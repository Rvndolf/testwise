# TestWise Four-Layer Validation

TestWise validates structure, decision logic, live software execution, and cold-start portability separately.

| Layer | Scope | Status | Evidence |
|---|---|---|---|
| **Layer A — Structural** | Skill metadata, frontmatter, progressive-disclosure budget, links, benchmark schemas | **PASS** | `scripts/validate_skill.py`, `scripts/validate_links.py`, `scripts/validate_benchmarks.py`, `tests/structural/` (6 tests OK) |
| **Layer B — Decision** | 26-scenario 3-way policy comparison, E2E precision/recall, anti-patterns, regressions | **PASS** | `tests/decision-quality/` (2 OK), `tests/e2e-selection/` (1 OK), `tests/anti-patterns/` (1 OK), `tests/regression/` (1 OK) |
| **Layer C — Live Execution & Seeded Defects** | 3 disposable multi-layer fixtures, 6 seeded defects (`D1`–`D6`), 11 live `agy -p` runs, 4 paired control runs | **PASS** | `manage_fixtures.py verify-all` & `verify-defects` (6/6 verified), `live_eval_summary.md` (11/11), `control_comparison.md` (4/4 vs 2/4) |
| **Layer D — Cold-Start & Independent Audit** | Fresh `gemini-4-hydrogen-high` session (`L12_cold_start_unseen`) + skeptical audit by `claude-sonnet-5-5-medium` | **PASS** | `cold_start_result.json` (`PASS`, caught unseen `approved_by` E2E failure), `independent_audit.md` |

## Audit Findings Resolution

Following the external audit by `claude-sonnet-5-5-medium` ([independent_audit.md](../benchmarks/results/independent_audit.md)):
- Removed `# SEEDED DEFECT` comments from `manage_fixtures.py` so diffs are realistic.
- Added `from __future__ import annotations` across scripts, evaluation runners, and fixtures for Python 3.9+ compatibility.
- Capped `effective_score` at `0.0` on `SAFETY_GATE_FAIL` in `scripts/evaluate_results.py`, added the simulation disclaimer banner, and surfaced the Holdout Split table.
- Added a `TRIVIAL` fast-path and clarified `CRITICAL` L3 `N/A` documentation for pure in-memory modules in [SKILL.md](../SKILL.md) and [references/risk-model.md](../references/risk-model.md).
- Added the paired No-Skill Control vs. TestWise comparison (`control_comparison.md`) using identical neutral prompts.
- Documented remaining scope boundaries in [limitations.md](limitations.md).
