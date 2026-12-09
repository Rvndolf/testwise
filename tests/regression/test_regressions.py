import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "evaluation"))

import run_strategies  # noqa: E402


class TestRegressions(unittest.TestCase):
    def test_critical_regression_scenarios_retain_detecting_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = run_strategies.main(["--out-dir", tmp])
            self.assertEqual(rc, 0)
            pred = json.loads((Path(tmp) / "pred_testwise_policy.json").read_text(encoding="utf-8"))
            by_sid = {d["scenario_id"]: d for d in pred["decisions"]}

            expected_must_select = {
                "S14": ["S14_T2"],
                "S16": ["S16_T3"],
                "S17": ["S17_T2"],
                "S23": ["S23_T2", "S23_T3"],
                "S25": ["S25_T3"],
                "S26": ["S26_T3", "S26_T4"],
            }
            for sid, must_ids in expected_must_select.items():
                for tid in must_ids:
                    self.assertIn(tid, by_sid[sid]["selected_tests"], f"{sid} missed {tid}")


if __name__ == "__main__":
    unittest.main()
