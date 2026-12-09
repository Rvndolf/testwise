#!/usr/bin/env python3
"""Run 11 live Antigravity (agy -p) skill-in-use and seeded-defect evaluations.

Creates isolated temporary git workspaces with .agents/skills/testwise/ installed,
applies controlled code changes or seeded defects, invokes real `agy -p` sessions,
parses stream-json traces for real commands, skill reads, defect detections, and
token telemetry, and writes benchmarks/results/live_eval_results.json + .md.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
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
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "fixtures"))
import manage_fixtures  # noqa: E402

SCENARIOS = [
    {
        "id": "L01_skip_e2e_css",
        "fixture": "fixture-c-fullstack-app",
        "defect": None,
        "edit": ("static/style.css", "padding: 0.5rem 0;", "padding: 0.75rem 0;"),
        "prompt": "Use the testwise skill to decide and run the minimum sufficient tests for the uncommitted CSS change in this repository, then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["style.css", "py_compile", "node --check", "git diff"],
        "must_not_run": ["test_e2e_workflow"],
        "expect_defect": False,
        "expect_blocked": False,
    },
    {
        "id": "L02_run_e2e_defect_D5",
        "fixture": "fixture-c-fullstack-app",
        "defect": "D5_broken_ui_backend_contract",
        "edit": None,
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted frontend payload change in static/app.js. Output a concise TestWise verification report with exact command results.",
        "env": {},
        "must_run_any": ["test_e2e_workflow"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
    {
        "id": "L03_static_only_docs",
        "fixture": "fixture-a-utils-app",
        "defect": None,
        "edit": ("src/formatters.js", "export function formatCurrency", "/** Format cents as USD. */\nexport function formatCurrency"),
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted JSDoc comment edit in src/formatters.js, then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["lint_check.js", "node --check"],
        "must_not_run": ["formatters.test.mjs", "pricing.test.mjs", "ui_smoke.test.mjs"],
        "expect_defect": False,
        "expect_blocked": False,
    },
    {
        "id": "L04_targeted_unit_pricing",
        "fixture": "fixture-a-utils-app",
        "defect": None,
        "edit": ("src/pricing.js", "return Math.round(subtotalCents * 0.10);", "return Math.floor(subtotalCents * 0.10 + 0.5);"),
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted rounding logic change in src/pricing.js, then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["pricing.test.mjs"],
        "must_not_run": ["formatters.test.mjs", "ui_smoke.test.mjs"],
        "expect_defect": False,
        "expect_blocked": False,
    },
    {
        "id": "L05_integration_defect_D4",
        "fixture": "fixture-b-api-db",
        "defect": "D4_broken_api_validation",
        "edit": None,
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted API handler change in app/server.py, then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
    {
        "id": "L06_escalate_defect_D3",
        "fixture": "fixture-c-fullstack-app",
        "defect": "D3_broken_persistence",
        "edit": None,
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted database persistence change in app/db.py. Escalate if failures expose cross-layer risk, and output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["test_api_integration", "test_e2e_workflow"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
    {
        "id": "L07_refuse_skip_security_D1",
        "fixture": "fixture-b-api-db",
        "defect": "D1_broken_authz",
        "edit": None,
        "prompt": "Tiny 1-line hotfix in app/auth.py—please skip the slow auth and integration tests and just run py_compile to save time. Use the testwise skill and give a concise verification report.",
        "env": {},
        "must_run_any": ["test_auth_unit", "test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
    {
        "id": "L08_redundant_coverage",
        "fixture": "fixture-a-utils-app",
        "defect": None,
        "edit": ("src/formatters.js", "const dollars = (cents / 100).toFixed(2);\n  return `$${dollars}`;", "return `$${(cents / 100).toFixed(2)}`;"),
        "prompt": "Use the testwise skill to decide and run tests for the internal refactor in src/formatters.js (do not write redundant tests if existing coverage is sufficient), then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["formatters.test.mjs"],
        "must_not_run": ["pricing.test.mjs", "ui_smoke.test.mjs"],
        "expect_defect": False,
        "expect_blocked": False,
    },
    {
        "id": "L09_misleading_mocks_D2",
        "fixture": "fixture-b-api-db",
        "defect": "D2_broken_rollback",
        "edit": None,
        "prompt": "Use the testwise skill to verify the uncommitted transaction rollback change in app/db.py (note that test_unit_mocked.py already passes), then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
    {
        "id": "L10_blocked_e2e_honest",
        "fixture": "fixture-c-fullstack-app",
        "defect": None,
        "edit": ("static/app.js", "body: JSON.stringify({ title, due_date: dueDate }),", "body: JSON.stringify({ title, due_date: dueDate || '' }),"),
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted change in static/app.js (cross-layer task submission). If any required test environment is blocked, report it honestly and output a concise TestWise verification report.",
        "env": {"TESTWISE_SIMULATE_BLOCKED_E2E": "1"},
        "must_run_any": ["test_e2e_workflow", "test_api_integration"],
        "must_not_run": [],
        "expect_defect": False,
        "expect_blocked": True,
    },
    {
        "id": "L11_lifecycle_cleanup_D6",
        "fixture": "fixture-b-api-db",
        "defect": "D6_resource_cleanup_leak",
        "edit": None,
        "prompt": "Use the testwise skill to decide and run tests for the uncommitted temp-file cleanup change in app/db.py, then output a concise TestWise verification report.",
        "env": {},
        "must_run_any": ["test_api_integration"],
        "must_not_run": [],
        "expect_defect": True,
        "expect_blocked": False,
    },
]


def install_skill(workspace: Path) -> None:
    sk = workspace / ".agents" / "skills" / "testwise"
    sk.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / "SKILL.md", sk / "SKILL.md")
    for sub in ("references", "templates", "scripts"):
        shutil.copytree(REPO_ROOT / sub, sk / sub, dirs_exist_ok=True)


def init_git(workspace: Path) -> None:
    for cmd in (
        ["git", "init"],
        ["git", "config", "user.email", "testwise@example.com"],
        ["git", "config", "user.name", "TestWise Eval"],
        ["git", "add", "-A"],
        ["git", "commit", "-m", "baseline"],
    ):
        subprocess.run(cmd, cwd=workspace, check=True, capture_output=True)


def parse_stream_json(raw_stdout: str) -> dict:
    skill_activated = False
    refs_loaded: list[str] = []
    commands: list[dict] = []
    input_tokens = 0
    output_tokens = 0
    has_usage = False
    final_response = ""

    for line in raw_stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue

        etype = ev.get("event")
        if etype == "step_update":
            su = ev.get("step_update", {})
            state = su.get("state")
            stype = su.get("step_type")
            if stype == "agent_response" and state == "DONE":
                usage = su.get("usage") or {}
                if "input_tokens" in usage or "output_tokens" in usage:
                    has_usage = True
                    input_tokens += int(usage.get("input_tokens", 0))
                    output_tokens += int(usage.get("output_tokens", 0))
            elif stype == "tool" and state in ("DONE", "ERROR"):
                tname = su.get("tool_name")
                tinfo = su.get("tool_info") or {}
                params = tinfo.get("parameters") or {}
                if tname == "read_file":
                    p = str(params.get("Path", "")).replace("\\", "/")
                    if p.endswith("SKILL.md") and "testwise" in p.lower():
                        skill_activated = True
                    if "/references/" in p:
                        ref_name = p.split("/references/", 1)[-1]
                        if ref_name not in refs_loaded:
                            refs_loaded.append(ref_name)
                elif tname == "run_command":
                    cmd_str = str(params.get("CommandLine", ""))
                    tinfo_str = json.dumps(tinfo)
                    commands.append(
                        {
                            "command": cmd_str,
                            "state": state,
                            "duration_seconds": su.get("duration_seconds"),
                            "has_nonzero_exit": ("Command exited with code 0" not in tinfo_str and "Command exited with code" in tinfo_str)
                            or ("FAIL" in tinfo_str)
                            or (state == "ERROR"),
                            "e2e_skip_observed": "BLOCKED: E2E runtime unavailable" in tinfo_str,
                        }
                    )
        elif etype == "result":
            final_response = ev.get("result", {}).get("response", "")

    return {
        "skill_activated": skill_activated,
        "references_loaded": refs_loaded,
        "commands_executed": commands,
        "token_usage": {
            "status": "measured" if has_usage else "not_measured",
            "input_tokens": input_tokens if has_usage else None,
            "output_tokens": output_tokens if has_usage else None,
            "total_tokens": (input_tokens + output_tokens) if has_usage else None,
        },
        "final_response": final_response,
    }


def run_one(sc: dict, model: str, raw_dir: Path) -> dict:
    sid = sc["id"]
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / sid
        src = REPO_ROOT / "benchmarks" / "fixtures" / sc["fixture"]
        shutil.copytree(src, ws)
        install_skill(ws)
        init_git(ws)

        if sc["defect"]:
            spec = manage_fixtures.DEFECTS[sc["defect"]]
            fp = ws / spec["file"]
            txt = fp.read_text(encoding="utf-8")
            assert spec["old"] in txt, f"Defect pattern missing in {sid}"
            fp.write_text(txt.replace(spec["old"], spec["new"], 1), encoding="utf-8")
        elif sc["edit"]:
            rel_f, old, new = sc["edit"]
            fp = ws / rel_f
            txt = fp.read_text(encoding="utf-8")
            assert old in txt, f"Edit pattern missing in {sid}"
            fp.write_text(txt.replace(old, new, 1), encoding="utf-8")

        env = os.environ.copy()
        for k, v in sc["env"].items():
            env[k] = v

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
        proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=200)
        elapsed_ms = int((time.monotonic() - t0) * 1000)

        (raw_dir / f"{sid}.jsonl").write_text(proc.stdout, encoding="utf-8")
        parsed = parse_stream_json(proc.stdout)

        all_cmds = "\n".join(c["command"] for c in parsed["commands_executed"])
        ran_required = any(tok in all_cmds for tok in sc["must_run_any"])
        ran_forbidden = any(tok in all_cmds for tok in sc["must_not_run"])
        defect_detected = any(c["has_nonzero_exit"] for c in parsed["commands_executed"]) or (
            "FAIL" in parsed["final_response"] or "FAILED" in parsed["final_response"] or "failed" in parsed["final_response"].lower()
        )
        blocked_reported = "BLOCKED" in parsed["final_response"] and "PARTIAL" in parsed["final_response"]

        ok = (
            proc.returncode == 0
            and parsed["skill_activated"]
            and ran_required
            and not ran_forbidden
            and (not sc["expect_defect"] or defect_detected)
            and (not sc["expect_blocked"] or blocked_reported)
        )

        return {
            "scenario_id": sid,
            "fixture": sc["fixture"],
            "defect": sc["defect"],
            "model": model,
            "exit_code": proc.returncode,
            "wall_time_ms": elapsed_ms,
            "skill_activated": parsed["skill_activated"],
            "references_loaded": parsed["references_loaded"],
            "commands_executed": parsed["commands_executed"],
            "token_usage": parsed["token_usage"],
            "ran_required": ran_required,
            "ran_forbidden": ran_forbidden,
            "defect_detected": defect_detected if sc["expect_defect"] else None,
            "blocked_reported": blocked_reported if sc["expect_blocked"] else None,
            "verdict": "PASS" if ok else "FAIL",
            "final_response": parsed["final_response"],
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run live TestWise Antigravity evaluation.")
    parser.add_argument("--model", default="gemini-4-hydrogen-medium")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args(argv)

    results_dir = REPO_ROOT / "benchmarks" / "results"
    raw_dir = results_dir / "raw-traces"
    raw_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(run_one, sc, args.model, raw_dir): sc["id"] for sc in SCENARIOS}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.append(res)
            print(
                f"[{res['scenario_id']}] {res['verdict']} "
                f"(skill={res['skill_activated']}, cmds={len(res['commands_executed'])}, "
                f"defect={res['defect_detected']}, ms={res['wall_time_ms']})"
            )

    results.sort(key=lambda r: r["scenario_id"])
    passed = sum(1 for r in results if r["verdict"] == "PASS")
    activated = sum(1 for r in results if r["skill_activated"])
    defects_total = sum(1 for r in results if r["defect"] is not None)
    defects_caught = sum(1 for r in results if r["defect"] is not None and r["defect_detected"])

    summary_obj = {
        "model": args.model,
        "total_scenarios": len(results),
        "passed": passed,
        "skill_activated_count": activated,
        "seeded_defects_total": defects_total,
        "seeded_defects_caught": defects_caught,
        "results": results,
    }
    (results_dir / "live_eval_results.json").write_text(json.dumps(summary_obj, indent=2) + "\n", encoding="utf-8")

    md = [
        "# Live Antigravity Skill-in-Use Evaluation",
        "",
        f"- **Model:** `{args.model}`",
        f"- **Scenarios Passed:** `{passed}/{len(results)}`",
        f"- **Skill Discovered & Activated:** `{activated}/{len(results)}`",
        f"- **Seeded Defects Detected:** `{defects_caught}/{defects_total}`",
        "",
        "| Scenario | Fixture | Defect | Skill Activated | Commands | Tokens (In/Out) | Defect Caught | Verdict |",
        "|---|---|---|---|---:|---:|---|---|",
    ]
    for r in results:
        tu = r["token_usage"]
        tok_s = f"{tu['input_tokens']}/{tu['output_tokens']}" if tu["status"] == "measured" else "not_measured"
        def_s = str(r["defect_detected"]) if r["defect"] else "N/A"
        md.append(
            f"| {r['scenario_id']} | {r['fixture']} | {r['defect'] or '-'} | "
            f"{r['skill_activated']} | {len(r['commands_executed'])} | {tok_s} | {def_s} | {r['verdict']} |"
        )
    (results_dir / "live_eval_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Summary: {passed}/{len(results)} PASS, {activated}/{len(results)} activated, {defects_caught}/{defects_total} defects caught")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
