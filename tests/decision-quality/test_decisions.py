import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "evaluation"))

import evaluate_results  # noqa: E402
import run_strategies  # noqa: E402
import validate_benchmarks  # noqa: E402


class TestDecisionQuality(unittest.TestCase):
    def test_benchmark_suite_valid(self):
        res = validate_benchmarks.validate_benchmarks(REPO_ROOT / "benchmarks", min_scenarios=24, min_holdout=4)
        self.assertTrue(res["ok"], res["errors"])

    def test_three_way_comparison_and_safety_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = run_strategies.main(
                [
                    "--scenarios",
                    str(REPO_ROOT / "benchmarks" / "scenarios"),
                    "--expected",
                    str(REPO_ROOT / "benchmarks" / "expected-decisions"),
                    "--out-dir",
                    tmp,
                ]
            )
            self.assertEqual(rc, 0)
            comp = json.loads((Path(tmp) / "three_way_comparison.json").read_text(encoding="utf-8"))
            by_name = {s["strategy_name"]: s for s in comp["strategies"]}

            broad = by_name["Broad Conventional"]["overall"]
            naive = by_name["Naive Minimal"]["overall"]
            tw = by_name["TestWise Risk-Based"]

            # Naive minimal must fail the safety gate
            self.assertEqual(naive["safety_gate"], "SAFETY_GATE_FAIL")
            self.assertLess(naive["critical_test_recall"], 1.0)

            # Broad passes safety gate but wastes executions on redundant tests
            self.assertEqual(broad["safety_gate"], "PASS")
            self.assertLess(broad["redundancy_avoidance"], 0.30)

            # TestWise passes safety gate on overall, core, and holdout with high efficiency
            self.assertEqual(tw["overall"]["safety_gate"], "PASS")
            self.assertEqual(tw["overall"]["critical_test_recall"], 1.0)
            self.assertGreaterEqual(tw["overall"]["redundancy_avoidance"], 0.90)
            self.assertGreaterEqual(tw["overall"]["decision_quality_score"], 90.0)
            self.assertEqual(tw["overall"]["failure_detection_rate"], 1.0)
            self.assertLess(tw["overall"]["total_executions"], broad["total_executions"])
            self.assertLess(tw["overall"]["total_runtime_ms"], broad["total_runtime_ms"])

            # Holdout split must also pass safety gate and score >= 90
            self.assertEqual(tw["holdout"]["safety_gate"], "PASS")
            self.assertGreaterEqual(tw["holdout"]["decision_quality_score"], 90.0)


if __name__ == "__main__":
    unittest.main()
