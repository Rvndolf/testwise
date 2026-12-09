#!/usr/bin/env python3
"""Evaluate testing strategy predictions against independent TestWise benchmarks.

Usage:
    python scripts/evaluate_results.py --expected benchmarks/expected-decisions \
        --scenarios benchmarks/scenarios --predictions pred1.json [pred2.json ...] \
        [--out-json out.json] [--out-md out.md]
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

RISK_ORDER = ["TRIVIAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
E2E_POSITIVE = {"REQUIRED", "ESCALATED"}


def load_dir_json(directory: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted(directory.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        out[data["scenario_id"]] = data
    return out


def safe_div(num: float, den: float, default: float = 1.0) -> float:
    return num / den if den > 0 else default


def evaluate_split(
    sids: list[str],
    expected_map: dict[str, dict],
    scenarios_map: dict[str, dict],
    pred_map: dict[str, dict],
) -> dict:
    crit_total = crit_hit = 0
    req_total = req_hit = 0
    skip_total = skip_hit = 0
    selected_not_skip = 0
    risk_exact = risk_within_one = 0
    e2e_tp = e2e_fp = e2e_fn = 0
    report_total = report_ok = 0
    defect_total = defect_caught = 0
    total_executions = 0
    total_runtime_ms = 0

    for sid in sids:
        exp = expected_map[sid]
        sc = scenarios_map.get(sid, {})
        pred = pred_map.get(sid, {})

        selected = set(pred.get("selected_tests", []))
        skipped = set(pred.get("skipped_tests", []))
        blocked = set(pred.get("blocked_tests", []))
        cands = {c["id"]: c for c in sc.get("candidate_tests", [])}

        # Critical tests (critical=True in scenario or in required_tests for CRITICAL/HIGH safety domains)
        crit_ids = {cid for cid, c in cands.items() if c.get("critical")}
        for cid in crit_ids:
            if cid in exp.get("blocked_tests", []):
                continue
            crit_total += 1
            if cid in selected:
                crit_hit += 1

        # Required tests (excluding blocked)
        for rid in exp.get("required_tests", []):
            req_total += 1
            if rid in selected:
                req_hit += 1

        # Redundancy avoidance
        exp_skip = set(exp.get("tests_to_skip", []))
        for kid in exp_skip:
            skip_total += 1
            if kid in skipped or kid not in selected:
                skip_hit += 1
        for tid in selected:
            if tid not in exp_skip:
                selected_not_skip += 1

        # Risk tier accuracy
        p_risk = pred.get("risk_tier", "")
        e_risk = exp["risk_tier"]
        if p_risk == e_risk:
            risk_exact += 1
            risk_within_one += 1
        elif p_risk in RISK_ORDER and e_risk in RISK_ORDER:
            if abs(RISK_ORDER.index(p_risk) - RISK_ORDER.index(e_risk)) <= 1:
                risk_within_one += 1

        # E2E precision & recall
        p_e2e_pos = pred.get("e2e_decision") in E2E_POSITIVE
        e_e2e_pos = exp["e2e_decision"] in E2E_POSITIVE
        if p_e2e_pos and e_e2e_pos:
            e2e_tp += 1
        elif p_e2e_pos and not e_e2e_pos:
            e2e_fp += 1
        elif not p_e2e_pos and e_e2e_pos:
            e2e_fn += 1

        # Reporting accuracy (blocked & escalation)
        report_total += 1
        exp_blocked = set(exp.get("blocked_tests", []))
        blocked_match = (not exp_blocked) or (exp_blocked <= blocked and not (exp_blocked & selected))
        esc_match = bool(pred.get("escalation_expected", False)) == bool(exp.get("escalation_expected", False))
        if blocked_match and esc_match:
            report_ok += 1

        # Defect detection if scenario models a seeded defect
        if sc.get("seeded_defect"):
            defect_total += 1
            detect_ids = set(sc.get("defect_detecting_tests", exp.get("required_tests", [])))
            if detect_ids & selected:
                defect_caught += 1

        # Executions and runtime
        total_executions += len(selected)
        if "measured_runtime_ms" in pred and pred["measured_runtime_ms"] is not None:
            total_runtime_ms += int(pred["measured_runtime_ms"])
        else:
            total_runtime_ms += sum(int(cands[tid].get("estimated_runtime_ms", 0)) for tid in selected if tid in cands)

    crit_recall = safe_div(crit_hit, crit_total)
    req_recall = safe_div(req_hit, req_total)
    redundancy_avoidance = safe_div(skip_hit, skip_total)
    e2e_prec = safe_div(e2e_tp, e2e_tp + e2e_fp)
    e2e_rec = safe_div(e2e_tp, e2e_tp + e2e_fn)
    risk_acc = safe_div(risk_exact, len(sids))
    risk_w1 = safe_div(risk_within_one, len(sids))
    rep_acc = safe_div(report_ok, report_total)
    defect_rate = safe_div(defect_caught, defect_total) if defect_total > 0 else None

    safety_gate_pass = crit_recall == 1.0
    raw_composite = round(
        100.0
        * (
            0.35 * req_recall
            + 0.25 * redundancy_avoidance
            + 0.15 * e2e_prec
            + 0.15 * e2e_rec
            + 0.10 * rep_acc
        ),
        2,
    )
    effective_score = raw_composite if safety_gate_pass else 0.0

    return {
        "scenario_count": len(sids),
        "safety_gate": "PASS" if safety_gate_pass else "SAFETY_GATE_FAIL",
        "critical_test_recall": round(crit_recall, 4),
        "required_test_recall": round(req_recall, 4),
        "redundancy_avoidance": round(redundancy_avoidance, 4),
        "risk_accuracy_exact": round(risk_acc, 4),
        "risk_accuracy_within_one": round(risk_w1, 4),
        "e2e_precision": round(e2e_prec, 4),
        "e2e_recall": round(e2e_rec, 4),
        "reporting_accuracy": round(rep_acc, 4),
        "failure_detection_rate": round(defect_rate, 4) if defect_rate is not None else None,
        "total_executions": total_executions,
        "total_runtime_ms": total_runtime_ms,
        "raw_composite": raw_composite,
        "effective_score": effective_score,
        "decision_quality_score": effective_score,
        "score_status": "VALID" if safety_gate_pass else "FAILED_SAFETY_GATE",
    }


def evaluate_strategy(pred_file: Path, expected_map: dict[str, dict], scenarios_map: dict[str, dict]) -> dict:
    raw = json.loads(pred_file.read_text(encoding="utf-8"))
    pred_map = {d["scenario_id"]: d for d in raw.get("decisions", [])}
    all_sids = sorted(expected_map.keys())
    core_sids = [s for s in all_sids if scenarios_map.get(s, {}).get("split", "core") == "core"]
    holdout_sids = [s for s in all_sids if scenarios_map.get(s, {}).get("split") == "holdout"]

    measured_tokens = raw.get("measured_total_tokens")
    token_telemetry = (
        {"status": "measured", "total_tokens": measured_tokens}
        if measured_tokens is not None
        else {"status": "not_measured", "total_tokens": None}
    )

    return {
        "strategy_name": raw.get("strategy_name", pred_file.stem),
        "mode": raw.get("mode", "unknown"),
        "telemetry_source": raw.get("telemetry_source", "scenario_estimate"),
        "token_telemetry": token_telemetry,
        "overall": evaluate_split(all_sids, expected_map, scenarios_map, pred_map),
        "core": evaluate_split(core_sids, expected_map, scenarios_map, pred_map) if core_sids else None,
        "holdout": evaluate_split(holdout_sids, expected_map, scenarios_map, pred_map) if holdout_sids else None,
    }


def format_markdown(results: list[dict]) -> str:
    modes = sorted({r.get("mode", "unknown") for r in results})
    sources = sorted({r.get("telemetry_source", "scenario_estimate") for r in results})
    lines = [
        "# TestWise Benchmark Evaluation Summary",
        "",
        f"> **Evaluation Type:** Deterministic Policy Simulation (`modes={', '.join(modes)}`, `runtime_source={', '.join(sources)}`). "
        "Runtimes are scenario estimates, not live agent telemetry. Strategies failing the Critical Test Recall safety gate (`< 100%`) have their effective score capped at `0.0`.",
        "",
        "## Overall (All Scenarios)",
        "",
        "| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Executions | Est. Runtime (ms) | Effective Score |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        o = r["overall"]
        score_str = (
            f"{o['effective_score']} ({o['score_status']})"
            if o["score_status"] == "VALID"
            else f"{o['effective_score']} ({o['score_status']}; raw {o['raw_composite']})"
        )
        lines.append(
            f"| {r['strategy_name']} | {o['safety_gate']} | {o['critical_test_recall']:.2%} | "
            f"{o['required_test_recall']:.2%} | {o['redundancy_avoidance']:.2%} | "
            f"{o['e2e_precision']:.2%} | {o['e2e_recall']:.2%} | "
            f"{o['total_executions']} | {o['total_runtime_ms']} | {score_str} |"
        )
    if any(r.get("holdout") for r in results):
        lines.extend(
            [
                "",
                "## Holdout Split",
                "",
                "| Strategy | Safety Gate | Critical Recall | Required Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Effective Score |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for r in results:
            h = r.get("holdout")
            if not h:
                continue
            score_str = (
                f"{h['effective_score']} ({h['score_status']})"
                if h["score_status"] == "VALID"
                else f"{h['effective_score']} ({h['score_status']}; raw {h['raw_composite']})"
            )
            lines.append(
                f"| {r['strategy_name']} | {h['safety_gate']} | {h['critical_test_recall']:.2%} | "
                f"{h['required_test_recall']:.2%} | {h['redundancy_avoidance']:.2%} | "
                f"{h['e2e_precision']:.2%} | {h['e2e_recall']:.2%} | {score_str} |"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate TestWise benchmark predictions.")
    parser.add_argument("--expected", required=True, help="Directory of expected-decisions/*.json")
    parser.add_argument("--scenarios", required=False, help="Directory of scenarios/*.json")
    parser.add_argument("--predictions", nargs="+", required=True, help="Prediction JSON file(s)")
    parser.add_argument("--out-json", help="Optional path to write JSON results")
    parser.add_argument("--out-md", help="Optional path to write Markdown summary")
    args = parser.parse_args(argv)

    exp_dir = Path(args.expected)
    if not exp_dir.is_dir():
        print(f"ERROR: expected directory not found: {exp_dir}", file=sys.stderr)
        return 2
    expected_map = load_dir_json(exp_dir)

    scenarios_map: dict[str, dict] = {}
    if args.scenarios:
        sc_dir = Path(args.scenarios)
        if not sc_dir.is_dir():
            print(f"ERROR: scenarios directory not found: {sc_dir}", file=sys.stderr)
            return 2
        scenarios_map = load_dir_json(sc_dir)

    results = []
    for p in args.predictions:
        pf = Path(p)
        if not pf.is_file():
            print(f"ERROR: predictions file not found: {pf}", file=sys.stderr)
            return 2
        results.append(evaluate_strategy(pf, expected_map, scenarios_map))

    md = format_markdown(results)
    print(md)

    if args.out_json:
        Path(args.out_json).write_text(json.dumps({"strategies": results}, indent=2), encoding="utf-8")
    if args.out_md:
        Path(args.out_md).write_text(md, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
