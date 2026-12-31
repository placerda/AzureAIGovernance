import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest
import uuid


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def find_bash():
    candidates = [
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "usr" / "bin" / "bash.exe",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return shutil.which("bash")


def smoke_stream(queue="Network Support", reference="SIM-VPN-001", result_call_id="call_vpn", tool="create_ticket"):
    response = {
        "id": "resp_mock",
        "status": "completed",
        "output": [
            {"type": "function_call", "name": tool, "call_id": "call_vpn", "arguments": '{"category":"vpn"}'},
            {
                "type": "function_call_output",
                "call_id": result_call_id,
                "output": json.dumps({"queue": queue, "reference": reference, "simulated": True}),
            },
            {"type": "message", "content": [{"type": "output_text", "text": "SIM-VPN-001: Network Support"}]},
        ],
    }
    return (
        "HTTP/2.0 200 OK\r\nContent-Type: text/event-stream; charset=utf-8\r\n\r\n"
        "event: response.completed\r\ndata: "
        + json.dumps({"type": "response.completed", "response": response})
        + "\r\n\r\n"
    )


@unittest.skipUnless(find_bash(), "Ship script tests require Bash")
class ShipReleaseTests(unittest.TestCase):
    def setUp(self):
        self.work = ROOT / ".local-tests" / uuid.uuid4().hex
        self.bin = self.work / "bin"
        self.bin.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        shutil.copyfile(ROOT / "azure.yaml", self.work / "azure.yaml")
        fake_azd = self.bin / "azd"
        fake_azd.write_text(
            """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "${AZD_ARGUMENTS_FILE:-/dev/null}"
if [ "$1 $2" = "env get-value" ]; then
  printf '%s\n' "${FAKE_VERSION:-7}"
elif [ "$1" = "env" ]; then
  exit 0
elif [ "$1" = "deploy" ]; then
  printf 'deployed\\n'
  touch deployed
elif [ "$1 $2 $3" = "ai agent show" ]; then
  printf '{"agent":{"version":"%s"}}\n' "${FAKE_VERSION:-7}"
elif [ "$1 $2 $3" = "ai agent endpoint" ] && [ "$4" = "show" ]; then
  if [ -n "${FAKE_ENDPOINT_ERROR_JSON:-}" ] && [ ! -f deployed ]; then
    printf '%s\n' "$FAKE_ENDPOINT_ERROR_JSON" >&2
    exit 1
  fi
  if [ -n "${FAKE_ENDPOINT_ERROR:-}" ] && [ ! -f deployed ]; then
    printf 'ERROR: failed to get agent "%s": request failed\\n%s\\n' "$5" "$FAKE_ENDPOINT_ERROR" >&2
    exit 3
  fi
  if [ -n "${FAKE_ENDPOINT_JSON:-}" ]; then
    printf '%s\\n' "$FAKE_ENDPOINT_JSON"
  else
    printf '{"name":"%s","kind":"hosted","agent_endpoint":{"version_selector":{"version_selection_rules":[{"type":"%s","agent_version":"%s","traffic_percentage":100}]}}}\\n' \
      "$5" "${FAKE_SELECTOR_TYPE:-FixedRatio}" "${FAKE_SELECTED_VERSION:-7}"
  fi
elif [ "$1 $2 $3" = "ai agent endpoint" ] && [ "$4" = "update" ]; then
  printf 'updated\n'
elif [ "$1 $2 $3" = "ai agent invoke" ]; then
  printf '%s' "$FAKE_REPLY"
else
  echo "unexpected azd arguments: $*" >&2
  exit 9
fi
""",
            encoding="utf-8",
            newline="\n",
        )
        fake_azd.chmod(0o755)
        self.env = dict(os.environ)
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env.get("PATH", "")
        self.env["SELECTOR_EVIDENCE_FILE"] = str(self.work / "selected-selector.json")
        self.env["SMOKE_EVIDENCE_FILE"] = str(self.work / "production-smoke-evidence.json")
        self.env["FAKE_REPLY"] = smoke_stream()
        self.env.update(
            AZURE_TENANT_ID="fake-tenant",
            AZURE_SUBSCRIPTION_ID="fake-subscription",
            AZURE_LOCATION="fake-location",
            AZURE_RESOURCE_GROUP="fake-resource-group",
            AZURE_AI_PROJECT_ID="/accounts/fake-account/projects/fake-project",
            FOUNDRY_PROJECT_ENDPOINT="https://foundry.example/projects/fake-project",
            AZURE_AI_MODEL_DEPLOYMENT_NAME="fake-model",
        )

    def run_script(self, name, *args, env=None):
        return subprocess.run(
            [find_bash(), str(SCRIPTS / name), *map(str, args)],
            cwd=self.work,
            env=self.env if env is None else env,
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=False,
        )

    def test_class_env_from_powershell_derives_pipeline_settings(self):
        project = (
            "/subscriptions/sub/resourceGroups/rg-class/providers/"
            "Microsoft.CognitiveServices/accounts/class-account/projects/class-project"
        )
        lines = [
            'AGENT_OTHER_VERSION="8"',
            'AZURE_TENANT_ID="tenant"',
            'AZURE_SUBSCRIPTION_ID="sub"',
            'AZURE_LOCATION="westus3"',
            f'AZURE_AI_PROJECT_ID="{project}"',
            'FOUNDRY_PROJECT_ENDPOINT="https://class.example/api/projects/class-project"',
            'AZURE_AI_MODEL_DEPLOYMENT_NAME="agentops-agent"',
        ]
        (self.work / "class.env").write_bytes(
            b"\xef\xbb\xbf" + "\r\n".join(lines).encode("utf-8") + b"\r\n"
        )
        env = {k: v for k, v in self.env.items() if not k.startswith(("AZURE_", "FOUNDRY_"))}
        result = self.run_script("load-class-env.sh", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        settings = dict(line.split("=", 1) for line in result.stdout.splitlines())
        self.assertEqual(settings["AZURE_TENANT_ID"], "tenant")
        self.assertEqual(settings["AZURE_RESOURCE_GROUP"], "rg-class")
        self.assertEqual(settings["AZURE_AI_ACCOUNT_NAME"], "class-account")
        self.assertEqual(
            settings["AZURE_AI_FOUNDRY_PROJECT_ENDPOINT"],
            "https://class.example/api/projects/class-project",
        )
        self.assertEqual(
            settings["AZURE_OPENAI_ENDPOINT"], "https://class-account.cognitiveservices.azure.com/"
        )
        self.assertEqual(settings["AZURE_OPENAI_DEPLOYMENT"], "agentops-eval")
        self.assertNotIn("AGENT_OTHER_VERSION", settings)

        (self.work / "class.env").write_text('AZURE_TENANT_ID="tenant"\n', encoding="utf-8")
        missing = self.run_script("load-class-env.sh", env=env)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("Missing class setting: AZURE_SUBSCRIPTION_ID", missing.stderr)

    def test_candidate_smoke_test_pins_version_without_changing_production(self):
        self.env["AZD_ARGUMENTS_FILE"] = str(self.work / "candidate-azd-arguments.txt")
        result = self.run_script("smoke-test.sh", "helpdesk-test", "7")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("exact candidate: helpdesk-test version 7", result.stdout)
        self.assertIn("Smoke test passed", result.stdout)
        calls = Path(self.env["AZD_ARGUMENTS_FILE"]).read_text(encoding="utf-8").splitlines()
        invoke = next(call for call in calls if "ai agent invoke" in call)
        self.assertIn("ai agent invoke helpdesk-test --version 7", invoke)
        self.assertIn("--output raw", invoke)
        self.assertNotIn("ai agent endpoint show", "\n".join(calls))
        self.assertFalse(Path(self.env["SMOKE_EVIDENCE_FILE"]).exists())

    def test_production_route_smoke_test_does_not_pin_invocation(self):
        self.env["AZD_ARGUMENTS_FILE"] = str(self.work / "azd-arguments.txt")
        result = self.run_script(
            "smoke-test.sh", "helpdesk-test", "7", "--production-route"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("production route: helpdesk-test version 7", result.stdout)
        calls = Path(self.env["AZD_ARGUMENTS_FILE"]).read_text(encoding="utf-8").splitlines()
        invoke = next(call for call in calls if "ai agent invoke" in call)
        self.assertIn("ai agent invoke helpdesk-test --protocol", invoke)
        self.assertNotIn("--version", invoke)
        evidence = json.loads(Path(self.env["SMOKE_EVIDENCE_FILE"]).read_text(encoding="utf-8"))
        self.assertEqual(evidence["tool_evidence"]["call_id"], "call_vpn")
        self.assertEqual(evidence["tool_evidence"]["response_id"], "resp_mock")

    def test_production_route_smoke_test_rejects_selector_mismatch(self):
        env = dict(
            self.env,
            AZD_ARGUMENTS_FILE=str(self.work / "azd-arguments-mismatch.txt"),
            FAKE_SELECTED_VERSION="6",
        )
        result = self.run_script(
            "smoke-test.sh", "helpdesk-test", "7", "--production-route", env=env
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("production route selects version 6", result.stderr)
        calls = Path(env["AZD_ARGUMENTS_FILE"]).read_text(encoding="utf-8")
        self.assertNotIn("ai agent invoke", calls)

    def test_smoke_test_rejects_unproven_or_incorrect_tool_result(self):
        examples = {
            "prose only": smoke_stream(tool="lookup_article"),
            "wrong queue despite matching prose": smoke_stream(queue="Software Support"),
            "wrong reference despite matching prose": smoke_stream(reference="SIM-VPN-0010"),
            "unrelated result": smoke_stream(result_call_id="other_call"),
            "truncated raw stream": smoke_stream().rstrip(),
            "friendly CLI output": "Ticket SIM-VPN-001 routed to Network Support",
        }
        for case, reply in examples.items():
            with self.subTest(case=case):
                result = self.run_script(
                    "smoke-test.sh", "helpdesk-test", "7", "--production-route",
                    env=dict(self.env, FAKE_REPLY=reply),
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("no valid structured create_ticket evidence", result.stderr)
                self.assertFalse(Path(self.env["SMOKE_EVIDENCE_FILE"]).exists())

    def test_release_manifest_records_single_identity_and_rollback_selector(self):
        output = self.work / "release-manifest.json"
        selector = self.work / "previous-selector.json"
        selector.write_text(
            '{"versionSelectionRules":[{"type":"FixedRatio","agentVersion":"6","trafficPercentage":100}]}\n',
            encoding="utf-8",
        )
        env = dict(
            self.env,
            RELEASE_COMMIT="abc123",
            RELEASE_SOURCE_SHA256="f" * 64,
            RELEASE_CREATED_AT="2026-11-04T12:00:00Z",
            RELEASE_PIPELINE_URL="https://ci.example/runs/42",
            AZD_AI_AGENTS_EXTENSION_VERSION="1.0.0-beta.23",
        )
        smoke = self.run_script("smoke-test.sh", "helpdesk", "7", "--production-route")
        self.assertEqual(smoke.returncode, 0, smoke.stdout + smoke.stderr)
        evidence = env["SMOKE_EVIDENCE_FILE"]
        result = self.run_script(
            "write-release-manifest.sh",
            "helpdesk", "7", selector, evidence, output, env=env,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        manifest = json.loads(output.read_text(encoding="utf-8"))
        self.assertTrue(manifest["promotion"]["exact_version_promotion"])
        self.assertEqual(manifest["promotion"]["selected_traffic_percentage"], 100)
        self.assertEqual(
            manifest["promotion"]["previous_selector"]["versionSelectionRules"][0]["agentVersion"],
            "6",
        )
        self.assertEqual(manifest["evaluated"], {"service": "helpdesk", "version": "7"})
        self.assertEqual(manifest["released"]["service"], "helpdesk")
        self.assertEqual(manifest["released"]["version"], "7")
        self.assertEqual(manifest["released"]["tool_evidence"]["ticket_reference"], "SIM-VPN-001")
        self.assertEqual(manifest["released"]["tool_evidence"]["response_id"], "resp_mock")
        self.assertEqual(manifest["provenance"]["source_configuration_sha256"], "f" * 64)

        output.unlink()
        mismatch = self.run_script(
            "write-release-manifest.sh", "helpdesk", "8", selector, evidence, output, env=env,
        )
        self.assertNotEqual(mismatch.returncode, 0)
        self.assertFalse(output.exists())

    def test_endpoint_selector_requires_one_version_at_100_percent(self):
        output = self.work / "selector.json"
        result = self.run_script("read-endpoint-selector.sh", "helpdesk", output)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        selector = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(
            selector["versionSelectionRules"],
            [{"type": "FixedRatio", "agentVersion": "7", "trafficPercentage": 100}],
        )

    def test_deploy_bootstraps_only_explicit_agent_absence(self):
        json_error = json.dumps({
            "type": "consoleMessage",
            "data": {"message": (
                '\nERROR: failed to get agent "helpdesk-ALIAS": GET https://foundry.example\n'
                "-----\nRESPONSE 404: 404 Not Found\nERROR CODE: not_found\n-----\n"
            )},
        })
        cases = {
            "text": {"FAKE_ENDPOINT_ERROR": "RESPONSE 404: 404 Not Found\nERROR CODE: AgentNotFound"},
            "json console message": {"FAKE_ENDPOINT_ERROR_JSON": json_error},
        }
        for case, overrides in cases.items():
            with self.subTest(case=case):
                calls = self.work / f"azd-{case.replace(' ', '-')}.txt"
                (self.work / "deployed").unlink(missing_ok=True)
                result = self.run_script(
                    "deploy-agent.sh", "helpdesk-ALIAS",
                    env=dict(self.env, AZD_ARGUMENTS_FILE=str(calls), **overrides),
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(result.stdout.strip(), "7")
                commands = calls.read_text(encoding="utf-8").splitlines()
                deployments = [i for i, call in enumerate(commands) if call.startswith("deploy ")]
                updates = [i for i, call in enumerate(commands) if call.startswith("ai agent endpoint update ")]
                self.assertEqual(len(deployments), 2)
                self.assertLess(deployments[0], updates[0])
                self.assertLess(updates[0], deployments[1])

    def test_deploy_pins_the_existing_stable_version_before_creating_a_candidate(self):
        calls = self.work / "azd.txt"
        result = self.run_script(
            "deploy-agent.sh", "helpdesk-ALIAS",
            env=dict(self.env, AZD_ARGUMENTS_FILE=str(calls), FAKE_SELECTED_VERSION="6"),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip(), "7")
        commands = calls.read_text(encoding="utf-8").splitlines()
        self.assertEqual(commands.count("deploy helpdesk-ALIAS --no-prompt"), 1)
        self.assertLess(
            commands.index("ai agent endpoint update helpdesk-ALIAS --no-prompt"),
            commands.index("deploy helpdesk-ALIAS --no-prompt"),
        )
        selector = json.loads((self.work / "previous-selector.json").read_text(encoding="utf-8"))
        self.assertEqual(selector["versionSelectionRules"][0]["agentVersion"], "6")

    def test_deploy_leaves_selector_untouched_on_unconfirmed_absence(self):
        cases = {
            "forbidden": {"FAKE_ENDPOINT_ERROR": "RESPONSE 403: Forbidden\nERROR CODE: AgentNotFound"},
            "project missing": {"FAKE_ENDPOINT_ERROR": "RESPONSE 404: Not Found\nERROR CODE: ProjectNotFound"},
            "read error": {"FAKE_ENDPOINT_ERROR": "transport timeout"},
            "invalid JSON": {"FAKE_ENDPOINT_JSON": "not JSON"},
            "not a fixed ratio": {"FAKE_SELECTOR_TYPE": "Other"},
            "unpinned": {"FAKE_SELECTED_VERSION": "@latest"},
        }
        original = (self.work / "azure.yaml").read_bytes()
        calls = self.work / "azd.txt"
        for case, overrides in cases.items():
            with self.subTest(case=case):
                result = self.run_script(
                    "deploy-agent.sh", "helpdesk-ALIAS",
                    env=dict(self.env, AZD_ARGUMENTS_FILE=str(calls), **overrides),
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Deployment stopped", result.stderr)
                self.assertNotIn("endpoint update", calls.read_text(encoding="utf-8"))
                self.assertNotIn("deploy helpdesk-ALIAS", calls.read_text(encoding="utf-8"))
                self.assertEqual((self.work / "azure.yaml").read_bytes(), original)
                self.assertFalse((self.work / "previous-selector.json").exists())

    def test_azure_pipeline_batches_pushes_across_approval_and_verification(self):
        azure = ROOT.parent / "azure-pipelines"
        guide = (azure / "README.md").read_text(encoding="utf-8")
        template = (azure / "ship.yml").read_text(encoding="utf-8")
        self.assertIn("trigger:\n  batch: true\n  branches:", template)
        self.assertIn("wait for approval and the verification stage.", " ".join(guide.split()))
        self.assertIn("Use **Run** only to create the first run", guide)

    def test_pipeline_guides_keep_single_agent_promotion_contract_aligned(self):
        lab = ROOT.parent / "lab.md"
        templates = [
            ROOT.parent / "github-actions" / "ship.yml",
            ROOT.parent / "azure-pipelines" / "ship.yml",
        ]
        stages = (
            "Deploy candidate",
            "Evaluate candidate",
            "Approve and promote",
            "Verify and record release",
        )
        for path in [lab, *templates]:
            text = path.read_text(encoding="utf-8")
            for stage in stages:
                self.assertIn(stage, text, f"{stage} missing from {path}")
        lab_text = lab.read_text(encoding="utf-8")
        self.assertIn("100 percent", lab_text)
        self.assertIn("only agent identity", lab_text)
        self.assertIn("previous selector", lab_text)
        self.assertNotIn("helpdesk-ALIAS-test", lab_text)
        for path in templates:
            text = path.read_text(encoding="utf-8")
            self.assertIn("1.0.0-beta.23", text)
            self.assertIn("write-release-manifest.sh", text)
            self.assertIn("smoke-test.sh", text)
            self.assertIn("promote-version.sh", text)
            self.assertLess(
                text.index("Smoke-test the exact candidate before promotion"),
                text.index("Promote the approved candidate"),
            )
            self.assertLess(
                text.index("Promote the approved candidate"),
                text.index("Smoke-test the production route")
                if "Smoke-test the production route" in text
                else text.index("Smoke-test production route and write manifest"),
            )
            self.assertIn("--production-route", text)

    def test_self_service_clone_and_github_oidc_environment_are_guarded(self):
        setup = (ROOT.parent / "scripts" / "Initialize-Ship.ps1").read_text(encoding="utf-8")
        github = (ROOT.parent / "github-actions" / "README.md").read_text(encoding="utf-8")
        template = (ROOT.parent / "github-actions" / "ship.yml").read_text(encoding="utf-8")
        azure = (ROOT.parent / "azure-pipelines" / "README.md").read_text(encoding="utf-8")
        self.assertIn("git remote get-url origin", setup)
        verify = template[template.index("  verify:"):]
        self.assertIn("environment: dev", verify)
        self.assertIn("actions/download-artifact", verify)
        self.assertIn("scroll to **Artifacts**", github)
        self.assertIn("**Related > Published**", azure)
        self.assertIn("select **Extract all**", github)


if __name__ == "__main__":
    unittest.main()
