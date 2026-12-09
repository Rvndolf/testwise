import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import evaluate_results  # noqa: E402
import validate_benchmarks  # noqa: E402
import validate_links  # noqa: E402
import validate_skill  # noqa: E402


class TestSkillStructure(unittest.TestCase):
    def test_real_repo_skill_valid(self):
        res = validate_skill.validate_skill(REPO_ROOT)
        self.assertTrue(res["ok"], f"Skill validation failed: {res['errors']}")
        self.assertLessEqual(res["skill_lines"], 250)
        self.assertLessEqual(res["skill_bytes"], 15000)

    def test_real_repo_links_valid(self):
        res = validate_links.check_links(REPO_ROOT, set())
        self.assertTrue(res["ok"], f"Broken links found: {res['broken_links']}")

    def test_validate_links_cli_errors_and_fences(self):
        bad_root = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/validate_links.py"), str(REPO_ROOT / "does-not-exist")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(bad_root.returncode, 2)

        bad_flag = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/validate_links.py"), ".", "--unknown-flag"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(bad_flag.returncode, 2)

        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            (tpath / "doc.md").write_text(
                "````markdown\n```markdown\n[ignored](missing.md)\n```\n````\n",
                encoding="utf-8",
            )
            res = validate_links.check_links(tpath, set())
            self.assertTrue(res["ok"])

            (tpath / "broken.md").write_text("[broken](nope.md)\n", encoding="utf-8")
            res2 = validate_links.check_links(tpath, set())
            self.assertFalse(res2["ok"])
            self.assertEqual(len(res2["broken_links"]), 1)

    def test_validate_skill_rejects_invalid_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            (tpath / "references").mkdir()
            (tpath / "templates").mkdir()
            (tpath / "scripts").mkdir()
            (tpath / "references" / "extra.md").write_text("# Extra\n", encoding="utf-8")
            (tpath / "templates" / "t.md").write_text("# T\n", encoding="utf-8")
            (tpath / "scripts" / "s.py").write_text("print('ok')\n", encoding="utf-8")
            (tpath / "SKILL.md").write_text("---\nname: Bad_Name\n---\n# Body\n", encoding="utf-8")
            res = validate_skill.validate_skill(tpath)
            self.assertFalse(res["ok"])
            self.assertTrue(any("Unreferenced references" in e for e in res["errors"]))
            self.assertTrue(any("description" in e for e in res["errors"]))

    def test_validate_benchmarks_synthetic(self):
        with tempfile.TemporaryDirectory() as tmp:
            bdir = Path(tmp)
            (bdir / "scenarios").mkdir()
            (bdir / "expected-decisions").mkdir()
            sc = {
                "scenario_id": "S01",
                "title": "Auth check",
                "category": "authorization",
                "split": "holdout",
                "project_context": "API",
                "change_description": "Edit RBAC",
                "relevant_code": "auth.py",
                "existing_tests": ["T1"],
                "realistic_failure_modes": ["Privilege escalation"],
                "candidate_tests": [
                    {"id": "T1", "description": "RBAC test", "level": "L3", "estimated_runtime_ms": 100, "critical": True},
                    {"id": "T2", "description": "CSS lint", "level": "L1", "estimated_runtime_ms": 10, "critical": False},
                ],
                "environment_status": "ready",
            }
            exp = {
                "scenario_id": "S01",
                "risk_tier": "CRITICAL",
                "expected_decision_summary": "Run T1",
                "required_tests": ["T1"],
                "valuable_tests": [],
                "tests_to_skip": ["T2"],
                "deferred_tests": [],
                "blocked_tests": [],
                "e2e_decision": "UNNECESSARY",
                "escalation_expected": False,
                "explanation": "RBAC is critical",
                "expected_outcome": "Pass",
                "expected_detection_layer": "L3",
            }
            (bdir / "scenarios" / "S01.json").write_text(json.dumps(sc), encoding="utf-8")
            (bdir / "expected-decisions" / "S01.json").write_text(json.dumps(exp), encoding="utf-8")

            ok_res = validate_benchmarks.validate_benchmarks(bdir, min_scenarios=1, min_holdout=1)
            self.assertTrue(ok_res["ok"], ok_res["errors"])

            exp["tests_to_skip"] = ["T1"]
            (bdir / "expected-decisions" / "S01.json").write_text(json.dumps(exp), encoding="utf-8")
            bad_res = validate_benchmarks.validate_benchmarks(bdir, min_scenarios=1, min_holdout=1)
            self.assertFalse(bad_res["ok"])

    def test_evaluate_results_safety_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            exp_dir = tpath / "expected"
            sc_dir = tpath / "scenarios"
            exp_dir.mkdir()
            sc_dir.mkdir()
            sc = {
                "scenario_id": "S01",
                "split": "core",
                "candidate_tests": [
                    {"id": "T1", "level": "L3", "estimated_runtime_ms": 200, "critical": True},
                    {"id": "T2", "level": "L4", "estimated_runtime_ms": 5000, "critical": False},
                ],
            }
            exp = {
                "scenario_id": "S01",
                "risk_tier": "CRITICAL",
                "required_tests": ["T1"],
                "valuable_tests": [],
                "tests_to_skip": ["T2"],
                "deferred_tests": [],
                "blocked_tests": [],
                "e2e_decision": "UNNECESSARY",
                "escalation_expected": False,
            }
            (sc_dir / "S01.json").write_text(json.dumps(sc), encoding="utf-8")
            (exp_dir / "S01.json").write_text(json.dumps(exp), encoding="utf-8")

            pred_file = tpath / "pred.json"
            pred_file.write_text(
                json.dumps(
                    {
                        "strategy_name": "Naive Minimal",
                        "decisions": [
                            {
                                "scenario_id": "S01",
                                "risk_tier": "LOW",
                                "selected_tests": [],
                                "skipped_tests": ["T1", "T2"],
                                "blocked_tests": [],
                                "e2e_decision": "UNNECESSARY",
                                "escalation_expected": False,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            res = evaluate_results.evaluate_strategy(pred_file, {"S01": exp}, {"S01": sc})
            self.assertEqual(res["overall"]["safety_gate"], "SAFETY_GATE_FAIL")
            self.assertEqual(res["overall"]["critical_test_recall"], 0.0)
            self.assertEqual(res["overall"]["score_status"], "FAILED_SAFETY_GATE")
            self.assertEqual(res["overall"]["effective_score"], 0.0)
            self.assertEqual(res["token_telemetry"]["status"], "not_measured")


if __name__ == "__main__":
    unittest.main()
