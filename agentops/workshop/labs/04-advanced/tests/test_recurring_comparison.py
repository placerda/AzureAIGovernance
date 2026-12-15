import copy
import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts" / "compare-evaluation-windows.py"
WINDOWS_PATH = ROOT / "assets" / "recurring-evaluation-windows.json"


def load_script():
    spec = importlib.util.spec_from_file_location("compare_evaluation_windows", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


class RecurringComparisonTests(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        self.data = json.loads(WINDOWS_PATH.read_text(encoding="utf-8"))
        self.scenarios = {s["id"]: s for s in self.data["scenarios"]}

    def decide(self, scenario):
        return self.script.compare(self.data["policy"], scenario["baseline"], scenario["candidate"])

    def test_synthetic_scenarios_match_lab_expected_decisions(self):
        expected = {
            "A-steady": "no-action",
            "B-drop": "investigate",
            "C-low-volume": "insufficient-volume",
            "D-changed-judge": "not-comparable",
            "E-scorer-errors": "repair-evaluation",
        }
        actual = {key: self.decide(value)["decision"] for key, value in self.scenarios.items()}
        self.assertEqual(actual, expected)
        lab = (ROOT / "lab.md").read_text(encoding="utf-8")
        action = lab[lab.index("## 7. Compare release windows and close the runbook"):]
        expected_result = " ".join(action[action.index("**Expected result:** A is"):].split()[:20])
        for key, decision in expected.items():
            self.assertIn(f"{key[0]} is `{decision}`", expected_result)
        self.assertTrue(self.data["provenance"].startswith("SYNTHETIC"))

    def test_overlapping_or_same_version_windows_are_not_comparable(self):
        scenario = copy.deepcopy(self.scenarios["A-steady"])
        scenario["candidate"]["start_utc"] = "2026-11-05T00:00:00Z"
        scenario["candidate"]["end_utc"] = "2026-11-12T00:00:00Z"
        scenario["candidate"]["agent_version"] = "last-good"
        result = self.decide(scenario)
        self.assertEqual(result["decision"], "not-comparable")
        self.assertIn("windows overlap", result["reasons"])

    def test_unequal_window_length_is_not_comparable(self):
        scenario = copy.deepcopy(self.scenarios["B-drop"])
        scenario["candidate"]["end_utc"] = "2026-11-17T00:00:00Z"
        result = self.decide(scenario)
        self.assertEqual(result["decision"], "not-comparable")
        self.assertIn("window_hours", " ".join(result["reasons"]))


if __name__ == "__main__":
    unittest.main()
