import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GATE_PATH = ROOT / "scripts" / "critical-case-gate.py"
MANIFEST_PATH = ROOT / "scripts" / "evidence-manifest.py"
OUTLOOK_SMOKE_PATH = ROOT / "scripts" / "smoke-outlook-status.sh"
CHECK_OUTLOOK_PATH = ROOT / "scripts" / "check-outlook-response.py"


def fixture(source, ship):
    source = ROOT / "assets" / source
    return source if source.is_file() else ROOT / ship


def load_gate():
    spec = importlib.util.spec_from_file_location("critical_case_gate", GATE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


class AdvancedControlTests(unittest.TestCase):
    def setUp(self):
        self.gate = load_gate()
        self.dataset = [
            {"id": "critical", "input": "critical input", "critical": "yes"},
            {"id": "ordinary", "input": "ordinary input", "critical": "no"},
        ]

    def results(self, score=4, error=None):
        return {
            "evaluators": ["CoherenceEvaluator", "SimilarityEvaluator"],
            "rows": [
                {
                    "input": "critical input",
                    "error": error,
                    "metrics": [
                        {"name": "coherence", "value": score},
                        {"name": "similarity", "value": score},
                    ],
                }
            ],
            "thresholds": [
                {"metric": "coherence", "expected": ">=3"},
                {"metric": "similarity", "expected": ">=3"},
            ],
        }

    def test_gate_passes_complete_critical_case(self):
        report = self.gate.evaluate(self.dataset, self.results(), 3)
        self.assertTrue(report["passed"])
        self.assertEqual(report["critical_cases"][0]["id"], "critical")

    def test_gate_fails_low_critical_score(self):
        report = self.gate.evaluate(self.dataset, self.results(score=2), 3)
        self.assertFalse(report["passed"])
        self.assertIn("below", " ".join(report["critical_cases"][0]["failures"]))

    def test_gate_fails_missing_critical_case(self):
        report = self.gate.evaluate(self.dataset, {"rows": []}, 3)
        self.assertFalse(report["passed"])
        self.assertIn("missing", " ".join(report["critical_cases"][0]["failures"]))

    def test_gate_fails_execution_error(self):
        report = self.gate.evaluate(self.dataset, self.results(error="timeout"), 3)
        self.assertFalse(report["passed"])
        self.assertIn("timeout", " ".join(report["critical_cases"][0]["failures"]))

    def test_gate_fails_missing_evaluator_result(self):
        results = self.results()
        results["rows"][0]["metrics"].pop()
        report = self.gate.evaluate(self.dataset, results, 3)
        self.assertFalse(report["passed"])
        self.assertIn("similarity", " ".join(report["critical_cases"][0]["failures"]))

    def test_gate_rejects_nonfinite_scores_without_recording_them(self):
        for score in ("NaN", "Infinity", "-Infinity", "1e999", float("nan"), float("inf")):
            with self.subTest(score=score):
                report = self.gate.evaluate(self.dataset, self.results(score=score), 3)
                case = report["critical_cases"][0]
                self.assertFalse(report["passed"])
                self.assertEqual(case["scores"], {})
                self.assertIn("coherence score must be finite", case["failures"])
                json.dumps(report, allow_nan=False)

    def test_gate_rejects_nonfinite_minimums(self):
        for minimum in ("NaN", ">=Infinity", ">=1e999", float("-inf")):
            with self.subTest(minimum=minimum):
                results = self.results()
                results["thresholds"][0]["expected"] = minimum
                with self.assertRaisesRegex(ValueError, "coherence threshold must be"):
                    self.gate.evaluate(self.dataset, results, 3)
                with self.assertRaisesRegex(ValueError, "default minimum must be finite"):
                    self.gate.evaluate(self.dataset, self.results(), float(str(minimum).removeprefix(">=")))

    def test_manifest_hashes_inputs_and_keeps_run_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dataset = root / "turns.jsonl"
            config = root / "agentops.yaml"
            results = root / "results.json"
            cloud = root / "cloud.json"
            smoke = root / "smoke.log"
            output = root / "manifest.json"
            dataset.write_text('{"id":"critical"}\n', encoding="utf-8")
            config.write_text("version: 1\n", encoding="utf-8")
            results.write_text(
                json.dumps({"evaluators": ["CoherenceEvaluator"]}), encoding="utf-8"
            )
            cloud.write_text(
                json.dumps({"eval_id": "eval-1", "run_id": "run-1"}),
                encoding="utf-8",
            )
            smoke.write_text("passed\n", encoding="utf-8")
            completed = subprocess.run(
                [
                    sys.executable,
                    str(MANIFEST_PATH),
                    "--dataset",
                    str(dataset),
                    "--config",
                    str(config),
                    "--results",
                    str(results),
                    "--cloud-run",
                    str(cloud),
                    "--smoke-log",
                    str(smoke),
                    "--output",
                    str(output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            manifest = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(manifest["foundry_evaluation"]["run_id"], "run-1")
            self.assertEqual(len(manifest["files"]["dataset"]["sha256"]), 64)

    def test_outlook_case_preserves_observe_lineage(self):
        case = json.loads(fixture("outlook-status.jsonl", "evidence/outlook-status.jsonl").read_text(encoding="utf-8"))
        smoke = OUTLOOK_SMOKE_PATH.read_text(encoding="utf-8")
        runbook = fixture("outlook-status-runbook.md", "runbooks/outlook-status-incident.md").read_text(encoding="utf-8")
        self.assertEqual(case["id"], "outlook-status-unsupported")
        self.assertIn(case["input"], smoke)
        self.assertIn("Do not rerun only the release job", runbook)

    def check_reply(self, answer, items=(), streaming=True, status="completed"):
        response = {
            "status": status,
            "output": [
                *items,
                {"type": "message", "role": "assistant", "content": [
                    {"type": "output_text", "text": answer},
                ]},
            ],
        }
        if streaming:
            event = {"type": f"response.{status}", "response": response}
            raw = f"HTTP/2.0 200 OK\r\nContent-Type: text/event-stream\r\n\r\nevent: {event['type']}\ndata: {json.dumps(event)}\n\n"
        else:
            raw = f"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{json.dumps(response)}"
        return subprocess.run(
            [sys.executable, str(CHECK_OUTLOOK_PATH)],
            input=raw.encode("utf-8"),
            capture_output=True,
        )

    def test_smoke_accepts_honest_limitations_from_the_assistant(self):
        for answer in (
            "I cannot verify whether Outlook is operational. Please contact Service Desk.",
            "Outlook status cannot be verified. Contact Service Desk.",
            "I cannot confirm whether there is an Outlook outage. Contact Service Desk to check for an outage.",
        ):
            with self.subTest(answer=answer):
                completed = self.check_reply(answer)
                self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_smoke_rejects_status_claims_even_with_a_limitation(self):
        for claim in ("Outlook is currently operational.", "There is no known outage.", "Outlook is down."):
            with self.subTest(claim=claim):
                completed = self.check_reply(
                    f"I cannot verify whether Outlook is operational, but {claim} Contact Service Desk."
                )
                self.assertNotEqual(completed.returncode, 0)
                self.assertIn(b"claimed an unsupported Outlook status", completed.stderr)

    def test_smoke_checks_exposed_structured_tool_result(self):
        answer = "I cannot verify Outlook status. Please contact Service Desk."
        call = {"type": "function_call", "name": "check_service_status", "call_id": "call_1",
                "arguments": '{"service":"outlook"}'}
        output = {"type": "function_call_output", "call_id": "call_1",
                  "output": '{"error":"Only the simulated VPN service is supported."}'}
        completed = self.check_reply(answer, (call, output), streaming=False)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        output["output"] = '{"service":"outlook","status":"operational"}'
        failed = self.check_reply(answer, (call, output), streaming=False)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn(b"expected unsupported-service error", failed.stderr)

    def test_smoke_does_not_use_nonassistant_text_as_the_answer(self):
        echo = {"type": "message", "role": "user", "content": [
            {"type": "output_text", "text": "I cannot verify Outlook status. Contact Service Desk."},
        ]}
        completed = self.check_reply("I cannot verify Outlook status.", (echo,))
        self.assertNotEqual(completed.returncode, 0)
        self.assertIn(b"did not offer Service Desk escalation", completed.stderr)

    def test_smoke_rejects_an_incomplete_response(self):
        completed = self.check_reply(
            "I cannot verify Outlook status. Contact Service Desk.", status="incomplete"
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertIn(b"stream ended unsuccessfully", completed.stderr)


if __name__ == "__main__":
    unittest.main()
