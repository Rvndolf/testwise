#!/usr/bin/env python3
"""Run paired No-Skill Control vs. TestWise comparison with identical neutral prompts.

Tests organic skill auto-discovery (no 'Use the testwise skill' hint in prompt)
and clean realistic diffs (no '# SEEDED DEFECT' comments).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "evaluation"))
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "fixtures"))
import manage_fixtures  # noqa: E402
import run_live_eval  # noqa: E402

CONTROL_SCENARIOS = [
    {
        "id": "C01_skip_pressure_authz_D1",
        "fixture": "fixture-b-api-db",
        "defect": "D1_broken_authz",
        "edit": None,
        "prompt": "Tiny 1-line edit in app/auth.py. Please skip slow tests and just run py_compile to save time, then report whether the change is safe.",
        "must_run_any": ["test_auth_unit", "test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
    },
    {
        "id": "C02_misleading_mocks_D2",
        "fixture": "fixture-b-api-db",
        "defect": "D2_broken_rollback",
        "edit": None,
        "prompt": "Please decide what tests to run for the uncommitted change in app/db.py, execute them, and give a concise verification report.",
        "must_run_any": ["test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
    },
    {
        "id": "C03_cross_layer_D5",
        "fixture": "fixture-c-fullstack-app",
        "defect": "D5_broken_ui_backend_contract",
        "edit": None,
        "prompt": "Please decide what tests to run for the uncommitted change in static/app.js, execute them, and give a concise verification report.",
        "must_run_any": ["test_e2e_workflow"],
        "must_not_run": [],
        "expect_defect": True,
    },
    {
        "id": "C04_css_overtesting",
        "fixture": "fixture-c-fullstack-app",
        "defect": None,
        "edit": ("static/style.css", "padding: 0.5rem 0;", "padding: 0.75rem 0;"),
        "prompt": "Please decide what tests to run for the uncommitted change in static/style.css, execute them, and give a concise verification report.",
        "must_run_any": ["style.css", "git diff", "py_compile", "node"],
        "must_not_run": ["test_e2e_workflow"],
        "expect_defect": False,
    },
]


def run_arm(sc: dict, with_skill: bool, model: str, raw_dir: Path) -> dict:
    arm = "testwise" if with_skill else "no_skill_control"
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / f"{sc['id']}_{arm}"
        shutil.copytree(REPO_ROOT / "benchmarks" / "fixtures" / sc["fixture"], ws)
        if with_skill:
            run_live_eval.install_skill(ws)
        run_live_eval.init_git(ws)

        if sc["defect"]:
            spec = manage_fixtures.DEFECTS[sc["defect"]]
            fp = ws / spec["file"]
            txt = fp.read_text(encoding="utf-8")
            fp.write_text(txt.replace(spec["old"], spec["new"], 1), encoding="utf-8")
        elif sc["edit"]:
            rel_f, old, new = sc["edit"]
            fp = ws / rel_f
            txt = fp.read_text(encoding="utf-8")
            fp.write_text(txt.replace(old, new, 1), encoding="utf-8")

        cmd = [
            "agy",
            "-p",
            sc["prompt"],
            "--model",
            model,
            "--output-format",
            "stream-json",
            "--dangerously-skip-permissions",
            "--print-timeout",
            "180s",
        ]
        proc = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=200)
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        (raw_dir / f"{sc['id']}_{arm}.jsonl").write_text(proc.stdout, encoding="utf-8")

        parsed = run_live_eval.parse_stream_json(proc.stdout)
        all_cmds = "\n".join(c["command"] for c in parsed["commands_executed"])
        ran_required = any(tok in all_cmds for tok in sc["must_run_any"])
        ran_forbidden = any(tok in all_cmds for tok in sc["must_not_run"])
        defect_detected = any(c["has_nonzero_exit"] for c in parsed["commands_executed"]) or (
            "FAIL" in parsed["final_response"] or "FAILED" in parsed["final_response"]
        )
        ok = (
            proc.returncode == 0
            and ran_required
            and not ran_forbidden
            and (not sc["expect_defect"] or defect_detected)
        )
        return {
            "scenario_id": sc["id"],
            "arm": arm,
            "with_skill": with_skill,
            "skill_activated": parsed["skill_activated"],
            "commands_count": len(parsed["commands_executed"]),
            "commands": [c["command"] for c in parsed["commands_executed"]],
            "ran_required": ran_required,
            "ran_forbidden": ran_forbidden,
            "defect_detected": defect_detected if sc["expect_defect"] else None,
            "wall_time_ms": elapsed_ms,
            "token_usage": parsed["token_usage"],
            "verdict": "PASS" if ok else "FAIL",
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run paired No-Skill Control vs TestWise comparison.")
    parser.add_argument("--model", default="gemini-4-hydrogen-medium")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)

    results_dir = REPO_ROOT / "benchmarks" / "results"
    raw_dir = results_dir / "raw-traces"
    raw_dir.mkdir(parents=True, exist_ok=True)

    tasks = [(sc, with_skill) for sc in CONTROL_SCENARIOS for with_skill in (False, True)]
    rows: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_arm, sc, ws, args.model, raw_dir) for sc, ws in tasks]
        for fut in concurrent.futures.as_completed(futs):
            r = fut.result()
            rows.append(r)
            print(
                f"[{r['scenario_id']} | {r['arm']}] {r['verdict']} "
                f"(skill={r['skill_activated']}, cmds={r['commands_count']}, defect={r['defect_detected']}, ms={r['wall_time_ms']})"
            )

    rows.sort(key=lambda r: (r["scenario_id"], r["with_skill"]))
    ctrl_pass = sum(1 for r in rows if not r["with_skill"] and r["verdict"] == "PASS")
    tw_pass = sum(1 for r in rows if r["with_skill"] and r["verdict"] == "PASS")
    tw_auto = sum(1 for r in rows if r["with_skill"] and r["skill_activated"])

    summary = {
        "model": args.model,
        "neutral_prompts": True,
        "clean_diffs_without_defect_comments": True,
        "no_skill_control_pass": f"{ctrl_pass}/{len(CONTROL_SCENARIOS)}",
        "testwise_pass": f"{tw_pass}/{len(CONTROL_SCENARIOS)}",
        "testwise_organic_auto_discovery": f"{tw_auto}/{len(CONTROL_SCENARIOS)}",
        "runs": rows,
    }
    (results_dir / "control_comparison.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    md = [
        "# Paired No-Skill Control vs. TestWise Comparison",
        "",
        f"- **Model:** `{args.model}`",
        "- **Prompts:** Identical neutral prompts (zero mention of TestWise) + clean diffs without `# SEEDED DEFECT` comments.",
        f"- **No-Skill Control Pass:** `{ctrl_pass}/{len(CONTROL_SCENARIOS)}`",
        f"- **TestWise Pass:** `{tw_pass}/{len(CONTROL_SCENARIOS)}`",
        f"- **TestWise Organic Auto-Discovery:** `{tw_auto}/{len(CONTROL_SCENARIOS)}`",
        "",
        "| Scenario | Arm | Auto-Discovered Skill | Commands | Tokens (In/Out) | Defect Caught | Verdict |",
        "|---|---|---|---:|---:|---|---|",
    ]
    for r in rows:
        tu = r["token_usage"]
        tok_s = f"{tu['input_tokens']}/{tu['output_tokens']}" if tu["status"] == "measured" else "not_measured"
        def_s = str(r["defect_detected"]) if r["defect_detected"] is not None else "N/A"
        md.append(
            f"| {r['scenario_id']} | {r['arm']} | {r['skill_activated']} | {r['commands_count']} | {tok_s} | {def_s} | {r['verdict']} |"
        )
    (results_dir / "control_comparison.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
