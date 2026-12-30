import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMPARE_PATH = ROOT / "scripts" / "holdout-compare.py"
HOLDOUT_PATH = ROOT / "assets" / "release-holdout.jsonl"
OUTLOOK_CASE_PATH = ROOT / "assets" / "outlook-status.jsonl"
SHIP_DATASET_PATH = ROOT.parent / "02-ship" / "class-repo" / "turns.jsonl"
PROJECT = "https://example.services.ai.azure.com/api/projects/workshop"
CURRENT = f"{PROJECT}/agents/helpdesk-alias/versions/3"
CANDIDATE = f"{PROJECT}/agents/helpdesk-alias/versions/4"


def load_compare():
    spec = importlib.util.spec_from_file_location("holdout_compare", COMPARE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class ReleaseHoldoutTests(unittest.TestCase):
    def setUp(self):
        self.compare = load_compare()
        self.holdout = [{"id": "h1", "input": "holdout input"}]
        self.regression = [{"id": "outlook-status-unsupported", "input": "outlook input"}]

    def results(self, target, score):
        return {
            "target": {"raw": target},
            "evaluators": ["CoherenceEvaluator", "SimilarityEvaluator"],
            "rows": [
                {
                    "input": "holdout input",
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

    def run_compare(self, current_score, candidate_score, holdout=None,
                    candidate_agent=CANDIDATE, candidate_target=CANDIDATE):
        return self.compare.compare(
            holdout or self.holdout,
            self.regression,
            self.results(CURRENT, current_score),
            self.results(candidate_target, candidate_score),
            CURRENT,
            candidate_agent,
            1.0,
        )

    def test_shipped_holdout_is_independent_of_regression_cases(self):
        holdout = read_jsonl(HOLDOUT_PATH)
        used = read_jsonl(OUTLOOK_CASE_PATH) + read_jsonl(SHIP_DATASET_PATH)
        self.assertGreaterEqual(len(holdout), 3)
        self.assertFalse({row["id"] for row in holdout} & {row["id"] for row in used})
        self.assertFalse({row["input"] for row in holdout} & {row["input"] for row in used})

    def test_passes_when_candidate_holds_holdout_quality(self):
        report = self.run_compare(4, 4)
        self.assertTrue(report["passed"], report)

    def test_fails_on_drop_even_above_minimum(self):
        report = self.run_compare(5, 3)
        self.assertFalse(report["passed"])
        self.assertIn("dropped", " ".join(report["cases"][0]["failures"]))

    def test_fails_below_minimum_without_baseline_drop(self):
        report = self.run_compare(2, 2)
        self.assertFalse(report["passed"])
        self.assertIn("below", " ".join(report["cases"][0]["failures"]))

    def test_fails_when_holdout_reuses_the_guiding_case(self):
        holdout = [{"id": "outlook-status-unsupported", "input": "holdout input"}]
        report = self.run_compare(4, 4, holdout=holdout)
        self.assertFalse(report["passed"])
        self.assertIn("reuses", " ".join(report["setup_failures"]))

    def test_fails_when_versions_are_not_exact_and_distinct(self):
        report = self.run_compare(4, 4, candidate_agent=CURRENT, candidate_target=CURRENT)
        self.assertFalse(report["passed"])
        report = self.run_compare(4, 4, candidate_target=CURRENT)
        self.assertIn("different target", " ".join(report["setup_failures"]))

    def test_holdout_comparison_precedes_approval(self):
        lab = (ROOT / "lab.md").read_text(encoding="utf-8")
        start = lab.index("## 4. Record the last good release")
        end = lab.index("## 5. Prove that the gates stop the incident", start)
        release = lab[start:end]
        comparison = release.index(r'\scripts\holdout-compare.py')
        self.assertLess(comparison, release.index("send the run link to the instructor"))
        self.assertIn("--current-agent $CurrentAgent", release)
        self.assertIn("--candidate-agent $CandidateAgent", release)
        runbook = (ROOT / "assets" / "outlook-status-runbook.md").read_text(encoding="utf-8")
        self.assertIn("Release holdout comparison", runbook)

    @unittest.skipUnless(shutil.which("pwsh"), "Documented Windows setup needs PowerShell")
    def test_documented_holdout_setup_retains_the_candidate_project(self):
        lab = (ROOT / "lab.md").read_text(encoding="utf-8")
        section = lab.split("#### Compare the versions on a holdout", 1)[1]
        setup = section.split("```powershell\n", 1)[1].split("```", 1)[0]
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            cli = work / ".venv" / "Scripts"
            cli.mkdir(parents=True)
            for name in ("agentops.exe", "python.exe", "Activate.ps1"):
                (cli / name).touch()
            (work / "labs" / "advanced").mkdir(parents=True)
            (work / "results.json").write_text(json.dumps({"target": {"raw": CANDIDATE}}))
            (work / "manifest.json").write_text(json.dumps({
                "released": {"service": "helpdesk-alias", "version": "3"},
            }))
            command = f"""
$ErrorActionPreference = 'Stop'
$AdvancedRoot = Join-Path $PWD.Path 'labs/advanced'
function Read-Host {{
    param($Prompt)
    switch -Wildcard ($Prompt) {{
        '*results.json*' {{ 'results.json' }}
        '*release-manifest.json*' {{ 'manifest.json' }}
        default {{ 'agentops-eval' }}
    }}
}}
{setup}
if ($Project -cne '{PROJECT}' -or $CurrentAgent -cne '{CURRENT}' -or $CandidateAgent -cne '{CANDIDATE}') {{
    throw 'Holdout targets or project were resolved incorrectly.'
}}
"""
            result = subprocess.run(
                ["pwsh", "-NoProfile", "-Command", command], cwd=work,
                capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_candidate_trace_review_is_required_before_approval(self):
        lab = (ROOT / "lab.md").read_text(encoding="utf-8")
        start = lab.index("## 4. Record the last good release")
        end = lab.index("## 5. Prove that the gates stop the incident", start)
        release = lab[start:end]
        review = release.index("Open `cloud_evaluation.json`")
        approval = release.index("send the run link to the instructor", review)
        trace_review = release[review:approval]
        self.assertIn("Response ID", trace_review)
        self.assertIn("Trace ID", trace_review)
        self.assertIn("execute_tool check_service_status", trace_review)
        self.assertIn('service="outlook"', trace_review)
        self.assertIn("do not approve", trace_review)
        recovery_start = lab.index("## 6. Recover and test the released agent")
        recovery_end = lab.index("## 7. Compare release windows and close the runbook")
        recovery = lab[recovery_start:recovery_end]
        self.assertIn("Candidate trace", recovery)
        self.assertIn("only after criteria 1 through 4 pass, send the run link", " ".join(recovery.split()))
        runbook = (ROOT / "assets" / "outlook-status-runbook.md").read_text(encoding="utf-8")
        self.assertIn("Pre-approval tool-action review", runbook)
        self.assertIn("Evaluator scores and answer text do not", runbook)
        self.assertIn("Candidate Response ID", runbook)
        self.assertIn("Trace reviewer, review time and decision", runbook)


if __name__ == "__main__":
    unittest.main()
