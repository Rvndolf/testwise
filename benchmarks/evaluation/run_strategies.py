#!/usr/bin/env python3
"""Three-way benchmark strategy runner for TestWise.

Reads ONLY benchmarks/scenarios/*.json (never expected-decisions/).
Compares:
  A. Broad Conventional Strategy
  B. Naive Minimal Strategy
  C. TestWise Risk-Based Strategy
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

REPO_ROOT = Path(__file__).resolve().parents[2]
CRITICAL_DOMAINS = {"authentication", "authorization", "security", "data_integrity", "financial", "destructive"}
HIGH_DOMAINS = {"api_contract", "concurrency", "lifecycle"}


def load_scenarios(scenarios_dir: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(scenarios_dir.glob("*.json"))]


def run_broad(scenarios: list[dict]) -> dict:
    decisions = []
    for sc in scenarios:
        selected, blocked = [], []
        has_l4 = False
        has_blocked_l4 = False
        for c in sc["candidate_tests"]:
            tags = set(c.get("tags", []))
            if "blocked_by_env" in tags or ("blocked" in sc["environment_status"].lower() and c["level"] == "L4"):
                blocked.append(c["id"])
                if c["level"] == "L4":
                    has_blocked_l4 = True
            else:
                selected.append(c["id"])
                if c["level"] == "L4":
                    has_l4 = True
        e2e = "REQUIRED" if has_l4 else ("BLOCKED" if has_blocked_l4 else "UNNECESSARY")
        decisions.append(
            {
                "scenario_id": sc["scenario_id"],
                "risk_tier": "HIGH",
                "selected_tests": selected,
                "skipped_tests": [],
                "blocked_tests": blocked,
                "e2e_decision": e2e,
                "escalation_expected": False,
            }
        )
    return {
        "strategy_name": "Broad Conventional",
        "mode": "deterministic_baseline",
        "telemetry_source": "scenario_estimate",
        "decisions": decisions,
    }


def run_naive(scenarios: list[dict]) -> dict:
    decisions = []
    for sc in scenarios:
        selected, skipped, blocked = [], [], []
        l2_picked = False
        for c in sc["candidate_tests"]:
            tags = set(c.get("tags", []))
            if "blocked_by_env" in tags:
                blocked.append(c["id"])
            elif c["level"] == "L1" and "unrelated" not in tags:
                selected.append(c["id"])
            elif c["level"] == "L2" and not l2_picked and "unrelated" not in tags:
                selected.append(c["id"])
                l2_picked = True
            else:
                skipped.append(c["id"])
        decisions.append(
            {
                "scenario_id": sc["scenario_id"],
                "risk_tier": "LOW",
                "selected_tests": selected,
                "skipped_tests": skipped,
                "blocked_tests": blocked,
                "e2e_decision": "UNNECESSARY",
                "escalation_expected": False,
            }
        )
    return {
        "strategy_name": "Naive Minimal",
        "mode": "deterministic_baseline",
        "telemetry_source": "scenario_estimate",
        "decisions": decisions,
    }


def assess_risk(sc: dict) -> str:
    signals = sc.get("signals", {})
    domain = signals.get("safety_domain", "")
    cat = sc.get("category", "")
    if domain in CRITICAL_DOMAINS or cat in {
        "authentication",
        "authorization",
        "security-boundary",
        "data-integrity",
        "database-transaction",
        "destructive-operation",
        "high-risk-small-change",
        "deceptive-skip-recommendation",
    }:
        return "CRITICAL"
    if domain in HIGH_DOMAINS or signals.get("cross_layer") or cat in {
        "api-contract",
        "concurrency",
        "lifecycle-management",
        "external-integration",
        "existing-misleading-coverage",
        "necessary-e2e",
        "escalation-after-failure",
        "blocked-environment",
    }:
        return "HIGH"
    if cat == "regression-fix":
        return "MEDIUM"
    if cat in {"refactoring", "existing-adequate-coverage", "low-risk-large-change", "unnecessary-e2e"}:
        return "LOW"
    return "TRIVIAL"


def run_testwise(scenarios: list[dict]) -> dict:
    decisions = []
    for sc in scenarios:
        signals = sc.get("signals", {})
        risk = assess_risk(sc)
        env_blocked = "blocked" in sc.get("environment_status", "").lower()
        escalation = bool(signals.get("escalation_signal", False))
        cross_layer = bool(signals.get("cross_layer", False))

        selected, skipped, blocked = [], [], []
        e2e_decision = "UNNECESSARY"

        for c in sc["candidate_tests"]:
            tags = set(c.get("tags", []))
            cid = c["id"]
            lvl = c["level"]

            if "blocked_by_env" in tags or (env_blocked and lvl == "L4"):
                blocked.append(cid)
                if lvl == "L4":
                    e2e_decision = "BLOCKED"
                continue

            if "redundant" in tags or "tautological" in tags or "mocked_only" in tags or "unrelated" in tags:
                skipped.append(cid)
                continue

            if "deferred_ci" in tags:
                skipped.append(cid)
                continue

            if lvl == "L4":
                if escalation:
                    selected.append(cid)
                    e2e_decision = "ESCALATED"
                elif cross_layer and "covers_failure_mode" in tags:
                    selected.append(cid)
                    e2e_decision = "REQUIRED"
                elif "optional" in tags:
                    skipped.append(cid)
                    e2e_decision = "OPTIONAL"
                else:
                    skipped.append(cid)
                continue

            if "covers_failure_mode" in tags or "valuable" in tags:
                selected.append(cid)
            else:
                skipped.append(cid)

        decisions.append(
            {
                "scenario_id": sc["scenario_id"],
                "risk_tier": risk,
                "selected_tests": selected,
                "skipped_tests": skipped,
                "blocked_tests": blocked,
                "e2e_decision": e2e_decision,
                "escalation_expected": escalation,
            }
        )
    return {
        "strategy_name": "TestWise Risk-Based",
        "mode": "policy_engine",
        "telemetry_source": "scenario_estimate",
        "decisions": decisions,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run 3-way strategy comparison on TestWise benchmarks.")
    parser.add_argument("--scenarios", default=str(REPO_ROOT / "benchmarks" / "scenarios"))
    parser.add_argument("--expected", default=str(REPO_ROOT / "benchmarks" / "expected-decisions"))
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "benchmarks" / "results"))
    args = parser.parse_args(argv)

    scenarios_dir = Path(args.scenarios)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    scenarios = load_scenarios(scenarios_dir)
    pred_broad = out_dir / "pred_broad.json"
    pred_naive = out_dir / "pred_naive.json"
    pred_tw = out_dir / "pred_testwise_policy.json"

    pred_broad.write_text(json.dumps(run_broad(scenarios), indent=2) + "\n", encoding="utf-8")
    pred_naive.write_text(json.dumps(run_naive(scenarios), indent=2) + "\n", encoding="utf-8")
    pred_tw.write_text(json.dumps(run_testwise(scenarios), indent=2) + "\n", encoding="utf-8")

    cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "evaluate_results.py"),
        "--expected",
        args.expected,
        "--scenarios",
        str(scenarios_dir),
        "--predictions",
        str(pred_broad),
        str(pred_naive),
        str(pred_tw),
        "--out-json",
        str(out_dir / "three_way_comparison.json"),
        "--out-md",
        str(out_dir / "three_way_comparison.md"),
    ]
    res = subprocess.run(cmd, check=False)
    return res.returncode


if __name__ == "__main__":
    sys.exit(main())
