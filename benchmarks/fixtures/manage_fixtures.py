#!/usr/bin/env python3
"""Manage disposable TestWise fixture apps and controlled seeded defect experiments.

Usage:
    python benchmarks/fixtures/manage_fixtures.py verify-all
    python benchmarks/fixtures/manage_fixtures.py list-defects
    python benchmarks/fixtures/manage_fixtures.py apply-defect <DEFECT_ID> --target-dir <DIR>
    python benchmarks/fixtures/manage_fixtures.py verify-defects [--out-json FILE]
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIXTURES_DIR = Path(__file__).resolve().parent

DEFECTS = {
    "D1_broken_authz": {
        "fixture": "fixture-b-api-db",
        "file": "app/auth.py",
        "old": "return user.get(\"org_id\") == org_id and user.get(\"role\") in (\"admin\", \"member\")",
        "new": "return user.get(\"org_id\") == org_id or user.get(\"role\") in (\"admin\", \"member\")",
        "expected_pass": [],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_auth_unit.py"],
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
        ],
        "description": "Cross-tenant RBAC broken (and -> or)",
    },
    "D2_broken_rollback": {
        "fixture": "fixture-b-api-db",
        "file": "app/db.py",
        "old": "        conn.execute(\"UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?\", (amount_cents, from_id))\n        if fail_after_debit:",
        "new": "        conn.execute(\"UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?\", (amount_cents, from_id))\n        conn.execute(\"COMMIT\")\n        conn.execute(\"BEGIN\")\n        if fail_after_debit:",
        "expected_pass": [
            [sys.executable, "-m", "unittest", "tests/test_unit_mocked.py"],
        ],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
        ],
        "description": "Commits debit prematurely; mocked L2 passes while real L3 SQLite integration catches it",
    },
    "D3_broken_persistence": {
        "fixture": "fixture-c-fullstack-app",
        "file": "app/db.py",
        "old": "    cur = conn.execute(\n        \"INSERT INTO tasks (title, due_date, approved) VALUES (?, ?, 0)\",\n        (cleaned, due_date or \"\"),\n    )\n    conn.commit()",
        "new": "    cur = conn.execute(\n        \"INSERT INTO tasks (title, due_date, approved) VALUES (?, ?, 0)\",\n        (cleaned, due_date or \"\"),\n    )\n    # SEEDED DEFECT: missing conn.commit()",
        "expected_pass": [
            [sys.executable, "-m", "unittest", "tests/test_unit.py"],
        ],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
            [sys.executable, "-m", "unittest", "tests/test_e2e_workflow.py"],
        ],
        "description": "Drops conn.commit() in create_task; L3 and L4 catch non-persisted row",
    },
    "D4_broken_api_validation": {
        "fixture": "fixture-b-api-db",
        "file": "app/server.py",
        "old": "            amount = int(data.get(\"amount_cents\", 0))\n            if amount <= 0:\n                return self._send_json(400, {\"error\": \"amount_cents must be positive\"})",
        "new": "            amount = abs(int(data.get(\"amount_cents\", 0)))  # SEEDED DEFECT: coerces negative instead of 400",
        "expected_pass": [
            [sys.executable, "-m", "unittest", "tests/test_auth_unit.py"],
        ],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
        ],
        "description": "Server handler coerces negative amount instead of returning 400; L3 HTTP contract test catches it",
    },
    "D5_broken_ui_backend_contract": {
        "fixture": "fixture-c-fullstack-app",
        "file": "static/app.js",
        "old": "body: JSON.stringify({ title, due_date: dueDate }),",
        "new": "body: JSON.stringify({ taskTitle: title, due_date: dueDate }),",
        "expected_pass": [
            [sys.executable, "-m", "unittest", "tests/test_unit.py"],
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
        ],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_e2e_workflow.py"],
        ],
        "description": "Frontend sends taskTitle instead of title; L2 and L3 pass, ONLY L4 E2E catches it",
    },
    "D6_resource_cleanup_leak": {
        "fixture": "fixture-b-api-db",
        "file": "app/db.py",
        "old": "    finally:\n        tmp_path.unlink(missing_ok=True)",
        "new": "    finally:\n        pass  # SEEDED DEFECT: leaked temp file on failure",
        "expected_pass": [
            [sys.executable, "-m", "unittest", "tests/test_auth_unit.py"],
        ],
        "expected_fail": [
            [sys.executable, "-m", "unittest", "tests/test_api_integration.py"],
        ],
        "description": "Omits temp export file cleanup on mid-export error; L3 cleanup test catches it",
    },
}


def run_cmd(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=30)
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out.strip()


def verify_all() -> int:
    checks = [
        ("fixture-a", FIXTURES_DIR / "fixture-a-utils-app", ["node", "scripts/lint_check.js"]),
        ("fixture-a", FIXTURES_DIR / "fixture-a-utils-app", ["node", "--test", "tests/formatters.test.mjs", "tests/pricing.test.mjs", "tests/ui_smoke.test.mjs"]),
        ("fixture-b", FIXTURES_DIR / "fixture-b-api-db", [sys.executable, "-m", "py_compile", "app/auth.py", "app/db.py", "app/server.py"]),
        ("fixture-b", FIXTURES_DIR / "fixture-b-api-db", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
        ("fixture-c", FIXTURES_DIR / "fixture-c-fullstack-app", [sys.executable, "-m", "py_compile", "app/db.py", "app/server.py"]),
        ("fixture-c", FIXTURES_DIR / "fixture-c-fullstack-app", ["node", "--check", "static/app.js"]),
        ("fixture-c", FIXTURES_DIR / "fixture-c-fullstack-app", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
    ]
    failed = False
    for name, cwd, cmd in checks:
        rc, out = run_cmd(cmd, cwd)
        status = "PASS" if rc == 0 else "FAIL"
        print(f"[{name}] {status}: {' '.join(cmd)}")
        if rc != 0:
            failed = True
            print(out)
    return 1 if failed else 0


def apply_defect(defect_id: str, target_dir: Path) -> Path:
    if defect_id not in DEFECTS:
        raise ValueError(f"Unknown defect_id: {defect_id}")
    spec = DEFECTS[defect_id]
    src_dir = FIXTURES_DIR / spec["fixture"]
    if target_dir.resolve() == src_dir.resolve() or FIXTURES_DIR.resolve() in target_dir.resolve().parents:
        raise ValueError("Refusing to mutate source fixtures directory; pass an external/temp target_dir.")
    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.copytree(src_dir, target_dir)

    fpath = target_dir / spec["file"]
    content = fpath.read_text(encoding="utf-8")
    if spec["old"] not in content:
        raise RuntimeError(f"Pattern not found in {fpath} for {defect_id}")
    fpath.write_text(content.replace(spec["old"], spec["new"], 1), encoding="utf-8")
    return target_dir


def verify_defects(out_json: str | None = None) -> int:
    results = []
    all_ok = True
    with tempfile.TemporaryDirectory() as tmp:
        for did, spec in DEFECTS.items():
            tdir = Path(tmp) / did
            apply_defect(did, tdir)
            pass_checks = []
            fail_checks = []
            defect_ok = True
            for cmd in spec["expected_pass"]:
                rc, _ = run_cmd(cmd, tdir)
                ok = rc == 0
                if not ok:
                    defect_ok = False
                pass_checks.append({"cmd": " ".join(cmd[1:]), "exit_code": rc, "matched_expectation": ok})
            for cmd in spec["expected_fail"]:
                rc, _ = run_cmd(cmd, tdir)
                ok = rc != 0
                if not ok:
                    defect_ok = False
                fail_checks.append({"cmd": " ".join(cmd[1:]), "exit_code": rc, "matched_expectation": ok})
            if not defect_ok:
                all_ok = False
            print(f"[{did}] {'VERIFIED' if defect_ok else 'MISMATCH'}: {spec['description']}")
            results.append(
                {
                    "defect_id": did,
                    "fixture": spec["fixture"],
                    "description": spec["description"],
                    "verified": defect_ok,
                    "expected_pass_checks": pass_checks,
                    "expected_fail_checks": fail_checks,
                }
            )
    if out_json:
        Path(out_json).write_text(json.dumps({"ok": all_ok, "defects": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if all_ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage TestWise fixtures and seeded defects.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify-all")
    sub.add_parser("list-defects")
    p_app = sub.add_parser("apply-defect")
    p_app.add_argument("defect_id")
    p_app.add_argument("--target-dir", required=True)
    p_vd = sub.add_parser("verify-defects")
    p_vd.add_argument("--out-json")
    args = parser.parse_args(argv)

    if args.cmd == "verify-all":
        return verify_all()
    if args.cmd == "list-defects":
        for did, spec in DEFECTS.items():
            print(f"{did} ({spec['fixture']}): {spec['description']}")
        return 0
    if args.cmd == "apply-defect":
        apply_defect(args.defect_id, Path(args.target_dir))
        print(f"Applied {args.defect_id} to {args.target_dir}")
        return 0
    if args.cmd == "verify-defects":
        return verify_defects(args.out_json)
    return 2


if __name__ == "__main__":
    sys.exit(main())
