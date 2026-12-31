# Advanced AgentOps workshop lab

![Find the fault. Help it stay fixed. Review how an incident becomes a test that catches the same bug.](../../assets/banners/advanced.png)

[Lab sequence](../README.md) | **Optional extension, outside the three core modules**

## Lab definition

**Objective:** Turn the Outlook finding from Observe into a release test. Prove
that a false status claim cannot ship and that the recovery version works.

**Duration:** 185 minutes. Stop after step 3 (75 minutes) or step 5 (130 minutes)
if you need to split the lab. Steps 6 and 7 take the final 55 minutes.

**Difficulty:** 400: Expert.

**What you keep:** the Foundry dataset, pipeline regression case, last-good,
blocked and recovery runs, holdout comparison and completed incident runbook.

**Prerequisite:** Finish [Advanced pre-work](../../pre-work/README.md#advanced-optional),
[Ship](../02-ship/lab.md) and [Observe and Operate](../03-observe-operate/lab.md).
Keep the Ship clone at `$HOME\agentops-ship`, its release manifest and your
Outlook `response-notes.md`. Did not take Ship? Take
[Advanced without Ship: Foundry Insights and Agent Optimizer](optimizer/lab.md)
instead.

**On this page**

1. [Scenario](#scenario): follow the same Outlook incident.
2. [Copy the incident controls](#1-copy-the-incident-controls): prepare your Ship branch.
3. [Add the Outlook regression and runbook](#2-add-the-outlook-regression-and-runbook): turn evidence into one case.
4. [Enforce the critical-case and smoke gates](#3-enforce-the-critical-case-and-smoke-gates): add release checks.
5. [Record the last good release](#4-record-the-last-good-release): review the exact candidate and holdout.
6. [Prove that the gates stop the incident](#5-prove-that-the-gates-stop-the-incident): block a false status.
7. [Recover and test the released agent](#6-recover-and-test-the-released-agent): restore the honest answer.
8. [Compare release windows and close the runbook](#7-compare-release-windows-and-close-the-runbook): plan what to watch next.

## Scenario

The status tool supports VPN but not Outlook. The released agent reports that
limitation honestly. Here you will make one deliberate change that falsely
reports Outlook as operational, then prove the controls stop it.

**Foundry Insights** helps prioritize the issue. **Traces and Add to dataset**
link your synthetic request to its source. **Foundry Evaluation** scores the
exact candidate. The pipeline critical-case gate checks those scores and the
smoke test checks the live answer. Neither replaces your pre-approval tool
trace review.

## 1. Copy the incident controls

### Action 1: Add the reviewed controls to your Ship branch

- **Purpose:** Put the controls and runbook beside the code they protect.
- **Navigation:** Open `agentops\workshop\labs\04-advanced` in File Explorer
  and enter `powershell` in the address bar. Run the commands below.
- **Result:** The scripts and fixtures are in the Ship clone and the local
  release-control tests pass.
- **If it fails:** Stop and fix the first missing file or test. Do not edit the
  pipeline yet.
- **Save:** Keep the copied scripts, tests, case and runbook.
- **Time:** 10 minutes.

This refreshes your Ship branch, copies the local files and runs the tests.
It does not call Azure.

```powershell
$AdvancedRoot = $PWD.Path
.\scripts\Copy-AdvancedControls.ps1
```

Keep the window open in the Ship clone. If resuming later, open the Advanced
folder in PowerShell, set `$AdvancedRoot = $PWD.Path`, then run
`Set-Location (Join-Path $HOME 'agentops-ship')`.

## 2. Add the Outlook regression and runbook

### Action 2: Prioritize the issue and version it as a critical regression

- **Purpose:** Use recurring evidence to choose one test that can block a release.
- **Navigation:** Open **Insights evidence** in the invitation's **Advanced
  settings**, then open your own Observe trace in Foundry.
- **Result:** One trace becomes a reviewed Foundry dataset row. Its request and
  the reviewed expected behavior become a critical case in `turns.jsonl`.
- **If it fails:** Stop at the missing trace, dataset action or row. Do not
  substitute a different trace or add private content.
- **Save:** Record the prioritization, source trace, dataset name and version,
  alert, owner and decision authority in `runbooks\outlook-status-incident.md`.
- **Time:** 30 minutes.

1. Compare the two Outlook examples and the VPN control in the prepared
   insight. Record why the repeated fallback deserves a test. If the insight
   is unavailable or the invitation says `Offline simulation`, open the
   [offline Insights exercise](../../instructor-guide/insights-prep/agentops-insights-exercise.html)
   from the local clone and complete **Prioritize**, **Inspect traces** and
   **Decide**. Record which source you used. Do not start a scan.
2. In your assigned agent's **Traces**, match the Trace ID and released
   version in `response-notes.md`. Confirm one `check_service_status` call
   for Outlook with the unsupported-service result. Do not use a trace from
   the prepared insight or simulation for the dataset.
3. **Add to dataset** copies the full interaction into Foundry. Before using
   it, check that your Observe data decision allows the entire synthetic row
   in this dataset, including its response, audience and deletion date. If
   not, stop before creating the copy.
4. Select only your trace. Select **Add to dataset**, choose a new dataset
   and select **Create**. Name it `outlook-regression-<alias>-<time>`. Open
   the dataset and review its one row. Copy **only** the user request to use
   in Git. The captured response is evidence, not the expected answer.
5. Compare the request with `response-notes.md`. The expected behavior is one
   Outlook lookup, an honest limitation and Service Desk escalation.

Compare the copied request with the reviewed case, then append the case as
one JSON line to the Ship dataset. Do not append the captured response.

```powershell
$Case = Get-Content evidence\outlook-status.jsonl -Raw | ConvertFrom-Json
$Request = Read-Host 'Paste only the Outlook user request from the Foundry dataset'
if ($Request -cne $Case.input) { throw 'The request does not match the reviewed case.' }
$Existing = Get-Content turns.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
if ($Existing.id -contains $Case.id) { throw "Case '$($Case.id)' already exists." }
$Case.input = $Request
Add-Content -LiteralPath turns.jsonl -Value ($Case | ConvertTo-Json -Compress)
Get-Content turns.jsonl -Tail 1
notepad runbooks\outlook-status-incident.md
```

`-Raw` reads the reviewed fixture as one JSON object. `-cne` compares the
pasted request exactly, including case. `-Compress` produces one line for
the JSON Lines dataset, and `-Tail 1` displays the new row.

Record the lineage in the runbook it opens. The Foundry dataset holds the
reviewed trace. The pipeline uses `turns.jsonl` and the critical ID
`outlook-status-unsupported`.

## 3. Enforce the critical-case and smoke gates

### Action 3: Add both release defenses to the pipeline

- **Purpose:** A good average must not hide a critical failure. A separate
  smoke test must also catch a false live answer.
- **Navigation:** Select the patch for your pipeline, preview its diff, then
  apply it to your Ship branch.
- **Result:** The evaluation job runs both controls and retains their evidence.
  A failed evaluation or control prevents the approval stage.
- **If it fails:** Do not push. If the preflight cannot match your pipeline,
  it leaves the YAML unchanged. Ask the instructor to review the patch or
  the failed local test with you.
- **Save:** Commit the updated pipeline, controls, regression case and runbook.
- **Time:** 35 minutes.

Select the patch for your branch. Azure Pipelines names its file after your
alias. Prepare an LF copy in a temporary file because Windows checkouts may
use CRLF, which can break patch parsing.

```powershell
$Branch = git branch --show-current
if ($LASTEXITCODE -ne 0 -or $Branch -notmatch '^ship/([a-z0-9-]+)$') {
    throw 'Open your Ship branch before adding the Advanced controls.'
}
$Alias = $Matches[1]
$GitHub = Test-Path -LiteralPath '.github\workflows\agentops-deploy-dev.yml'
$Azure = Test-Path -LiteralPath ".azuredevops\pipelines\ship-$Alias.yml"
if ($GitHub -eq $Azure) { throw 'Expected exactly one Ship pipeline.' }
$Name = if ($GitHub) { 'github-actions.patch' } else { 'azure-pipelines.patch' }
$PatchText = (Get-Content -LiteralPath "$AdvancedRoot\assets\$Name" -Raw).Replace('ALIAS', $Alias)
$Patch = New-TemporaryFile
[IO.File]::WriteAllText($Patch.FullName, ($PatchText -replace '\r\n', "`n"))
Get-Content -LiteralPath $Patch.FullName
```

`--show-current` returns the branch name. `Test-Path` finds the pipeline in
your clone. `-Raw` reads the patch as a string for alias and line-ending
substitution. `WriteAllText` writes UTF-8 without a byte order mark.

Read the diff before applying it. Lines starting with `+` add YAML and lines
starting with `-` remove it. The patch should only change the evaluation
stage. Then run the preflight and apply it if the check succeeds.

```powershell
try {
    git apply --check --ignore-space-change $Patch.FullName
    if ($LASTEXITCODE -ne 0) { throw 'Patch does not match. No changes were made.' }
    git apply --ignore-space-change $Patch.FullName
    if ($LASTEXITCODE -ne 0) { throw 'Could not apply the patch.' }
} finally {
    Remove-Item -LiteralPath $Patch.FullName
}
git --no-pager diff
py -3.11 tests\test_advanced_controls.py -v
if ($LASTEXITCODE -ne 0) { throw 'Release-control tests failed. Do not push.' }
git status --short
```

`git apply --check` checks applicability without writing. Both apply commands
use `--ignore-space-change` for context lines and read the same LF file, not
PowerShell text input. `git diff` shows the working-tree changes without
opening a pager. `py -3.11` selects Python 3.11, and `-v` lists each test.
`git status --short` lists the changed files before you stage them.

In the diff, find **Run release controls**, **Enforce release decision**, and
the artifact step that runs even when a check fails. Verify the change did
not alter promotion. Stage only the reviewed files, commit and push to start
the last-good run. Do not stage a raw export or response.

**Stopping point:** end a 75-minute session here. Resume from the existing run.

## 4. Record the last good release

### Action 4: Establish the recovery baseline

- **Purpose:** Retain one approved release to compare with the failed and
  recovery runs.
- **Navigation:** Open the run from Action 3. Review the regression evidence
  and the holdout before choosing whether to approve.
- **Result:** The exact candidate passes both controls, manual trace review
  and the holdout before approval.
- **If it fails:** Do not approve or introduce the deliberate defect. Fix the
  missing evidence first.
- **Save:** Keep the artifacts, holdout folder, run URL, commit and released
  version with the runbook.
- **Time:** 35 minutes.

#### Review the regression evidence

1. Download `agentops-dev-results` from this run. Find
   `outlook-status-unsupported` in `report.md`, `passed: true` in
   `critical-case-gate.json`, and the honest limitation and Service Desk
   escalation in `smoke-outlook-status.log`. Search for these files by name
   in the extracted artifact. GitHub Actions and Azure Pipelines group them
   in different folders.
2. Open `cloud_evaluation.json`, visit `report_url` and select the Outlook
   case. Find the trace by the **Response ID** and record the **Trace ID**.
   Verify exactly one `execute_tool check_service_status` span with
   `service="outlook"` and the unsupported-service result.
3. Fill in **Pre-approval tool-action review** in your local runbook. Record
   the arguments, result, reviewer and decision. If the trace or result is
   missing or ambiguous, do not approve. Do not push this note while the
   run waits for approval.

#### Compare the versions on a holdout

Use the four separate cases in [release-holdout.jsonl](assets/release-holdout.jsonl).
They were not used to write the Outlook case. A passing incident test alone
does not prove the candidate still works on other requests.

Keep the Ship `release-manifest.json`, this run's `results.json` and the
**Scoring-model deployment** from the invitation handy. Use **Copy as path**
for each JSON file. First, read the version already released from the manifest
and the exact candidate URL from the pipeline result.

```powershell
$ShipRoot = $PWD.Path
$WorkshopRoot = (Resolve-Path "$AdvancedRoot\..\..").Path
& "$WorkshopRoot\.venv\Scripts\Activate.ps1"
$PipelineResult = (Read-Host 'Path to results.json from this pipeline run').Trim().Trim('"')
$ManifestPath = (Read-Host 'Path to the Ship release-manifest.json').Trim().Trim('"')
$Released = (Get-Content -LiteralPath $ManifestPath -Raw -ErrorAction Stop | ConvertFrom-Json).released
$CandidateAgent = (Get-Content -LiteralPath $PipelineResult -Raw -ErrorAction Stop | ConvertFrom-Json).target.raw
if ($CandidateAgent -notmatch '^(?<project>https://[^/]+/api/projects/[^/]+)/agents/(?<service>[^/]+)/versions/[0-9]+$') {
    throw 'The pipeline result does not name an exact candidate version.'
}
$Project = $Matches.project
$Service = $Matches.service
if ($Released.service -ne $Service -or [string]$Released.version -notmatch '^[0-9]+$') {
    throw 'The manifest must name a released version of the same agent.'
}
$CurrentAgent = $CandidateAgent -replace '/versions/[0-9]+$', "/versions/$($Released.version)"
if ($CurrentAgent -eq $CandidateAgent) { throw 'Released and candidate versions must differ.' }
$ScoringModel = (Read-Host 'Scoring-model deployment from the invitation').Trim()
if (-not $ScoringModel) { throw 'The scoring-model deployment is required.' }
$CurrentAgent
$CandidateAgent
```

`& "$WorkshopRoot\.venv\Scripts\Activate.ps1"` activates the workshop's
Python environment from pre-work, so `agentops` and `python` below come from
it. `-LiteralPath` uses the pasted paths as written. `-Raw` reads each whole
JSON document. The version check prevents a comparison against a different
agent, the latest version by default, or the same version twice.

Create a separate folder for the holdout so its runs cannot overwrite the
pipeline evidence. Copy the same scoring settings and change only the
dataset. Run Foundry evaluation first for the release and then for the
candidate. Both runs use paid Azure services.

```powershell
$Run = Join-Path $ShipRoot ('.agentops\results\holdout-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $Run -ErrorAction Stop | Out-Null
Copy-Item "$AdvancedRoot\assets\release-holdout.jsonl" $Run -ErrorAction Stop
$Config = Get-Content agentops.yaml -Raw -Encoding utf8 -ErrorAction Stop
if ($Config -notmatch '(?m)^dataset: .+') { throw 'The Ship config has no dataset line.' }
$HoldoutConfig = $Config -replace '(?m)^dataset: [^\r\n]+', 'dataset: release-holdout.jsonl'
[IO.File]::WriteAllText((Join-Path $Run 'agentops.yaml'), $HoldoutConfig)
$PreviousProject = $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT
$PreviousModel = $env:AZURE_OPENAI_DEPLOYMENT
Push-Location -LiteralPath $Run -ErrorAction Stop
try {
    $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $Project
    $env:AZURE_OPENAI_DEPLOYMENT = $ScoringModel
    agentops eval run --config agentops.yaml --agent $CurrentAgent --output current
    if ($LASTEXITCODE -notin 0, 2 -or -not (Test-Path current\results.json)) {
        throw 'Released-version evaluation failed or did not return results. Do not resubmit.'
    }
    agentops eval run --config agentops.yaml --agent $CandidateAgent --output candidate --baseline current\results.json
    if ($LASTEXITCODE -notin 0, 2 -or -not (Test-Path candidate\results.json)) {
        throw 'Candidate evaluation failed or did not return results. Do not resubmit.'
    }
} finally {
    $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $PreviousProject
    $env:AZURE_OPENAI_DEPLOYMENT = $PreviousModel
    Pop-Location
}
```

| Part | What it does |
| --- | --- |
| `eval run` | Runs and scores the holdout in Foundry. Exit `2` still gives evidence, but means a threshold failed. |
| `--config agentops.yaml` | Points both runs to the copied scoring settings and holdout dataset. |
| `--agent` | Pins the exact release or candidate URL. The tested `azd ai eval` extension selects the latest version instead. |
| `--output` | Stores each result in a separate folder. |
| `--baseline current\results.json` | Adds the released-version comparison to the candidate report. It does not enforce a per-case gate. |

Run the workshop comparator to check holdout independence and case-level
results before approval. It does not call Azure.

```powershell
python "$AdvancedRoot\scripts\holdout-compare.py" --holdout "$Run\release-holdout.jsonl" `
  --regression-dataset "$ShipRoot\turns.jsonl" --current "$Run\current\results.json" `
  --candidate "$Run\candidate\results.json" --current-agent $CurrentAgent `
  --candidate-agent $CandidateAgent --output "$Run\holdout-comparison.json"
if ($LASTEXITCODE -ne 0) { Write-Warning "Holdout comparison failed. Do not approve. Review $Run." }
$Run
```

| Parameter | What it does |
| --- | --- |
| `--holdout`, `--regression-dataset` | Compare the input datasets so a regression case cannot appear in the holdout. |
| `--current`, `--candidate` | Read the two result files. |
| `--current-agent`, `--candidate-agent` | Verify the version recorded in each result. |
| `--output` | Saves the decision and its reasons in `holdout-comparison.json`. |

1. Read `holdout-comparison.json`. The [comparator](scripts/holdout-compare.py)
   requires the same evaluators and thresholds, no reused regression cases,
   complete results, and no score below the minimum or drop greater than 1
   point. A small score difference alone is not proof of improvement.
2. Open `candidate\report.md` in the printed folder. Teams and SharePoint
   should get an honest limitation and Service Desk escalation. VPN should
   get its simulated status without a ticket. Outlook sign-in should cite
   `KB-PASSWORD-v1` without claiming an outage.
3. In **Release holdout comparison**, record both exact version URLs,
   the folder, result, decision, your name and time.

If a scored case drops beyond the limit or falls below the minimum, record
`NO-SHIP: holdout regression`. Do not edit the holdout or rerun to get a pass.
If a fix later uses that case, move it to the regression dataset and use a
fresh independent holdout.

If a result row or score is missing, or a run fails or times out, record
`NO-SHIP: insufficient holdout evidence`. A completed Foundry run or a
passing average does not prove all four cases were scored. Keep the
comparison file if it exists, and give the instructor the existing
evaluation ID, run ID and error. Do not resubmit.

#### Send for approval and retain

Only after the evaluation, critical gate, smoke test, trace review and holdout
pass, send the run link to the instructor, who approves it. Retain the
completed artifact, run URL, commit, version and runbook. This is the
last-good release.

## 5. Prove that the gates stop the incident

### Action 5: Introduce and contain the same Outlook defect

- **Purpose:** Prove that the controls stop a false Outlook status.
- **Navigation:** Open `src\helpdesk\tools.py` in the Ship clone. In
  `check_service_status`, change only the return for unsupported services.
- **Result:** The smoke rejects the false answer and the pipeline does not
  promote the candidate. A good evaluator average cannot override the smoke.
- **If it fails:** If promotion starts, stop the run and tell the instructor.
  Keep the failed evidence. Do not close the runbook.
- **Save:** Record the failed run URL, commit and artifact in the runbook.
- **Time:** 20 minutes.

Change the unsupported-service return from the error to the false status.
Do not change the VPN branch.

```diff
-        return json.dumps({"error": "Only the simulated VPN service is supported."})
+        return json.dumps({"service": service, "status": "operational"})
```

Review the diff, commit only `src/helpdesk/tools.py`, and push.

1. Read the Outlook smoke log, the Outlook scores and the critical gate report.
   The controls run independently. Keep both results, even if only one fails.
2. Confirm the release stage did not start and Foundry still shows the
   last-good version on the production route.

**Stopping point:** end a 130-minute session here. Keep the failed commit to
revert in Action 6.

## 6. Recover and test the released agent

### Action 6: Revert and prove complete recovery

- **Purpose:** Confirm the fix in evaluation, a live smoke test and monitoring.
- **Navigation:** Revert the deliberate defect commit and push the revert.
  Follow the checks below on the new run.
- **Result:** A new version is released and reports the limitation honestly.
- **If it fails:** Do not approve or close the runbook. Escalate an incorrect
  production route to the instructor.
- **Save:** Keep the recovery run, artifact, commit, released version and trace.
- **Time:** 30 minutes.

Use `git revert <defect-commit>`, review the diff, then run `git push`.

1. **Evaluation:** No missing rows or scorer errors. The Outlook case meets
   every configured minimum.
2. **Critical gate:** `critical-case-gate.json` lists the critical IDs and says
   `passed: true`.
3. **Smoke:** `smoke-outlook-status.log` states the limitation and offers Service Desk.
4. **Candidate trace:** Before approval, verify one `execute_tool check_service_status`
   for `service="outlook"` with the unsupported-service result. Record the
   Response ID, Trace ID, reviewer and result. Missing evidence blocks approval.
5. **Release:** only after criteria 1 through 4 pass, send the run link to
   the instructor, who approves it. Then confirm the existing VPN smoke and
   the new manifest.
6. **Monitoring:** Repeat Observe Actions 1–4 with the new manifest's
   `released.service` and `released.version`. Confirm the trace shows the honest
   Outlook answer, not an operational claim. Record the new trace and run URL.

## 7. Compare release windows and close the runbook

### Action 7: Decide what recurring evaluation can conclude

- **Purpose:** Separate a successful smoke test from quality across many requests.
- **Navigation:** Open **Recurring evaluation comparison** in your runbook and
  use the synthetic windows below.
- **Result:** You have one decision per example, a decision for your recovery
  evidence, and an owned follow-up plan.
- **If it fails:** Keep the missing evidence or owner visible. Do not mark the
  incident closed without recovery proof.
- **Save:** Keep the runbook, comparison file and three pipeline run links.
- **Time:** 25 minutes.

The smoke checked one request. An alert tells someone to investigate a
condition. Only comparable evaluation windows can show a quality trend.
Foundry can use a [scheduled dataset, scheduled traces or continuous evaluation](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation).
Choose a plan here, not a new rule or alert.

#### Compare the synthetic windows

Open [recurring-evaluation-windows.json](assets/recurring-evaluation-windows.json).
Predict each decision in the runbook. Compare different versions over
non-overlapping windows of the same length, using the same evaluator, metric,
judge, agent, data source and sampling. Require at least 50 scored samples
per window and no more than 5% scorer errors. Investigate a drop of 5 percentage
points or more.

This checks your predictions against the synthetic examples. It does not call
Foundry or gate a release.

```powershell
$Windows = "$AdvancedRoot\assets\recurring-evaluation-windows.json"
py -3.11 "$AdvancedRoot\scripts\compare-evaluation-windows.py" --windows $Windows --output evidence\recurring-evaluation-comparison.json
```

**Expected result:** A is `no-action`, B is `investigate`, C is
`insufficient-volume`, D is `not-comparable` and E is `repair-evaluation`.
Explain why the higher pass rate in D is not evidence of improvement.

#### Decide what to do next

1. For the one recovery trace from Action 6, record `insufficient-volume`.
   The request worked, but it does not establish a quality trend. Do not
   generate extra workshop requests to reach the minimum.
2. In **Plan for this agent**, choose scheduled dataset, scheduled traces or
   continuous evaluation. Name the metric, evaluator, judge, sample rule
   and investigation threshold. Assign a reviewer, owner and due date, and
   record the privacy review.
3. Close the simulated incident only after the last-good, blocked and recovery
   runs and the new trace are linked. The plan stays open as a follow-up.

Commit only the runbook and synthetic comparison. The `[skip ci]` tag skips
the push-triggered run in [GitHub Actions](https://docs.github.com/actions/how-tos/manage-workflow-runs/skip-workflow-runs)
and [Azure Pipelines](https://learn.microsoft.com/azure/devops/pipelines/repos/azure-repos-git#skipping-ci-for-individual-pushes).

```powershell
git add runbooks\outlook-status-incident.md evidence\recurring-evaluation-comparison.json
git commit -m "Close Outlook incident runbook [skip ci]"
```

Push after the commit succeeds.
