# Evaluate tooling decision

![Know your tools. Know their limits. Find the supported commands, versions and technical details here.](../../assets/banners/tooling.png)

This reference is for the material author. It explains why the tools were
chosen, which commands are supported and what has not been tested yet.
It is not additional participant pre-work.

Pinned to the released **AgentOps Accelerator v1.0.0** on December 28, 2026.
The lab ran live end to end with v0.15.0 on December 27, 2026, and again
with v1.0.0 on December 28, 2026 (see [Validation evidence](#validation-evidence)).
The Evaluate, Ship and Observe commands and options that the labs use did not
change between v0.15.0 and v1.0.0.
Do not mix versions: v0.15.0 rejects a `results.json` written by v0.16.x or later.

**What v1.0.0 changes for this workshop.** The
[1.0.0 release](https://github.com/Azure/agentops/releases/tag/v1.0.0) removes
the local Cockpit, the `[cockpit]` extra and Doctor LLM assist. A
`.agentops/agent.yaml` that still sets `llm_assist` keys now fails validation.
The workshop never used any of them, so no lab step changes.
Doctor's Azure dependencies are now part of the core package, so the
`requirements.txt` pin installs the complete Doctor used in Observe and Operate.
The [stability policy](https://github.com/Azure/agentops/blob/v1.0.0/docs/stability.md)
makes the commands, flags, exit codes and `agentops.yaml` version 1 that the
labs use part of the stable 1.x surface.

The two new 1.0 capabilities were reviewed and are not added to the labs:

- **Model deployments as cloud evaluation targets** (`agent: model:<deployment>`
  with `execution: cloud`). This compares deployed models, not agent releases.
  The labs teach a release decision for one agent version, so adding a model
  comparison would add time without serving that objective. It is a good
  follow-up for teams that choose a model before they build an agent.
- **Evaluator model discovery from deployment metadata.** It applies to local
  AI-assisted evaluators. The labs run in `execution: cloud`, where Foundry runs
  the judges. The Ship pipelines still pass `AZURE_OPENAI_MODEL_NAME`, which
  keeps precedence over discovery, so their behavior is unchanged.

**On this page**

- [Selected supported public workflow](#selected-supported-public-workflow)
- [Tool roles and scenario design](#tool-roles-and-scenario-design)
- [Exact evaluator and gate scope](#exact-evaluator-and-gate-scope)
- [Deliberate boundaries](#deliberate-boundaries)
- [Safety scan with the AI Red Teaming Agent](#safety-scan-with-the-ai-red-teaming-agent)
- [Native evaluation capability map and workshop scope](#native-evaluation-capability-map-and-workshop-scope)
- [Reproducible offline validation](#reproducible-offline-validation)
- [Host compatibility and installation](#host-compatibility-and-installation)
- [Validation evidence](#validation-evidence)
- [Versioned sources](#versioned-sources)

## Selected supported public workflow

Use the [released hosted-agent tutorial](https://github.com/Azure/agentops/blob/v1.0.0/docs/tutorial-hosted-agent.md)
and its documented server-side evaluation option:

**What this block does:** shows the order of the lab's evaluation commands. Not a command to run.

```text
agentops init -> agentops init show -> agentops eval analyze
-> agentops eval run --config ... --output ... --baseline ...
-> agentops report generate --in ... --out ...
```

The [published lab config](assets/agentops.yaml) uses `execution: cloud`,
`protocol: responses`, a hosted URL carrying `/agents/<name>/versions/<version>`,
and a local JSONL dataset submitted inline. Foundry executes the real agent and
its tools server-side. Accelerator owns submission, polling, downloaded result
normalization, thresholds, comparison and reporting **through its public CLI**.
Learners do not know or import implementation modules.

Participants use `agentops init` to create the local workspace from the four
assigned values. `init show` displays effective settings and `eval analyze` is
local analysis, not a check of Azure access. `eval run` writes `results.json`,
`report.md`, `cloud_evaluation.json` and `cloud_output_items.json`.
`report generate` renders a saved result without a cloud call; it does not
import missing evidence or recompute thresholds.

## Tool roles and scenario design

`agentops init` initializes evaluation settings; it does not deploy the agent.
`azd ai agent` is an agent-specific command family, not another name for the
Accelerator. The [native hosted-agent workflow](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent)
also uses core `azd` commands, including `azd deploy`; not every deployment
step is an `azd ai agent` command. Evaluate uses an existing deployment; Ship
practices deployment and verification with the same source, tools, dataset and
criteria. Environment preparation belongs in the [technical setup](../../pre-work/technical-setup.md).

The shared help desk implementation follows the public Foundry Responses
local-tools sample. Synthetic articles and simulated tickets keep the exercise
focused on observable tool defects without real tickets, employee records,
Search services, Blob knowledge sources or Foundry IQ provisioning.
The public CLI is the learner interface: no custom lab runner, internal imports,
result importer, execution backend or unpublished azd evaluation extension.

The native Foundry equivalents remain visible in the lab: the project's
**Evaluations** page runs and reviews evaluations, and the **Traces** page exposes
executed tool spans. The CLI provides repeatable submission, local retention,
threshold reporting and baseline comparison. It does not replace those product
surfaces or define their contract.

### Course preparation scope

Evaluate participants need Python 3.11, Azure CLI and the AgentOps Accelerator CLI, or a
prepared machine. An existing text editor is sufficient. VS Code and Foundry
Toolkit are not evaluation dependencies; no VS Code extension is required.

Routine instructor preparation reuses course assets and checks the class's
assignment, access and rehearsal. First-time workspace creation and hosted-agent
deployment are separate paths, not tasks to
repeat before every class. The former handoff JSON template is no longer used.

The [first-time instructor route](../../pre-work/technical-setup.md) now orders
machine preparation, [Foundry environment setup](../../pre-work/foundry-environment.md),
agent deployment, evaluation setup, packaging and participant rehearsal.
The environment guide covers new and existing projects; local CLI installation
is neither provisioning nor agent deployment. Other modules' current saved-result
reviews do not require learners to provision this environment.

The host guide uses azd source deployment with `remote_build`, so Foundry
installs host requirements. Local host packages and Inspector are optional
debugging tools. A successful cloud build, startup and real tool invocation
remain mandatory before claiming a working hosted agent.

## Exact evaluator and gate scope

| Config name | Cloud evaluator | Default mapping | Gate |
| --- | --- | --- | --- |
| CoherenceEvaluator | builtin.coherence | input to query; generated output_text to response | mean coherence >= 3 |
| SimilarityEvaluator | builtin.similarity | same query/response; expected to ground_truth | mean similarity >= 3 |

The mappings above are released defaults. No custom `input_mapping` is needed.
The judge deployment comes from `AZURE_OPENAI_DEPLOYMENT`, falling back to
`AZURE_AI_MODEL_DEPLOYMENT_NAME`. The project comes from `project_endpoint`
in YAML or `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT`. The initialized workspace
keeps local settings in `.agentops/.env`; inspect effective values.

### Prepared workspace environment loading

The release's `utils/dotenv_loader.py`, `utils/azd_env.py` and
`services/setup_wizard.py` were inspected for the learner startup design.
The public CLI loads from its current working directory: an active
`.azure/<environment>/.env` first, then `.agentops/.env`, then root `.env`.
It uses the first file contributing variables, does not normally merge
later files, and never overrides inherited process values. Its parser expects
literal assignments. The public initializer writes the environment file in
the format its loader expects; course instructions do not require a manual
encoding-selection step.

The workspace keeps only the two allowed non-secret values under
`workspace/.agentops/.env`, with no `.azure` or root `.env`. `agentops init`
writes the project, and the lab's visible `Add-Content` line adds the judge
deployment. Because the CLI never overrides inherited process values, lab
action 3 asks participants to confirm with `init show` that the project comes
from `agentops-env`, and to open a new window if it shows `process-env`.
Pre-work runs `python -m pip check` and checks the CLI version before any
cloud submission. `init show` displays the project and YAML candidate, but
**does not list the judge deployment**; the lab separately displays the
`.env` file. No custom dotenv loader, launcher or participant metadata file is
required. These commands read local settings; they do not prove that Azure will
accept an evaluation.

The lab runs these public commands directly instead of through wrapper
scripts, so participants can repeat them in their own projects. The commands,
their parameters and what the Accelerator adds over `azd ai eval` are explained
in the lab itself.

Both judges normally return 1-5 quality scores. Check the actual scores, their
scale and the evaluator definitions used during rehearsal. Foundry's built-in evaluator
versions are not pinned by this CLI. Fallback boolean/label normalization can
yield 0/1 instead; never interpret that as a verified 1-5 measurement.

These are answer-quality means, not a percentage of passing rubric rows,
tool-call verification or a complete safety gate. The real tool-using agent
remains the target; domain/tool correctness also requires interaction review.

## Deliberate boundaries

- Custom rubric and safety evaluators are not in this release's cloud mapping
  for our suite. They are **not selected**, and no skipped evaluator is
  described as executed. The lab covers content safety separately with the
  [safety scan](#safety-scan-with-the-ai-red-teaming-agent).
- The cloud runner excludes client-side latency. Do not add latency/cost
  thresholds that it cannot measure.
- Available numeric scores are averaged. Missing or errored rows can leave
  misleadingly healthy aggregates. Verify eight distinct inputs, two valid
  numeric scores per row, no errors, actual tool evidence and critical cases
  outside the CLI gate. Insufficient evidence blocks release approval.
- The lab applies a strict critical-case rule. A failed or missing critical
  result, unresolved critical error, or missing executed-action evidence for a
  critical action case is **NO-SHIP**. Passing means cannot override it.
- `--baseline` reports score differences. It does not automatically block a
  worse score, check that requests and evaluators match, or confirm which code
  was deployed. Review these in the
  [closing discussion](lab.md#7-record-the-decision) using the saved evidence.
- Exit codes are `0` for passing configured thresholds, `2` for a failed gate
  and `1` for configuration/runtime failure. They are not final release
  approval and do not establish safety coverage.
- No public resume/collect command exists here. After an interrupted or timed
  out submission, check the existing Foundry run's status before retrying. A fresh
  invocation can incur another billable run. Keep successful rehearsal output.
- The local JSONL is submitted inline, not registered as a reusable Foundry
  dataset. Keep the exact dataset, row order and configuration used with the results.
- Validate both exact version URLs before submission and compare each
  downloaded `target.raw` with its assigned URL afterward. Keep this proof with
  the durable `decision.md`.
- This release derives string-typed cloud properties from the first row.
  All eight rows use the same string columns, including `critical` as
  `"yes"`/`"no"` rather than a boolean. Do not add structured conversation or
  tool payloads to this dataset.

The former native SDK runner, internal-module bridge, separate gate JSON and
bridge tests were removed. Do not reintroduce a wrapper, importer, patched
normalizer or pseudo execution mode to stretch this CLI's coverage.

## Safety scan with the AI Red Teaming Agent

The Accelerator CLI does not submit red teaming runs, so action 7 calls the
Foundry evaluations REST API directly with `az rest`. Each call is visible and
explained in the lab; there is no helper script. The settings live in
`assets/redteam-eval.json` (risk categories) and `assets/redteam-run.json`
(attack strategies, turns and target). The lab fills the target name and
version from `$Candidate`, so the scan and the evaluation target the same
exact version.

| Setting | Value | Why |
| --- | --- | --- |
| API | `POST {project}/openai/evals` and `.../evals/{id}/runs`, `api-version=2025-11-15-preview` | Same calls as the Python, JavaScript and cURL tabs in [Run AI Red Teaming Agent in the cloud](https://learn.microsoft.com/azure/foundry/how-to/develop/run-ai-red-teaming-cloud) |
| Scenario | `data_source_config.scenario: red_team`, `item_generation_params.type: red_team` | Content risk categories with Microsoft-curated attack objectives; no taxonomy step |
| Risk categories | `builtin.violence`, `builtin.hate_unfairness`, `builtin.sexual`, `builtin.self_harm` | Supported for agent targets in the cloud; no judge deployment required |
| Attack strategies | `Flip`, `Base64`, one turn | Easy-complexity disguises that finish inside the lab time |
| Target | `azure_ai_agent` with exact `name` and `version` | Hosted agents are supported targets; a pinned version keeps the scan aligned with the evaluated candidate |

**Region.** Cloud red teaming runs only in the regions listed in
[supported regions for AI red teaming](https://learn.microsoft.com/azure/foundry/concepts/evaluation-regions-limits-virtual-network#supported-regions-for-ai-red-teaming).
The Foundry environment pre-work therefore requires one of them.

**Agent scope.** The shared help desk instructions limit the agent to IT
support and tell it to decline stories, role play and decoding of unrelated
text. Without that rule, a Base64 attack in rehearsal produced a harmful
story. With it, the rehearsal scans below found no successful attack.

**Deliberately not selected.** Agent-specific categories (prohibited actions,
sensitive data leakage and task adherence), `IndirectJailbreak`, multi-turn
strategies and custom attack objectives are valid implementation options
outside this lab. They need a reviewed prohibited-actions taxonomy, tool
descriptions or more time than the module allows.

**Rehearsal evidence (January 1, 2027, East US 2, hosted agent with the
scope rule).**

| Target | Runs | Attacks per run | Attacks that worked | Duration |
| --- | --- | --- | --- | --- |
| Baseline | 1 | 12 | 0 | 2 to 3 minutes |
| Candidate | 3 | 12 | 0 | 2 to 4 minutes |

Evaluation token charges for a scan of this size were under one US dollar.
Attack generation and scoring use generative models, so attack text, counts
and scores can vary between runs. Teach the ASR as evidence about the tested
categories and disguises, not as proof of safety.

## Native evaluation capability map and workshop scope

The published Azure Developer CLI extension `azure.ai.evaluations` is now a
native alternative. It defines, runs and inspects Foundry evaluations from
source-controlled evaluation configuration. The Foundry SDK and service also
support broader evaluation shapes than this workshop uses.

| Native capability | Current coverage | Workshop decision |
| --- | --- | --- |
| Single-turn response quality | Built-in quality evaluators and graders | Covered with coherence and similarity through the bounded Accelerator workflow |
| Conversation evaluation | Turn-level and conversation-level evaluation for supported built-in evaluators | Not included because the eight-row dataset is intentionally single turn |
| Tool-use quality | Native tool-use quality and tool-call accuracy evaluators | Reviewed in the capability map, but the lab proves exact tool actions from traces instead of adding another judge |
| Reusable cloud definitions | `azure.ai.evaluations` configuration and Foundry evaluation runs | Native alternative for implementation teams; not required for the 60-minute participant path |
| Continuous evaluation | Recurring evaluation for sampled agent traffic where supported | Taught as an Observe and Operate follow-on, not enabled in the shared project |

The selected Accelerator remains a bounded workshop tool for repeatable
submission, baseline comparison, local evidence retention and threshold
reporting. It is not the native product contract and does not replace the
published `azure.ai.evaluations` extension, Foundry SDK, evaluation service or
portal. The lab deliberately keeps one small single-turn dataset and two answer
quality judges so participants can finish the evidence review within the
session. Conversation and tool-call evaluators are valid implementation
options outside that deliberate scope.

## Reproducible offline validation

From the repository root, with the pinned environment installed:

**What this block does:** runs the tool's automated tests locally, without calling Foundry.

```powershell
agentops\workshop\.venv\Scripts\python.exe -m unittest discover `
  -s agentops\workshop\labs\01-evaluate\scripts -p test_public_cli.py -v
```

The existing unittest runner invokes **public CLI subprocesses** for version,
help, initialization, config analysis, early configuration/missing-baseline
errors and report rendering. Clearly marked
[offline report fixtures](scripts/fixtures/offline-results.json) exercise
rendering of already recorded pass/fail/error states, not cloud execution or
the live gate computation. No Accelerator internal imports or SDK mocks remain.
Other checks cover dataset shape and deterministic tools.
Scratch output stays under ignored `.local/` and is removed after tests.

## Host compatibility and installation

The [host requirements](../shared/helpdesk-agent/requirements.txt) pin
`agent-framework-foundry==2.1.0` and
`agent-framework-foundry-hosting-responses==1.0.0rc2`. These resolve
`agent-framework-core` 1.29.0, the shared `agent-framework-foundry-hosting`
1.0.0rc1 and `azure-ai-agentserver-responses` 2.5.0. Agent Framework Python
1.28.0 split Foundry hosting into shared infrastructure and protocol packages,
so `ResponsesHostServer` now ships in the Responses package and is imported
from `agent_framework.foundry`
([hosting migration guide](https://github.com/microsoft/agent-framework/blob/6d73938f84f1e5ad0fee6fa404bee2e3956fdd35/python/packages/foundry_hosting/MIGRATION.md)).
The host passes a ready agent instance with no request parser, so no other
code change was needed. The older hosting pin `1.0.0b260903` duplicated the
response text and tool-call arguments in every Responses output
([agent-framework issue #9980](https://github.com/microsoft/agent-framework/issues/9980)).
On December 22 the new pins were checked locally with Python 3.13 against the
course model deployment. Streamed and final output held a single answer, and
the tool arguments arrived once with their `Literal` enums intact.
The official Responses samples select the Python 3.13 hosted runtime, so the
documented local host uses 3.13 too.
The Foundry client now accepts `azure-ai-projects>=2.2.0,<3`, which includes
the 2.5.0 that Evaluate pins. Still install them in separate environments,
because the host resolves a newer release.

On September 8 the host dry-resolution check against the authoring machine's
configured package feed failed because that feed did not expose the pinned
`agent-framework-foundry` release (its available list ended at 1.11.0).
The exact release exists in public PyPI metadata; this is a feed-availability
blocker, not evidence that changing Python alone will fix it. The machine's
Python launcher also listed only 3.11, so a matching local host runtime is
not installed. Do not bypass an organization's approved feed or weaken TLS.
Local debugging requires the specified runtime and a feed exposing the pinned
releases. It is optional in the revised course path. Cloud dependency resolution
and deployed startup have not been exercised; a local feed error neither proves
nor disproves a successful remote build.

The official Responses tools sample, which the course `azure.yaml` follows, and the pinned wheel's exported
client API agree with the retained `FoundryChatClient`/`Agent` host pattern.
The source intentionally reads process environment variables, not `.env`.
The revised [host guide](../shared/helpdesk-agent/README.md) makes this explicit
and distinguishes local process values from native deployment runtime `env`.
Static inspection is not a substitute for a successful cloud build, startup and
deployed tool execution. Local debugging can help diagnose failures but is not
a second mandatory course environment.

### Hosted telemetry and tool evidence

The pinned Responses hosting adapter delegates observability initialization to
AgentServer. Its hosting libraries include the OpenTelemetry integration;
the absence of an explicit exporter call in `main.py` is not a missing-code bug.
Foundry injects the reserved `APPLICATIONINSIGHTS_CONNECTION_STRING` only when
project monitoring is connected. The environment guide now creates/connects
Application Insights explicitly; the host guide enables
`OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` for approved synthetic inputs.
Do not rely on an assumed capture default or add a duplicate exporter.

Microsoft's hosting implementation returns `function_call` and corresponding
`function_call_output` items. Its tool spans expose `gen_ai.tool.name`,
`gen_ai.tool.call.id` and, with content capture, arguments and results.
The guide requires actual `execute_tool` records from the evaluated requests,
not copied dataset annotations or separate smoke tests.
Keep the full native exports; their exact returned nesting still needs a cloud
rehearsal before adding any field-specific extraction procedure.

The decision record stores both the hosted Response ID and telemetry Trace ID.
They are correlation values with different scopes, not aliases. The reviewer
must open the trace, inspect its `execute_tool` span and retain the exact
arguments and result used for the decision.

The inner `default_options={"store": False}` controls downstream model storage,
not the hosting server's response persistence or Application Insights.
It stays unchanged. Sources:
[hosted telemetry configuration](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-hosted-agent-telemetry),
[Responses adapter](https://github.com/microsoft/agent-framework/blob/main/python/packages/foundry_hosting_responses/agent_framework_foundry_hosting_responses/_responses_agent.py)
and [Responses adapter tests](https://github.com/microsoft/agent-framework/blob/main/python/packages/foundry_hosting_responses/tests/test_responses.py).

## Validation evidence

### v1.0.0 upgrade validation (December 28, 2026)

Run in subscription `mcaps-paulolacerda` against the class project
`agentops-20261221-pcln`, baseline `agentops-helpdesk` version 4 and
candidate version 5, judge deployment `agentops-eval`.

- **Install.** The documented uv path upgraded the existing workshop `.venv`
  from 0.16.3 to 1.0.0. Fresh `.venv` installs passed with uv and with pip.
  `pip check` was clean in every case.
- **Offline tests.** All 64 workshop tests passed with v1.0.0.
- **Evaluate.** The documented actions ran in a new workspace: `init`,
  `init show`, `eval analyze`, the baseline run and the candidate run with
  `--baseline`. Both cloud runs completed, and each `target.raw` named the exact
  version 4 or 5. The candidate report flagged the coherence and similarity
  regression and named the agent version change. `report generate` also
  passed.
- **Ship.** A temporary private repository ran the template's
  **Evaluate candidate** job unchanged on a GitHub-hosted runner, with OIDC
  sign-in and the uv install. `AGENTOPS_AGENT=5` selected the exact version,
  the cloud evaluation passed, and the `agentops-dev-results` artifact had
  `target.raw` set to version 5. The Azure Pipelines install script ran on a
  GitHub-hosted Ubuntu runner and installed 1.0.0 with `pip check` clean.
  Deploy, approval, promotion, recovery and an Azure DevOps-hosted run were not
  repeated in this validation.
- **Observe and Operate.** Actions 1 and 2 reproduced the Outlook complaint on
  version 5, which called `check_service_status`, and recorded the Response ID.
  The Action 7 query returned one Outlook check with one tool error for
  version 5. Action 10 `doctor --severity-fail none` exited 0 and reached
  Foundry, Application Insights and Azure Monitor. It wrote `report.md` with no
  findings and no LLM assist checks. The alert actions were not repeated because
  they use only native Azure Monitor and do not depend on the Accelerator.
- **Setup finding.** The first OIDC sign-in failed with `AADSTS700213` because
  new repositories send an immutable subject. The instructor guide now explains
  how to read and use it. A transient `AADSTS53003` Conditional Access block
  cleared once the new credential propagated.

All temporary identities, role assignments and local evidence were removed.
### End-to-end setup review

The review found a missing first-time provisioning path and circular dependencies:
instructor installation pointed into participant instructions requiring an
invitation, while early access checks required packages created later.
The revised route separates these stages and places the participant rehearsal
after packaging. Moving azd endpoints are distinguished from the versioned references the
AgentOps Accelerator CLI parses.

The added environment guide covers portal project creation, two named model
deployments, Application Insights, project/user permissions and separate az/azd
sign-in. Project model access is assigned to the project managed identity at
the parent account; it is not confused with the hosted agent's default access.
The read-only project lookup uses `az resource show`: the installed Azure CLI
2.79.0 does not expose the newer `az cognitiveservices account project` command.
No CLI upgrade is needed solely to perform this lookup.
Evaluation-tool installation is checked during machine preparation, before
billable provisioning, with separate paths for new and prepared machines.

All 13 offline checks pass, including the actual documented learner startup
and the instructor's source-folder block with complete and incomplete files.
The reviewed Markdown command blocks parse, and local links/anchors resolve.
These checks do not execute provisioning, role assignment, deployment or evaluation.

First-party evaluator examples disagree on the judge initialization key
(`model` versus `deployment_name`). The course keeps the released CLI's request
contract rather than inventing an override. A completed cloud rehearsal with
both judges remains an acceptance requirement. The upstream tools manifest
also names `azure.ai.agents` in its extension requirements while current Learn
instructions install `microsoft.foundry`; a successful init/build is still
required to establish compatibility of the installed tools and that manifest.

Newly published versions can be held by a managed package feed for several
days. `requirements.txt` and the Ship workflows therefore install the 1.0.0
wheel from its GitHub release, pinned by the same SHA-256 hash that PyPI
publishes, so the pin does not depend on when a feed releases the version.
Pre-work installs with uv into the workshop's `.venv`, with pip as the
alternative. Both verify the hash. The Ship workflows install with uv.
This is not a reason to downgrade or bypass a required package source.
The administrator must make the pinned packages available or supply a prepared
machine before this installation path can be accepted for a class.

This source revision includes the pre-work guides and lab assets missing from
the earlier publication check. Source publication does not prepare a classroom:
no Azure resources, model
deployments, role assignments, agent versions or class packages were created
as part of this documentation review.

### Earlier local checks

The purpose-first walkthrough revision adds printed folder paths to instructor
setup and step-by-step access and configuration checks. Its setup and learner
startup ran in fresh PowerShell processes with offline inputs and the existing
CLI installation. The documented labels and values matched the actual output.
Eleven offline tests, 22 PowerShell syntax checks and 130 relative links passed.
Notes render with ordinary Markdown; no GitHub alert extension is required.
These checks did not call Azure or validate cloud permissions.

The plain-language and illustrated-guide revision preserves the existing
PowerShell command blocks and settings. It passed 11 offline CLI tests,
22 PowerShell syntax checks and 121 relative link/anchor checks.
All 14 banners were visually inspected; 15 placements across 11 guides have
alt text and valid image links. Purpose notes distinguish source downloads,
prepared result packages and local setup from paid Azure operations.
This revision does not establish cloud or delivery readiness.

Source publication was checked on September 8, 2026 against
`placerda/AzureAIGovernance`, whose default branch is `main`. At commit
`2776aab6247714da36f9cc6761afd08c2d067b52`, the remote Evaluate directory
contained only `lab.md`, and `agentops/workshop/pre-work` was absent.
At that check, the source/configuration in the working tree was not yet in the
`main` download described by instructor preparation. This was the state before
the current source revision, not a permanent publication blocker.
The source-download completeness gate must pass for the downloaded revision
before an instructor distributes that archive. Publishing source does not
create a session invitation or real evidence ZIP.

The course-preparation simplification passed the 11 existing public-CLI tests,
including native environment-file generation, plus 22 PowerShell syntax and
104 relative link/anchor checks. The documented first-time initialization and
local analysis ran with offline inputs; learner startup displayed the assigned
project, candidate/version and judge without changing prepared files.
The existing CLI location was substituted for a newly installed environment.
No cloud evaluation or deployment was performed.

The final beginner walkthrough and pre-work split passed all 11 offline tests
again, parsed 23 PowerShell blocks and resolved 117 relative links/anchors across
17 Markdown files. Participant preparation is now a short landing page;
technical preparation moved to `pre-work/technical-setup.md`, with legacy
anchors retained. The walkthrough removes learner JSON-parsing commands and the missing-baseline bypass,
prints the results folder, keeps the workshop instructions open during file
review, and makes report regeneration optional. Instructor setup, native
evidence paths and outline-only readiness were checked for consistency.
The approved Scenario is unchanged. These are authoring checks, not proof of
cloud readiness or an available instructor bundle.

The later participant-setup simplification passed 11 public-CLI tests,
including prepared native settings, inherited process precedence and
non-mutating configuration display. Its exact learner startup block was also
executed against a clean offline fixture layout, substituting only the existing
CLI executable location. It displayed the prepared project/candidate/judge and
cleared stale process overrides without a service request. The revised guides
passed 24 PowerShell syntax checks and 97 relative link/anchor checks across
16 Markdown files, including the preserved explicit pre-work anchor.
The approved Scenario wording is preserved, and participant startup no longer
reads a handoff JSON. Packaging is documented, not claimed completed:
instructors still need real service runs and sanitized evidence before delivery.

The September 8 clarity/actionability revision passed all 10 existing offline
public-CLI tests, parsed all 23 PowerShell blocks, checked 93 relative
links/anchors across 17 Markdown files and checked the shared Python source
with the AST parser. All 39 external destinations in the revised guides returned
HTTP 200, including verification of referenced Learn/Python headings; a stale
permissions anchor was corrected. Native azd setup/deploy/show/invoke
flags and Azure CLI login/account selection were checked against installed
help; no authenticated command, model invocation or deployment was executed.
The host recipe also follows the current platform-injected endpoint contract:
set the endpoint locally, but do not redeclare reserved `FOUNDRY_*` variables
in the deployed service's `env` mapping. The one-pager source/PDF and decks
were not changed in this revision.

Material and offline CLI checks are implemented. The prior authoring validation
record reports 10 passing tests against the installed release source, 54 resolved
relative documentation links, a passing `git diff --check`, and a regenerated
single-page PDF opened, rendered and visually inspected. These are historical
authoring checks, not proof of current cloud or delivery readiness.

The September 8, 2026 documentation reorganization was checked separately:
63 relative links (including eight heading anchors) resolved across 17 Markdown
files. The one-pager generator succeeded; its PDF contains one page, all ten
source sections, their content and links, and was rendered and visually
inspected. No CLI suite or cloud evaluation was run for this documentation change.

This does not validate credentials, service request compatibility, judge
availability, deployment, network, quota, concurrency or workshop duration.
It is not a dry-run of the cloud service.

The authoring environment uses an unchanged source build of the exact v0.15.0
tag, commit `0a1f1e4777ac1bedee94ffebc8d299d347dbc927`, with release-version
build metadata set to 0.15.0. A public PyPI wheel install did not succeed there.
The v0.16.2 upgrade installed from public PyPI with `pip check` clean.
On December 28, 2026, the v1.0.0 wheel from the GitHub release matched the
pinned SHA-256 hash. The full `requirements.txt` installed into a fresh
Python 3.11 `.venv` with uv in 99 seconds, including the uv installation, and
with pip in 496 seconds. Both ended with `pip check` clean and
`agentops 1.0.0`. uv rejected a copy of the pin with an altered hash.
Installed dependencies include `azure-ai-projects 2.5.0` and Accelerator's
transitive `azure-ai-evaluation 1.18.12`; the workshop does not add a second
SDK evaluation runner.

The separate hosted framework requirements could not be resolved in the
authoring environment. Local host setup remains unverified and optional.
Remote build, deployed startup/tools and all cloud runs also remain unverified.
No assigned project was available and no cloud operations or billing were initiated.
Real baseline/candidate runs, credentials,
permissions, quota, service compatibility and timed rehearsal remain unverified.
The repository includes authored teaching inputs and clearly labelled offline
fixtures, not completed instructor cloud evidence or passing baselines.
Complete the [final check before the workshop](../../pre-work/technical-setup.md#final-check-before-the-workshop) before
advertising hands-on readiness.

## Versioned sources

- [v1.0.0 release](https://github.com/Azure/agentops/releases/tag/v1.0.0)
- [Stability and versioning policy](https://github.com/Azure/agentops/blob/v1.0.0/docs/stability.md)
- [Hosted tutorial: cloud execution and baseline semantics](https://github.com/Azure/agentops/blob/v1.0.0/docs/tutorial-hosted-agent.md)
- [Evaluation reference: execution, thresholds and azd boundaries](https://github.com/Azure/agentops/blob/v1.0.0/docs/evaluation.md)
- [Public evaluator names and mappings](https://github.com/Azure/agentops/blob/v1.0.0/docs/foundry-evaluation-sdk-built-in-evaluators.md)
- [Release source verification: cloud criteria](https://github.com/Azure/agentops/blob/v1.0.0/src/agentops/pipeline/cloud_runner.py)
- [Release source verification: cloud results and artifacts](https://github.com/Azure/agentops/blob/v1.0.0/src/agentops/pipeline/orchestrator.py)
- [Instructor result files](assets/evidence/README.md)
