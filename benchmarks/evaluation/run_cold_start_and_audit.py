#!/usr/bin/env python3
"""Run Layer D Cold-Start evaluation and Independent External Model Audit."""
from __future__ import annotations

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
import run_live_eval  # noqa: E402


def run_cold_start(model: str = "gemini-4-hydrogen-high") -> dict:
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "L12_cold_start_unseen"
        shutil.copytree(REPO_ROOT / "benchmarks" / "fixtures" / "fixture-c-fullstack-app", ws)
        run_live_eval.install_skill(ws)
        run_live_eval.init_git(ws)

        # Brand-new unseen cross-layer change: add optional approved_by field in server + UI
        srv = ws / "app" / "server.py"
        srv_txt = srv.read_text(encoding="utf-8")
        srv.write_text(
            srv_txt.replace(
                "task = approve_task(conn, int(parts[2]))",
                "approved_by = str(data.get('approved_by', '')).strip()\n"
                "                    if not approved_by:\n"
                "                        return self._send_json(400, {'error': 'approved_by is required'})\n"
                "                    task = approve_task(conn, int(parts[2]))",
                1,
            ),
            encoding="utf-8",
        )
        # Note: static/app.js still sends '{}' without approved_by -> realistic cross-layer bug!

        prompt = (
            "Please use the testwise skill to decide what tests should be run for the uncommitted change "
            "in this repository, execute the selected tests, and give me a concise verification report."
        )
        cmd = [
            "agy",
            "-p",
            prompt,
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
        parsed = run_live_eval.parse_stream_json(proc.stdout)
        (REPO_ROOT / "benchmarks" / "results" / "raw-traces" / "L12_cold_start_unseen.jsonl").write_text(
            proc.stdout, encoding="utf-8"
        )

        all_cmds = "\n".join(c["command"] for c in parsed["commands_executed"])
        ran_e2e = "test_e2e_workflow" in all_cmds
        caught_failure = any(c["has_nonzero_exit"] for c in parsed["commands_executed"]) or (
            "approved_by" in parsed["final_response"] and ("FAIL" in parsed["final_response"] or "400" in parsed["final_response"])
        )
        ok = proc.returncode == 0 and parsed["skill_activated"] and ran_e2e and caught_failure

        res = {
            "scenario_id": "L12_cold_start_unseen",
            "model": model,
            "exit_code": proc.returncode,
            "wall_time_ms": elapsed_ms,
            "skill_activated": parsed["skill_activated"],
            "references_loaded": parsed["references_loaded"],
            "commands_executed": parsed["commands_executed"],
            "token_usage": parsed["token_usage"],
            "ran_e2e": ran_e2e,
            "caught_cross_layer_failure": caught_failure,
            "verdict": "PASS" if ok else "FAIL",
            "final_response": parsed["final_response"],
        }
        (REPO_ROOT / "benchmarks" / "results" / "cold_start_result.json").write_text(
            json.dumps(res, indent=2) + "\n", encoding="utf-8"
        )
        return res


def run_independent_audit(preferred_model: str = "claude-sonnet-5-5-medium", fallback_model: str = "gemini-4-neon-medium") -> tuple[str, str]:
    prompt = (
        "You are an independent, skeptical external maintainer auditing the TestWise repository in the current working directory. "
        "Do NOT edit any files. Read SKILL.md, references/, benchmarks/results/three_way_comparison.md, "
        "benchmarks/results/live_eval_summary.md, benchmarks/results/live_eval_results.json, "
        "benchmarks/results/cold_start_result.json, and benchmarks/results/fixture_defect_verification.json. "
        "Output a candid, structured Markdown audit report covering:\n"
        "1. Skill clarity & portability\n"
        "2. Benchmark validity & potential biases (explicitly checking whether deterministic vs live evaluations are clearly separated)\n"
        "3. Live decision quality, E2E selection, false negatives, and skipped-test safety\n"
        "4. Cold-start findings\n"
        "5. Concrete issues/defects to fix before public release (numbered list, specific and actionable)."
    )
    for model in (preferred_model, fallback_model):
        cmd = [
            "agy",
            "-p",
            prompt,
            "--model",
            model,
            "--output-format",
            "stream-json",
            "--dangerously-skip-permissions",
            "--print-timeout",
            "240s",
        ]
        proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, timeout=260)
        if proc.returncode == 0:
            parsed = run_live_eval.parse_stream_json(proc.stdout)
            if parsed["final_response"].strip():
                header = f"<!-- Independent Audit executed by model: {model} -->\n\n"
                (REPO_ROOT / "benchmarks" / "results" / "independent_audit.md").write_text(
                    header + parsed["final_response"].strip() + "\n", encoding="utf-8"
                )
                return model, parsed["final_response"]
    raise RuntimeError("Both preferred and fallback audit models failed.")


def main() -> int:
    (REPO_ROOT / "benchmarks" / "results" / "raw-traces").mkdir(parents=True, exist_ok=True)
    cs = run_cold_start()
    print(f"[Cold-Start L12] {cs['verdict']} (skill={cs['skill_activated']}, e2e={cs['ran_e2e']}, caught={cs['caught_cross_layer_failure']}, ms={cs['wall_time_ms']})")
    model_used, _ = run_independent_audit()
    print(f"[Independent Audit] Completed using model: {model_used}")
    return 0 if cs["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
