import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LAB = (ROOT / "lab.md").read_text(encoding="utf-8")
INSTRUCTOR = (
    ROOT.parent.parent / "instructor-guide" / "observe-operate.md"
).read_text(encoding="utf-8")
AGENT_INSTRUCTIONS = (
    ROOT.parent / "shared" / "helpdesk-agent" / "instructions.md"
).read_text(encoding="utf-8")
PREWORK = (
    ROOT.parent.parent / "pre-work" / "README.md"
).read_text(encoding="utf-8")


class ObserveLabContractTests(unittest.TestCase):
    def test_invocation_pins_and_proves_the_released_version(self):
        invoke = (ROOT / "scripts" / "Invoke-OutlookComplaint.ps1").read_text(encoding="utf-8")
        self.assertIn("--agent-endpoint $AgentEndpoint", invoke)
        self.assertIn("--version $AgentVersion", invoke)
        self.assertIn("--output raw", invoke)
        self.assertIn("agent-version", invoke)
        self.assertNotRegex(invoke, r"\$Raw(?:Text|Response)\s*\|\s*(?:Set-Content|Out-File)")
        self.assertIn("release-manifest.json", LAB)
        self.assertIn("azd ext install azure.ai.agents", PREWORK)
        self.assertIn("azd config set auth.useAzCliAuth true", PREWORK)

    @unittest.skipUnless(shutil.which("pwsh"), "Documented Windows setup needs PowerShell")
    def test_invocation_does_not_expose_raw_response_in_success_or_failure(self):
        script = ROOT / "scripts" / "Invoke-OutlookComplaint.ps1"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            for exit_code in (0, 1):
                with self.subTest(exit_code=exit_code):
                    command = f"""
$Evidence = (Get-Location).Path
$Endpoint = 'https://fixture.invalid/api/projects/example'
$Agent = 'helpdesk-fixture'
$AgentVersion = '7'
function azd {{
    $global:LASTEXITCODE = {exit_code}
    'agent-version: 7'
    '{{"id":"resp_fixture","output":"RAW_PAYLOAD_SENTINEL"}}'
}}
& '{script}'
"""
                    result = subprocess.run(
                        ["pwsh", "-NoProfile", "-Command", command], cwd=path,
                        capture_output=True, text=True, encoding="utf-8", timeout=30,
                    )
                    self.assertEqual(result.returncode == 0, exit_code == 0, result.stderr)
                    if exit_code:
                        self.assertIn("Invocation failed (azd exit code 1)", result.stderr)
                    self.assertNotIn("RAW_PAYLOAD_SENTINEL", result.stdout + result.stderr)
                    self.assertEqual([file.name for file in path.iterdir()], ["observe-evidence.md"])
                    evidence = (path / "observe-evidence.md").read_text(encoding="utf-8")
                    self.assertNotIn("RAW_PAYLOAD_SENTINEL", evidence)
                    self.assertEqual(evidence.count("Response ID: resp_fixture"), 1)

    def test_deterministic_complaint_is_in_agent_contract(self):
        self.assertIn("check_service_status exactly once", AGENT_INSTRUCTIONS)
        self.assertIn('service="outlook"', LAB)
        self.assertIn("Only the simulated VPN service is supported.", LAB)

    def test_actions_use_complete_ste_structure(self):
        actions = re.findall(
            r"^### Action \d+:[^\n]+\n(.*?)(?=^### Action \d+:|^## |\Z)",
            LAB,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertGreaterEqual(len(actions), 10)
        required = (
            "- **Purpose:**",
            "- **Navigation:**",
            "- **Result:**",
            "- **If it fails:**",
            "- **Save:**",
            "- **Time:**",
        )
        complete = sum(all(field in action for field in required) for action in actions)
        self.assertGreaterEqual(complete / len(actions), 0.8)

    def test_query_is_structured_and_version_scoped(self):
        queries = ROOT / "queries"
        discovery, scoped, alert = (
            (queries / file).read_text(encoding="utf-8")
            for file in ("trace-details.kql", "tool-errors.kql", "tool-error-alert.kql")
        )
        for query in (discovery, scoped, alert):
            self.assertRegex(query, r"(?m)^genAIContent$")
            self.assertNotIn("AppGenAIContent", query)
            self.assertNotIn("TimeGenerated", query)
        self.assertIn("operation_Id == SelectedTraceId", discovery)
        self.assertIn("parse_json(toolCallResult)", scoped)
        self.assertIn("agentName == SelectedAgent and VersionAttr == SelectedVersion", scoped)
        self.assertIn("agentName == SelectedAgent and VersionAttr == SelectedVersion", alert)
        self.assertIn("ago(5m)", alert)
        self.assertIn("| project timestamp, operation_Id, id, agentName, VersionAttr", alert)
        self.assertIn("Privileged Monitoring Data Reader", LAB)
        self.assertNotIn('tostring(customDimensions) has "error"', LAB)

    def test_response_trace_and_alert_outcome_are_exact(self):
        self.assertIn("Response ID", LAB)
        self.assertIn("Trace ID", LAB)
        self.assertIn("correlated identifiers, not the same value", LAB)
        self.assertIn("monitor condition\n  **Fired**", LAB)
        self.assertIn("does not save the raw response", LAB)
        self.assertIn("**Traces** in the left navigation, under **Observe**", LAB)

    def test_artifacts_retention_case_and_follow_ons_exist(self):
        for text in (
            "tool-errors.kql",
            "response-notes.md",
            "Keep your work",
            '"id":"outlook-status-unsupported"',
            "approved status-provider integration",
        ):
            self.assertIn(text, LAB)

    def test_future_evaluation_is_handoff_until_advanced_gate(self):
        self.assertIn("not yet a dataset row, evaluation result or gate", LAB)
        self.assertIn("[Advanced lab, actions 2-3]", LAB)
        deck_path = (
            ROOT.parent.parent
            / "decks"
            / "observe-operate"
            / "agentops-observe-operate-workshop.pptx"
        )
        with zipfile.ZipFile(deck_path) as deck:
            notes_root = ET.fromstring(
                deck.read("ppt/notesSlides/notesSlide15.xml")
            )
        notes = " ".join(
            node.text or ""
            for node in notes_root.findall(
                ".//{http://schemas.openxmlformats.org/drawingml/2006/main}t"
            )
        )
        self.assertIn("In this core lab", notes)
        self.assertIn("We do not add it to the shared dataset", notes)
        self.assertIn("optional Advanced lab shows the later steps", notes)
        self.assertNotIn("The gate prevents recurrence", notes)

    def test_trace_data_decision_precedes_any_copy(self):
        decision = LAB.index("### Action 6: Decide what may leave the trace")
        self.assertLess(LAB.index("### Action 5:"), decision)
        self.assertLess(decision, LAB.index("### Action 7:"))
        self.assertIn("Do not export or capture the row yet.", LAB)
        self.assertNotIn("Export the matching row", LAB)
        for text in ("Trace data decision", "does not protect copies", "Foundry dataset"):
            self.assertIn(text, LAB)

    def test_native_dashboard_precedes_supporting_cli(self):
        dashboard = LAB.index("## 3. Start with the native dashboard")
        cli = LAB.index("## 8. Run the health check")
        self.assertLess(dashboard, cli)
        self.assertIn("Lead with the native", INSTRUCTOR)


if __name__ == "__main__":
    unittest.main()
