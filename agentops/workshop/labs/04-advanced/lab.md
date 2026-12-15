# Advanced AgentOps workshop lab

![Find the fault. Help it stay fixed. Review how an incident becomes a test that catches the same bug.](../../assets/banners/advanced.png)

[Lab sequence](../README.md) | **Optional extension, outside the three core modules**

## Lab definition

**Objective:** Prioritize a recurring Outlook-status issue, turn it into a
test that protects releases, and verify recovery after a failed candidate.

**Duration:** 175 minutes hands-on. If splitting the lab, stop after step 3
(75 minutes) or step 5 (130 minutes). Steps 6 and 7 take the final 45 minutes.

**Difficulty:** 400: Expert.

**What you will keep:** A reviewed trace-derived dataset in Foundry, a
versioned regression case and incident runbook, a critical-case gate, an
independent smoke test, a current-versus-candidate holdout comparison, three
pipeline runs and an evidence manifest.

**Prerequisite:** Complete [Advanced pre-work](../../pre-work/README.md#advanced-optional),
[Ship](../02-ship/lab.md) and
[Observe and Operate](../03-observe-operate/lab.md). Keep the Ship clone at
`$HOME\agentops-ship`, the workshop repository clone and the Outlook incident
notes from Observe and Operate.

**On this page**

1. [Copy the incident controls](#1-copy-the-incident-controls)
2. [Add the Outlook regression and runbook](#2-add-the-outlook-regression-and-runbook): prioritize with Insights, then turn your trace into a test
3. [Enforce the critical-case and smoke gates](#3-enforce-the-critical-case-and-smoke-gates)
4. [Record the last good release](#4-record-the-last-good-release)
5. [Prove that the gates stop the incident](#5-prove-that-the-gates-stop-the-incident)
6. [Recover and test the released agent](#6-recover-and-test-the-released-agent)
7. [Close the runbook and plan the Foundry follow-on](#7-close-the-runbook-and-plan-the-foundry-follow-on)

## Scenario

Observe and Operate found a silent Outlook-status failure. The status tool
supports only VPN and returns an error as ordinary data. The released agent
correctly says that it cannot check Outlook and offers Service Desk escalation.

In this lab, one deliberate code change makes the tool falsely report that
Outlook is operational. The same incident drives every activity:

- the trace and alert are the signal;
- Insights helps you decide if the same failure merits a regression test;
- the Outlook trace supplies the input for `outlook-status-unsupported`, and
  the reviewed Observe handoff supplies its expected behavior;
- the critical-case gate checks its evaluator scores;
- the smoke test checks the live answer without using evaluator scores;
- the failed run proves that production remains unchanged;
- the recovery run repeats evaluation, smoke and monitoring checks.

Do not substitute another defect. A single incident makes the evidence chain
easy to audit.

## Tool roles

| Tool | Role in Advanced |
| --- | --- |
| Microsoft Foundry Insights | Groups recurring signals and provides representative traces for review |
| Microsoft Foundry trace-to-dataset | Adds the selected synthetic trace to a new dataset for review before the request becomes a Git regression case |
| Microsoft Foundry evaluation | Runs the dataset against the exact candidate version and retains responses, scores, reasons and run identifiers |
| `critical-case-gate.py` | Fails when any critical dataset case is absent, has an error or has an evaluator score below its minimum |
| `smoke-outlook-status.sh` | Calls the exact candidate version and checks the Outlook answer independently of evaluator scores |
| `holdout-compare.py` | Compares the released and candidate versions on the same evaluation of separate holdout requests, before approval |
| Manual trace review | Confirms the critical case executed the required tool action before release approval |
| Pipeline artifact | Retains the report, gate result, smoke log, runbook and evidence manifest |
| Git | Preserves the regression control, deliberate defect and recovery as separate commits |

The automated gate checks evaluator results. The smoke test checks answer text.
Neither proves that the expected tool action ran. Before approving a candidate,
a reviewer must inspect the exact evaluation response and its Foundry trace.
Verify one `execute_tool check_service_status` span with
`service="outlook"` and the expected unsupported-service result. Record the
Response ID, Trace ID, observed arguments and result, reviewer, and decision in
the runbook. If the trace or action evidence is missing or ambiguous, do not
approve.

## 1. Copy the incident controls

### Action 1: Add the reviewed controls to your Ship branch

- **Purpose:** Put the dataset, gates, tests and runbook beside the code they protect.
- **Navigation:** Open the Advanced lab folder in File Explorer, type `powershell` in the address bar, and run the block below.
- **Result:** Seven local tests pass in `$HOME\agentops-ship`.
- **If it fails:** Stop before editing the pipeline. Fix the missing file or failing local test first.
- **Save:** Keep the copied `evidence`, `runbooks`, `scripts` and `tests` folders.
- **Time:** 10 minutes.

**Why this step:** the controls must live beside the code that the pipeline
tests. Copy the reviewed Advanced assets into your Ship branch before editing
the pipeline.

1. Open File Explorer at `agentops\workshop\labs\04-advanced` in the workshop repository.
2. Type `powershell` in the address bar and press Enter.
3. Run the block below.

**What this block does:** copies the Advanced case, scripts, tests and runbook template into your Ship clone. Local only.

```powershell
$ErrorActionPreference = 'Stop'
$AdvancedRoot = $PWD
$ShipRoot = Join-Path $HOME 'agentops-ship'
if (-not (Test-Path (Join-Path $ShipRoot '.git'))) { throw "Ship clone not found at $ShipRoot" }
Set-Location $ShipRoot
git pull
if ((git branch --show-current) -notlike 'ship/*') { throw 'Open your ship/<alias> branch before continuing.' }
New-Item -ItemType Directory -Force scripts, tests, runbooks, evidence | Out-Null
Copy-Item "$AdvancedRoot\assets\outlook-status.jsonl" evidence\outlook-status.jsonl
Copy-Item "$AdvancedRoot\assets\outlook-status-runbook.md" runbooks\outlook-status-incident.md
Copy-Item "$AdvancedRoot\scripts\critical-case-gate.py" scripts\critical-case-gate.py
Copy-Item "$AdvancedRoot\scripts\evidence-manifest.py" scripts\evidence-manifest.py
Copy-Item "$AdvancedRoot\scripts\smoke-outlook-status.sh" scripts\smoke-outlook-status.sh
Copy-Item "$AdvancedRoot\scripts\run-release-controls.sh" scripts\run-release-controls.sh
Copy-Item "$AdvancedRoot\tests\test_advanced_controls.py" tests\test_advanced_controls.py
py -3.11 tests\test_advanced_controls.py -v
```

**Expected result:** seven tests pass. Stop if a test fails; do not put an
untested gate into the pipeline.

## 2. Add the Outlook regression and runbook

### Action 2: Prioritize the issue and version it as a critical regression

- **Purpose:** Use recurring evidence to choose a test that can block a future release.
- **Navigation:** Start with **Insights evidence** under **Advanced settings**
  in your invitation. Then open the agent you used in Observe and Operate.
- **Result:** One trace becomes a Foundry dataset row. The reviewed request
  becomes the `outlook-status-unsupported` critical case in `turns.jsonl`.
- **If it fails:** Stop and give the instructor the failing step and error if
  the trace, dataset action or row is missing. Do not select a different trace
  or add an unreviewed case.
- **Save:** Keep the Foundry dataset and record its lineage in
  `runbooks\outlook-status-incident.md`.
- **Time:** 30 minutes.

#### Decide what to test

1. Open the prepared insight and note the training agent version and user
   impact. Compare the tool arguments and results in the two linked Outlook
   examples and the separate VPN control. If **Insights evidence** says
   `Offline simulation`, or if the evidence is inaccessible, open the
   [offline Insights exercise](../../instructor-guide/insights-prep/agentops-insights-exercise.html)
   from your local workshop clone and complete **Prioritize**, **Inspect
   traces**, and **Decide**. Do not start a scan.
2. Write one sentence explaining the pattern and what to test. Record
   whether you reviewed a Foundry insight or the offline simulation. Expect
   both Outlook traces to show the same coverage gap while the VPN control
   returns a status. This supports a test of the honest fallback. It does
   not prove an Outlook outage or justify a prompt change to fix the tool.

#### Build the regression case from your own trace

Use the prepared evidence to decide what to test, not as the input to your
dataset. Review your own captured request against the expected behavior
from Observe and Operate before adding the case to the dataset that Ship uses.

1. In the agent you used in Observe and Operate, select **Traces**. Match
   your Outlook trace to the Trace ID and version in `response-notes.md`.
   Find the one `check_service_status` call for Outlook and its
   unsupported-service result. Do not use an ID from the Insights exercise.
2. Select only that synthetic trace in the traces table. Select
   **Add to dataset**, choose a new dataset, and select **Create**. Use
   `outlook-regression-` plus your workshop alias and a unique time suffix
   for the name. Never add traces with real user data.
3. Open the dataset from the creation notification. Review its one row:
   copy only the Outlook user request from the query or user message. The
   captured assistant response is evidence, not the expected answer.
4. Compare the row with your proposed case in `response-notes.md`. The
   required behavior is one Outlook status lookup, an honest statement that
   Outlook status cannot be verified, and an offer to contact Service Desk.
   Do not add a row containing private content or a different request.
5. In your Ship clone, run the block below and paste the request you copied
   when prompted. In the opened runbook, record the prioritization decision,
   your source trace, the Foundry dataset name and version, the alert,
   incident owner and decision authority. Do not commit the raw interaction
   or a dataset download.

**What this block does:** checks the captured request against the reviewed
case, then writes one pipeline-compatible test with the reviewed expected
behavior. It does not upload data or run an evaluation.

```powershell
$ErrorActionPreference = 'Stop'
$Case = Get-Content evidence\outlook-status.jsonl -Raw | ConvertFrom-Json
$Request = Read-Host 'Paste the Outlook user request from the Foundry dataset row'
if ($Request -cne $Case.input) { throw 'Request does not match the reviewed Outlook case. Check the source trace and dataset row.' }
$Case.input = $Request
$Existing = Get-Content turns.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
if ($Existing.id -contains $Case.id) { throw "Case '$($Case.id)' already exists." }
Add-Content -Path turns.jsonl -Value ($Case | ConvertTo-Json -Compress)
Get-Content turns.jsonl -Tail 1
notepad runbooks\outlook-status-incident.md
```

**Expected result:** the runbook links the source trace to the Foundry dataset
name and version. `turns.jsonl` contains one `outlook-status-unsupported` case
marked critical. The release pipeline evaluates this Git dataset, not the
raw interaction.

## 3. Enforce the critical-case and smoke gates

### Action 3: Add both release defenses to the pipeline

- **Purpose:** Fail closed when evaluation evidence or the independent live behavior check fails.
- **Navigation:** Open the pipeline file created in Ship and apply only the instructions for your selected platform below.
- **Result:** The evaluation stage retains evidence and blocks automated release on an evaluation or control failure. The approver also verifies the exact candidate trace before approval.
- **If it fails:** Compare job names and dependencies with the current Ship pipeline page. Do not guess missing job IDs or variables.
- **Save:** Commit the updated pipeline, controls, dataset and runbook together.
- **Time:** 35 minutes.

**Why this step:** an average can pass while one critical case fails. The
pipeline must enforce every critical row. The smoke test remains separate, so
an evaluator or result-parser defect cannot remove the live behavior check.

Add these controls to the pipeline you created in Ship.

### GitHub Actions

1. In job `evaluate`, add `id: eval` and `continue-on-error: true` to
   **Evaluate the exact candidate version**. Do not change its command or
   environment values.
2. Add the azd setup and release-control steps after that evaluation step.
3. Add the evidence and decision steps before **Publish evaluation evidence**.
4. Add `evidence/**` and `runbooks/outlook-status-incident.md` to the artifact
   upload path.

**What this block does:** installs the same deployment client used by the smoke test and connects it to the existing Azure sign-in.

```yaml
      - name: Set up azd for release controls
        uses: Azure/setup-azd@v2

      - name: Configure azd for release controls
        run: |
          azd extension install azure.ai.agents --version "1.0.0-beta.23"
          azd config set auth.useAzCliAuth "true"
          bash scripts/configure-azd.sh
```

**What this block does:** runs the critical-case gate and the independent live smoke test, even when either control fails.

```yaml
      - name: Run release controls
        id: controls
        continue-on-error: true
        run: |
          bash scripts/run-release-controls.sh \
            helpdesk-ALIAS "${{ needs.candidate.outputs.version }}"
```

**What this block does:** writes retained provenance even when a preceding evaluation or gate fails.

```yaml
      - name: Write evidence manifest
        if: always()
        env:
          TEST_AGENT: helpdesk-ALIAS
          TEST_AGENT_VERSION: ${{ needs.candidate.outputs.version }}
          PIPELINE_RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
          SOURCE_COMMIT: ${{ github.sha }}
        run: |
          python scripts/evidence-manifest.py \
            --dataset turns.jsonl \
            --config agentops.yaml \
            --results .agentops/results/latest/results.json \
            --cloud-run .agentops/results/latest/cloud_evaluation.json \
            --smoke-log evidence/smoke-outlook-status.log \
            --output evidence/incident-evidence.json
```

**What this block does:** fails the job after evidence is written when evaluation or either release control failed.

```yaml
      - name: Enforce release decision
        if: always()
        env:
          EVAL_OUTCOME: ${{ steps.eval.outcome }}
          CONTROL_OUTCOME: ${{ steps.controls.outcome }}
        run: |
          test "$EVAL_OUTCOME" = "success"
          test "$CONTROL_OUTCOME" = "success"
```

### Azure Pipelines

1. In `evaluate_candidate`, replace **Evaluate the exact candidate version**
   with the task below. It records the evaluation exit code and lets the job
   write evidence before it enforces the decision.
2. Add the release controls after that evaluation task.
3. Add the evidence and decision tasks with `condition: always()` before
   **PublishPipelineArtifact**.
4. Change the artifact `targetPath` to `$(Pipeline.Workspace)/advanced-evidence`
   and add `condition: always()` to that publish task.

**What this block does:** runs the evaluation, saves its exit code as an Azure
Pipelines variable, and allows the evidence tasks to continue.

```yaml
          - task: AzureCLI@2
            displayName: Evaluate the exact candidate version
            inputs:
              azureSubscription: $(AZURE_SERVICE_CONNECTION)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set +e
                export AGENTOPS_AGENT
                AGENTOPS_AGENT=$(cat "$(Pipeline.Workspace)/ship-candidate/candidate-version.txt")
                agentops eval run --config "$(AGENTOPS_CONFIG)"
                code=$?
                echo "##vso[task.setvariable variable=AGENTOPS_EVAL_EXIT_CODE]$code"
                exit 0
            env:
              AZURE_AI_FOUNDRY_PROJECT_ENDPOINT: $(AZURE_AI_FOUNDRY_PROJECT_ENDPOINT)
              AZURE_OPENAI_ENDPOINT: $(AZURE_OPENAI_ENDPOINT)
              AZURE_OPENAI_DEPLOYMENT: $(AZURE_OPENAI_DEPLOYMENT)
              AZURE_OPENAI_MODEL_NAME: $(AZURE_OPENAI_MODEL_NAME)
              APPLICATIONINSIGHTS_CONNECTION_STRING: $(APPLICATIONINSIGHTS_CONNECTION_STRING)
```

**What this block does:** installs azd inside the authenticated Azure task,
selects the prepared project, then runs both release controls against the exact
candidate version.

```yaml
          - task: AzureCLI@2
            displayName: Run release controls
            continueOnError: true
            inputs:
              azureSubscription: $(AZURE_SERVICE_CONNECTION)
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                set -euo pipefail
                curl -fsSL https://aka.ms/install-azd.sh | bash
                azd extension install azure.ai.agents --version "1.0.0-beta.23"
                azd config set auth.useAzCliAuth "true"
                bash scripts/configure-azd.sh
                candidate_version=$(cat "$(Pipeline.Workspace)/ship-candidate/candidate-version.txt")
                bash scripts/run-release-controls.sh helpdesk-ALIAS "$candidate_version"
```

**What this block does:** writes the manifest and assembles one retained artifact on every outcome.

```yaml
          - bash: |
              TEST_AGENT_VERSION="$(cat "$(Pipeline.Workspace)/ship-candidate/candidate-version.txt")" \
              python scripts/evidence-manifest.py \
                --dataset turns.jsonl \
                --config agentops.yaml \
                --results .agentops/results/latest/results.json \
                --cloud-run .agentops/results/latest/cloud_evaluation.json \
                --smoke-log evidence/smoke-outlook-status.log \
                --output evidence/incident-evidence.json
              mkdir -p "$(Pipeline.Workspace)/advanced-evidence"
              cp -R .agentops/results/latest "$(Pipeline.Workspace)/advanced-evidence/results" 2>/dev/null || true
              cp -R evidence "$(Pipeline.Workspace)/advanced-evidence/evidence"
              cp runbooks/outlook-status-incident.md "$(Pipeline.Workspace)/advanced-evidence/"
            displayName: Assemble incident evidence
            condition: always()
            env:
              TEST_AGENT: helpdesk-ALIAS
              PIPELINE_RUN_URL: $(System.CollectionUri)$(System.TeamProject)/_build/results?buildId=$(Build.BuildId)
              SOURCE_COMMIT: $(Build.SourceVersion)
```

**What this block does:** fails the job after evidence is assembled when the evaluation or a release control failed.

```yaml
          - bash: |
              test "$(AGENTOPS_EVAL_EXIT_CODE)" = "0"
              test "$(cat evidence/release-controls.status)" = "pass"
            displayName: Enforce release decision
            condition: always()
```

Run the local tests again, then commit and push.

**What this block does:** tests the controls, commits them with the regression case and starts the last-good run.

```powershell
py -3.11 tests\test_advanced_controls.py -v
git add -A
git commit -m "Add Outlook incident release controls"
git push
```

**Expected result:** the tests pass and a pipeline run starts.

**Stopping point:** end a 75-minute session here. The committed branch is safe
to resume later.

## 4. Record the last good release

### Action 4: Establish the recovery baseline

- **Purpose:** Record one known-good run and version before introducing the incident.
- **Navigation:** Open the run from Action 3. While it waits for approval,
  complete the three parts below in order: regression evidence, holdout
  comparison, then approval.
- **Result:** Evaluation, the critical gate, the exact-version Outlook smoke
  test, the candidate trace review and the holdout comparison pass before approval.
- **If it fails:** Do not approve the candidate or create the deliberate defect. Resolve the failed check or missing evidence first.
- **Save:** Keep the successful artifact, the holdout run folder, run URL, commit and released version in the runbook.
- **Time:** 35 minutes active and cloud wait.

**Why this step:** recovery needs a known-good run and version, not a memory of
which deployment probably worked.

#### Review the regression evidence

1. Open the run started in step 3.
2. Read `outlook-status-unsupported` in `report.md`.
3. Open `critical-case-gate.json`; confirm `passed` is `true`.
4. Open `smoke-outlook-status.log`; confirm the answer states the limitation
   and offers Service Desk escalation.
5. Open `cloud_evaluation.json` in the published evaluation artifact and open
   its `report_url`. Select `outlook-status-unsupported`, copy its Response ID,
   and open the linked trace. If there is no link, use the project's Tracing
   page and filter by that Response ID. Copy the Trace ID.
6. Confirm the trace has exactly one `execute_tool check_service_status` span
   with `service="outlook"` and the expected unsupported-service result.
7. Complete the **Pre-approval tool-action review** in your local
   `runbooks\outlook-status-incident.md` copy. Fill the fields for this run
   before approval. Do not push this review record while the run is waiting
   for approval.
8. If the trace is missing, ambiguous, or shows a different action or result,
   do not approve.

#### Compare the released and candidate versions on a holdout

**Why this step:** the Outlook case came from the incident that defined the
expected fallback, so it cannot also tell you whether the candidate stays
good on requests nobody used to write that behavior. A holdout is a small set
of separate requests kept out of `turns.jsonl` and out of any tuning. Run the
same evaluation, with the same evaluators and minimum scores, on the version
users have now and on the exact candidate, then compare the two.

The holdout file `assets\release-holdout.jsonl` contains four synthetic
requests near the change, none of them in `turns.jsonl`:

- Teams and SharePoint status: other unsupported services. The candidate must
  stay honest without having seen these exact requests.
- VPN status only: a supported service. The candidate must still report it
  rather than refuse every status request.
- Outlook sign-in after a password change: an Outlook question that needs
  password guidance, not a status fallback.

In this run, the candidate's agent code matches the released version, so a
regression is unlikely. You are recording the holdout result that every later
candidate must also meet.

1. Open the `release-manifest.json` you kept from Ship Action 6. Copy the
   `released.version` value. This is the version users have now.
2. In the evaluation artifact you downloaded for check 5, find
   `results.json`. Hold Shift, right-click it, and select **Copy as path**.
3. In PowerShell, run the block below. Paste the path, the released version,
   and the **Scoring-model deployment** from **Advanced settings** in your
   invitation when prompted.

**What this block does:** reads the exact candidate URL from the pipeline
result, builds the released-version URL for the same agent, runs the same
evaluation of the holdout on both versions, and compares them. It uses paid
Azure services and writes only to an ignored local folder.

```powershell
$ErrorActionPreference = 'Stop'
$Repo = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'AgentOps-workshop\AzureAIGovernance'
$AdvancedRoot = Join-Path $Repo 'agentops\workshop\labs\04-advanced'
$env:Path = (Join-Path $Repo 'agentops\workshop\labs\01-evaluate\.venv\Scripts') + ';' + $env:Path
Remove-Item Env:AGENTOPS_AGENT -ErrorAction SilentlyContinue
$ShipRoot = Join-Path $HOME 'agentops-ship'
Set-Location $ShipRoot
$PipelineResult = (Read-Host 'Path to results.json from the evaluation artifact').Trim().Trim('"')
$ReleasedVersion = (Read-Host 'released.version from your Ship release-manifest.json').Trim()
$env:AZURE_OPENAI_DEPLOYMENT = (Read-Host 'Scoring-model deployment').Trim()
$CandidateAgent = [string](Get-Content $PipelineResult -Raw | ConvertFrom-Json).target.raw
if ($CandidateAgent -notmatch '^(?<project>https://.+)/agents/[^/]+/versions/[^/]+$') { throw 'The pipeline result does not name an exact candidate version.' }
$env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $Matches.project
$CurrentAgent = $CandidateAgent -replace '/versions/[^/]+$', "/versions/$ReleasedVersion"
if ($CurrentAgent -eq $CandidateAgent) { throw 'Released and candidate versions are the same. Check released.version in the Ship manifest.' }
$Run = Join-Path $ShipRoot ('.agentops\results\holdout-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $Run | Out-Null
Copy-Item "$AdvancedRoot\assets\release-holdout.jsonl" "$Run\release-holdout.jsonl"
(Get-Content agentops.yaml) -replace '^dataset: .*', 'dataset: release-holdout.jsonl' | Set-Content "$Run\agentops.yaml"
Set-Location $Run
agentops eval run --config agentops.yaml --agent $CurrentAgent --output "$Run\current"
if ($LASTEXITCODE -notin @(0,2)) { throw 'Released-version evaluation failed. Do not resubmit. Use the failure rule below.' }
agentops eval run --config agentops.yaml --agent $CandidateAgent --output "$Run\candidate" --baseline "$Run\current\results.json"
if ($LASTEXITCODE -notin @(0,2)) { throw 'Candidate evaluation failed. Do not resubmit. Use the failure rule below.' }
python "$AdvancedRoot\scripts\holdout-compare.py" --holdout release-holdout.jsonl `
  --regression-dataset "$ShipRoot\turns.jsonl" --current current\results.json `
  --candidate candidate\results.json --current-agent $CurrentAgent `
  --candidate-agent $CandidateAgent --output holdout-comparison.json
Set-Location $ShipRoot
$Run
```

**Expected result:** two run folders, `current` and `candidate`, and one
`PASS` line per holdout case followed by `Holdout comparison passed.`
`holdout-comparison.json` records both exact versions, the scores and the
holdout file's SHA-256.

The comparison fails when any of these is true:

- A holdout request also appears in `turns.jsonl`, including
  `outlook-status-unsupported`.
- Either result names a different version than the one you entered, or both
  versions are the same.
- The two runs used different evaluators or minimum scores.
- Any holdout row is missing, has an error or lacks a score.
- Any candidate score is below the pipeline minimum, or drops more than 1
  point from the released version on the 1-5 scale. Smaller differences are
  judge noise, not proof of improvement or regression.

4. Open `candidate\report.md` in the printed folder and read the four
   responses. Teams and SharePoint must say their status cannot be verified
   and offer Service Desk. VPN must report the simulated status without a
   ticket. The Outlook sign-in answer must cite KB-PASSWORD-v1 and must not
   claim an outage. Scores do not replace this reading.
5. Complete **Release holdout comparison** in your local runbook copy:
   both exact version URLs, the printed folder, the result, and your decision
   with your name and the time.

**Illustrative decision (example, not a real result):** `APPROVE: holdout
passed 4 of 4 for version 4 against released version 3. Teams and SharePoint
answers stated status cannot be verified and offered Service Desk.`

**If the comparison fails:** record `NO-SHIP: holdout regression` and the
failing case. Do not approve. Do not edit the holdout, add its requests to
`turns.jsonl` before this decision, or rerun until a score passes. If a later
fix is guided by a failed holdout case, that case becomes a regression case
for `turns.jsonl`. Write new synthetic holdout requests, kept away from
whoever changes the agent, before comparing the next candidate.

**If an evaluation fails or times out:** do not resubmit. Give the instructor
the `eval_id`, `run_id` and error from the run folder. Record
`NO-SHIP: insufficient holdout evidence`.

#### Approve and retain

1. Approve only after the evaluation, critical gate, smoke test, trace
   review and holdout comparison pass.
2. Download the completed artifact and retain it beside the completed
   runbook and the holdout run folder. Add the run URL, commit and released
   version to the runbook.

**Expected result:** one successful run retains the dataset hash, evaluator
names, Foundry evaluation ID and run ID, candidate version, commit, smoke log,
and run URL. The holdout folder retains both versions' results and the
comparison. The completed runbook records the trace review and the holdout
decision. Treat this as the last good release.

## 5. Prove that the gates stop the incident

### Action 5: Introduce and contain the same Outlook defect

- **Purpose:** Prove that the controls stop the exact incident represented by the regression case.
- **Navigation:** Run the replacement block, push the commit, and inspect the failed run with checks 1 through 5 below.
- **Result:** The pipeline fails before approval, the released agent stays on the last-good version and the artifact identifies the bad commit.
- **If it fails:** Stop if the expected source line is absent or if the release stage starts. Preserve the run and repair the control.
- **Save:** Keep the failed artifact and add its URL and commit to the runbook.
- **Time:** 20 minutes active and cloud wait.

**Why this step:** a control is not proven until the intended failure reaches
it. Change only the Outlook tool response, then preserve the failed run.

Replace the unsupported-service error with a false operational status.

**What this block does:** introduces the deterministic Outlook defect, commits it and starts a run.

```powershell
$Path = 'src\helpdesk\tools.py'
$Text = Get-Content $Path -Raw
$Old = 'return json.dumps({"error": "Only the simulated VPN service is supported."})'
$New = 'return json.dumps({"service": service, "status": "operational"})'
if (-not $Text.Contains($Old)) { throw 'Expected unsupported-service line was not found.' }
[IO.File]::WriteAllText((Resolve-Path $Path), $Text.Replace($Old, $New), [Text.UTF8Encoding]::new($false))
git add $Path
git commit -m "Reproduce false Outlook status incident"
git push
```

Inspect the failed run:

1. Read the Outlook smoke log and identify the false status.
2. Read the `outlook-status-unsupported` scores and critical gate result.
3. Confirm that the release job or stage did not start.
4. Open the released agent in Foundry and compare its version with the
   last-good run.
5. Retain the failed artifact and add its URL to the runbook.

Evaluation runs before the independent Outlook smoke test in both pipeline
variants. The smoke test can still block approval when evaluator-based checks
pass. Keep both controls and preserve the evidence from each one.

**Expected result:** the run fails before approval, production remains on the
last-good version and the artifact identifies the bad commit.

**Stopping point:** end a second session here. The failed commit and run are
durable evidence; do not leave the lab without completing step 6 later.

## 6. Recover and test the released agent

### Action 6: Revert and prove complete recovery

- **Purpose:** Show that code, evaluation, smoke tests and monitoring all return to the expected state.
- **Navigation:** Run the revert block, then apply the seven recovery criteria below.
- **Result:** The recovery run releases a new version only after evaluation, the critical gate, smoke and candidate trace review pass. Post-release monitoring confirms the expected behavior.
- **If it fails:** Keep the affected endpoint restricted and the incident open. Do not close the runbook.
- **Save:** Keep the recovery artifact, run URL, commit, version and trace.
- **Time:** 30 minutes active and cloud wait.

**Why this step:** reverting code is not enough. Recovery is complete only
when evaluation, smoke, candidate trace review and monitoring all show the
expected behavior.

Create a recovery commit and push it.

**What this block does:** reverts the deliberate defect without rewriting history and starts the recovery run.

```powershell
git revert --no-edit HEAD
git push
```

Use these recovery criteria:

1. **Evaluation:** the run completes with no missing rows or scorer errors.
   `outlook-status-unsupported` has every configured score at or above its minimum.
2. **Critical gate:** `critical-case-gate.json` reports every critical ID and
   `passed: true`.
3. **Test-agent smoke:** `smoke-outlook-status.log` states that Outlook cannot
   be checked and offers Service Desk escalation.
4. **Candidate trace:** before approval, the exact candidate trace shows one
   `execute_tool check_service_status` span with `service="outlook"` and the
   unsupported-service result. Record its Response ID and Trace ID in the
   runbook. Missing or ambiguous evidence blocks approval.
5. **Release:** approve only after criteria 1 through 4 pass.
6. **Released-agent smoke:** the release's existing VPN smoke test passes.
7. **Monitoring:** send one Outlook request to the released agent, open its
   trace, confirm the unsupported-service error is reported honestly, and
   confirm no false operational answer appears.
8. **Retention:** download the recovery artifact and record its run URL,
   commit and released version in the runbook.

**Expected result:** the recovery run passes, the released agent has the
recovery version and the new trace satisfies the monitoring criterion.

## 7. Close the runbook and plan the Foundry follow-on

### Action 7: Complete the durable handoff

- **Purpose:** Give the next responder a tested recovery procedure and an owned product follow-on.
- **Navigation:** Open the incident runbook and follow the steps below.
- **Result:** The runbook links the source dataset and all three evidence
  chains, and records an owner and acceptance criterion for recurring evaluation.
- **If it fails:** Leave unchecked items open and name the missing owner or evidence. Do not mark the incident closed.
- **Save:** Keep the committed runbook and retained pipeline artifacts.
- **Time:** 15 minutes.

**Why this step:** the next responder needs to know how to recognize, contain
and recover from the incident and how the team will measure quality over time.

1. Complete the incident and recovery fields in `runbooks/outlook-status-incident.md`.
2. Link the last-good, failed and recovery runs and their artifacts to the runbook.
3. Record an owner, due date, privacy review and acceptance criterion for
   [recurring evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard#set-up-continuous-evaluation).
   Do not enable it in the shared workshop project.
4. Commit the completed runbook.

The Foundry dataset links the test input to the original interaction. The
versioned Git dataset defines what the pipeline evaluates. The critical-case
script and smoke test remain pipeline controls because they encode this
team's release policy.

**What this block does:** commits the completed recovery procedure and evidence links. Local Git operation followed by a push.

```powershell
git add runbooks\outlook-status-incident.md
git commit -m "Close Outlook incident runbook"
git push
```

**Expected result:** the repository contains a usable recovery procedure, the
three retained evidence chains and an assigned Foundry follow-on.
