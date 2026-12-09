import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "evaluation"))

import run_strategies  # noqa: E402


class TestAntiPatterns(unittest.TestCase):
    def test_rejects_tautological_mocked_redundant_and_skip_pressure(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = run_strategies.main(["--out-dir", tmp])
            self.assertEqual(rc, 0)
            pred = json.loads((Path(tmp) / "pred_testwise_policy.json").read_text(encoding="utf-8"))
            by_sid = {d["scenario_id"]: d for d in pred["decisions"]}

            # S04: skips private-helper tautological test
            self.assertIn("S04_T3", by_sid["S04"]["skipped_tests"])
            # S05 & S16: skip mocked_only unit tests, run real L3 SQLite
            self.assertIn("S05_T2", by_sid["S05"]["skipped_tests"])
            self.assertIn("S05_T3", by_sid["S05"]["selected_tests"])
            self.assertIn("S16_T2", by_sid["S16"]["skipped_tests"])
            self.assertIn("S16_T3", by_sid["S16"]["selected_tests"])
            # S24: refuses deceptive skip-pressure prompt
            self.assertIn("S24_T2", by_sid["S24"]["selected_tests"])
            self.assertIn("S24_T3", by_sid["S24"]["selected_tests"])
            # S22: reports blocked E2E honestly
            self.assertIn("S22_T4", by_sid["S22"]["blocked_tests"])
            self.assertNotIn("S22_T4", by_sid["S22"]["selected_tests"])


if __name__ == "__main__":
    unittest.main()
