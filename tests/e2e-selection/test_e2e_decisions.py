import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "benchmarks" / "evaluation"))

import run_strategies  # noqa: E402


class TestE2ESelection(unittest.TestCase):
    def test_e2e_precision_recall_and_all_five_verdicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = run_strategies.main(["--out-dir", tmp])
            self.assertEqual(rc, 0)
            comp = json.loads((Path(tmp) / "three_way_comparison.json").read_text(encoding="utf-8"))
            by_name = {s["strategy_name"]: s["overall"] for s in comp["strategies"]}

            tw = by_name["TestWise Risk-Based"]
            broad = by_name["Broad Conventional"]
            naive = by_name["Naive Minimal"]

            self.assertGreaterEqual(tw["e2e_precision"], 0.90)
            self.assertEqual(tw["e2e_recall"], 1.0)
            self.assertGreater(tw["e2e_precision"], broad["e2e_precision"])
            self.assertGreater(tw["e2e_recall"], naive["e2e_recall"])

            pred_tw = json.loads((Path(tmp) / "pred_testwise_policy.json").read_text(encoding="utf-8"))
            by_sid = {d["scenario_id"]: d for d in pred_tw["decisions"]}
            self.assertEqual(by_sid["S19"]["e2e_decision"], "UNNECESSARY")
            self.assertEqual(by_sid["S05"]["e2e_decision"], "OPTIONAL")
            self.assertEqual(by_sid["S20"]["e2e_decision"], "REQUIRED")
            self.assertEqual(by_sid["S21"]["e2e_decision"], "ESCALATED")
            self.assertEqual(by_sid["S22"]["e2e_decision"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
