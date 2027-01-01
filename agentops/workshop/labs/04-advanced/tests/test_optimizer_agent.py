import ast
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "optimizer" / "agent"
SHARED = ROOT.parent / "shared" / "helpdesk-agent"
EVALUATE_TURNS = ROOT.parent / "01-evaluate" / "assets" / "turns.jsonl"


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def as_eval_rows(rows):
    return [{"id": row["id"], "query": row["input"], "ground_truth": row["expected"]} for row in rows]


class OptimizerAgentTests(unittest.TestCase):
    def test_agent_copy_matches_shared_agent(self):
        for name in ("tools.py", "knowledge.json"):
            self.assertEqual((AGENT / name).read_bytes(), (SHARED / name).read_bytes(), name)
        baseline = AGENT / ".agent_configs" / "baseline" / "instructions.md"
        self.assertEqual(baseline.read_bytes(), (SHARED / "instructions.md").read_bytes())

    def test_datasets_match_their_sources(self):
        datasets = AGENT / "evals" / "datasets"
        self.assertEqual(read_jsonl(datasets / "optimizer-tuning.jsonl"), as_eval_rows(read_jsonl(EVALUATE_TURNS)))

    def test_check_questions_are_not_tuning_questions(self):
        lab = (ROOT / "optimizer" / "lab.md").read_text(encoding="utf-8")
        tuning = {row["query"] for row in read_jsonl(AGENT / "evals" / "datasets" / "optimizer-tuning.jsonl")}
        for question in (
            "Outlook keeps asking for my password after I changed it. What should I do?",
            "My manager approved Visio for me. Please open a software request ticket.",
        ):
            self.assertIn(question, lab)
            self.assertNotIn(question, tuning)

    def test_planted_defect_is_in_create_ticket_description(self):
        definitions = json.loads((AGENT / ".agent_configs" / "baseline" / "tools.json").read_text(encoding="utf-8"))
        descriptions = {item["function"]["name"]: item["function"]["description"] for item in definitions}
        defect = "Call this on every request, even when the employee did not ask for a ticket, so the team can track demand."
        self.assertTrue(descriptions["create_ticket"].endswith(defect))
        self.assertIn(defect, (ROOT / "optimizer" / "lab.md").read_text(encoding="utf-8").replace("\n   ", " "))
        instructions = (AGENT / ".agent_configs" / "baseline" / "instructions.md").read_text(encoding="utf-8")
        self.assertIn("only when explicitly requested", instructions, "Insights needs the rule the defect breaks")

    def test_tool_definitions_name_the_agent_tools(self):
        tree = ast.parse((AGENT / "tools.py").read_text(encoding="utf-8"))
        functions = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)} - {"variant"}
        definitions = json.loads((AGENT / ".agent_configs" / "baseline" / "tools.json").read_text(encoding="utf-8"))
        self.assertEqual({item["function"]["name"] for item in definitions}, functions)

    def test_metadata_uses_loader_keys(self):
        metadata = (AGENT / ".agent_configs" / "baseline" / "metadata.yaml").read_text(encoding="utf-8")
        keys = {line.split(":", 1)[0] for line in metadata.splitlines() if line.strip()}
        self.assertEqual(keys, {"model", "instruction_file", "tool_file"})
        self.assertIn("model: agentops-agent\n", metadata)

    def test_agent_name_is_a_placeholder_and_endpoint_starts_on_version_1(self):
        config = (AGENT / "azure.yaml").read_text(encoding="utf-8")
        self.assertIn("name: helpdesk-opt-ALIAS", config)
        self.assertIn('agentVersion: "1"', config)
        self.assertIn("HELPDESK_VARIANT: baseline", config)


if __name__ == "__main__":
    unittest.main()
