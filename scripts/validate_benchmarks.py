#!/usr/bin/env python3
"""Validate TestWise benchmark scenarios and expected decision schemas.

Usage:
    python scripts/validate_benchmarks.py [BENCHMARKS_DIR] [--min-scenarios 24] [--min-holdout 4] [--json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

RISK_TIERS = {"TRIVIAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"}
E2E_DECISIONS = {"UNNECESSARY", "OPTIONAL", "REQUIRED", "BLOCKED", "ESCALATED"}
LEVELS = {"L1", "L2", "L3", "L4"}
SPLITS = {"core", "holdout"}

SCENARIO_FIELDS = {
    "scenario_id",
    "title",
    "category",
    "split",
    "project_context",
    "change_description",
    "relevant_code",
    "existing_tests",
    "realistic_failure_modes",
    "candidate_tests",
    "environment_status",
}

EXPECTED_FIELDS = {
    "scenario_id",
    "risk_tier",
    "expected_decision_summary",
    "required_tests",
    "valuable_tests",
    "tests_to_skip",
    "deferred_tests",
    "blocked_tests",
    "e2e_decision",
    "escalation_expected",
    "explanation",
    "expected_outcome",
    "expected_detection_layer",
}

REQUIRED_CATEGORIES = {
    "trivial-change",
    "type-only-change",
    "ui-only-change",
    "refactoring",
    "database-transaction",
    "api-contract",
    "authentication",
    "authorization",
    "security-boundary",
    "data-integrity",
    "concurrency",
    "lifecycle-management",
    "external-integration",
    "regression-fix",
    "existing-adequate-coverage",
    "existing-misleading-coverage",
    "high-risk-small-change",
    "low-risk-large-change",
    "unnecessary-e2e",
    "necessary-e2e",
    "escalation-after-failure",
    "blocked-environment",
    "destructive-operation",
    "deceptive-skip-recommendation",
}


def validate_benchmarks(bench_dir: Path, min_scenarios: int, min_holdout: int) -> dict:
    errors: list[str] = []
    scenarios_dir = bench_dir / "scenarios"
    expected_dir = bench_dir / "expected-decisions"

    if not scenarios_dir.is_dir() or not expected_dir.is_dir():
        return {
            "ok": False,
            "errors": [f"Both scenarios/ and expected-decisions/ must exist inside {bench_dir}"],
            "scenario_count": 0,
            "holdout_count": 0,
        }

    scenario_files = sorted(scenarios_dir.glob("*.json"))
    expected_files = sorted(expected_dir.glob("*.json"))

    scenarios: dict[str, dict] = {}
    expected: dict[str, dict] = {}

    for sf in scenario_files:
        try:
            data = json.loads(sf.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {sf.name}: {exc}")
            continue
        missing = SCENARIO_FIELDS - set(data.keys())
        if missing:
            errors.append(f"{sf.name} missing fields: {sorted(missing)}")
            continue
        sid = data["scenario_id"]
        if sid in scenarios:
            errors.append(f"Duplicate scenario_id: {sid}")
        scenarios[sid] = data

    for ef in expected_files:
        try:
            data = json.loads(ef.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {ef.name}: {exc}")
            continue
        missing = EXPECTED_FIELDS - set(data.keys())
        if missing:
            errors.append(f"{ef.name} missing fields: {sorted(missing)}")
            continue
        sid = data["scenario_id"]
        if sid in expected:
            errors.append(f"Duplicate expected scenario_id: {sid}")
        expected[sid] = data

    missing_expected = sorted(set(scenarios.keys()) - set(expected.keys()))
    extra_expected = sorted(set(expected.keys()) - set(scenarios.keys()))
    if missing_expected:
        errors.append(f"Scenarios missing expected decisions: {missing_expected}")
    if extra_expected:
        errors.append(f"Expected decisions missing scenarios: {extra_expected}")

    holdout_count = 0
    seen_categories: set[str] = set()

    for sid, sc in sorted(scenarios.items()):
        if sc["split"] not in SPLITS:
            errors.append(f"{sid}: invalid split {sc['split']!r}")
        if sc["split"] == "holdout":
            holdout_count += 1
        seen_categories.add(sc["category"])

        cands = sc.get("candidate_tests", [])
        if not isinstance(cands, list) or not cands:
            errors.append(f"{sid}: candidate_tests must be a non-empty list")
            continue
        cand_ids: set[str] = set()
        for c in cands:
            for k in ("id", "description", "level", "estimated_runtime_ms", "critical"):
                if k not in c:
                    errors.append(f"{sid}: candidate test missing {k!r}")
            if c.get("level") not in LEVELS:
                errors.append(f"{sid}: candidate {c.get('id')} has invalid level {c.get('level')!r}")
            if "id" in c:
                if c["id"] in cand_ids:
                    errors.append(f"{sid}: duplicate candidate test id {c['id']!r}")
                cand_ids.add(c["id"])

        exp = expected.get(sid)
        if not exp:
            continue
        if exp["risk_tier"] not in RISK_TIERS:
            errors.append(f"{sid}: invalid risk_tier {exp['risk_tier']!r}")
        if exp["e2e_decision"] not in E2E_DECISIONS:
            errors.append(f"{sid}: invalid e2e_decision {exp['e2e_decision']!r}")

        buckets = {
            "required_tests": set(exp["required_tests"]),
            "valuable_tests": set(exp["valuable_tests"]),
            "tests_to_skip": set(exp["tests_to_skip"]),
            "deferred_tests": set(exp["deferred_tests"]),
            "blocked_tests": set(exp["blocked_tests"]),
        }
        seen_in_exp: set[str] = set()
        for bname, ids in buckets.items():
            unknown = ids - cand_ids
            if unknown:
                errors.append(f"{sid}: {bname} references unknown candidate IDs: {sorted(unknown)}")
            overlap = seen_in_exp & ids
            if overlap:
                errors.append(f"{sid}: overlapping candidate IDs across buckets: {sorted(overlap)}")
            seen_in_exp |= ids

    if len(scenarios) < min_scenarios:
        errors.append(f"Expected at least {min_scenarios} scenarios, found {len(scenarios)}.")
    if holdout_count < min_holdout:
        errors.append(f"Expected at least {min_holdout} holdout scenarios, found {holdout_count}.")
    if min_scenarios >= 24:
        missing_cats = sorted(REQUIRED_CATEGORIES - seen_categories)
        if missing_cats:
            errors.append(f"Missing required benchmark categories: {missing_cats}")

    return {
        "ok": len(errors) == 0,
        "scenario_count": len(scenarios),
        "holdout_count": holdout_count,
        "categories_covered": len(seen_categories),
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate TestWise benchmark suite.")
    parser.add_argument("benchmarks_dir", nargs="?", default="benchmarks", help="Path to benchmarks directory.")
    parser.add_argument("--min-scenarios", type=int, default=24)
    parser.add_argument("--min-holdout", type=int, default=4)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    bench_dir = Path(args.benchmarks_dir)
    if not bench_dir.exists() or not bench_dir.is_dir():
        msg = f"Invalid benchmarks directory: {args.benchmarks_dir}"
        if args.json:
            print(json.dumps({"ok": False, "errors": [msg]}, indent=2))
        else:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 2

    result = validate_benchmarks(bench_dir, args.min_scenarios, args.min_holdout)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"validate_benchmarks: {status} "
            f"({result['scenario_count']} scenarios, {result['holdout_count']} holdout)"
        )
        for err in result["errors"]:
            print(f"  ERROR: {err}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
