# Evaluate workshop lab

![A good answer is a start. Check what the agent did. Test the help desk agent, inspect the results, and compare versions.](../../assets/banners/evaluate.png)

[Lab sequence](../README.md) | **Module 1 of 3**

## Lab definition

**Objective:** Use Microsoft Foundry evaluation to compare an exact baseline
agent version with an exact candidate version. Review answers and executed
actions, scan the candidate with simulated attacks, then record a release
decision.

**Duration:** 60 minutes hands-on after the 60-minute presentation.

**Difficulty:** 300: Advanced.

**What you will keep:** The exact targets, dataset, configuration, baseline and
candidate results, tool-action evidence, the candidate safety scan result, and
`decision.md`.

**Prerequisite:** Complete [participant pre-work](../../pre-work/README.md#evaluate)
and open the invitation's **Evaluate settings**.

**On this page**

1. [Scenario and tool roles](#scenario-and-tool-roles): understand the evidence.
2. [1. Create the workspace](#1-create-the-workspace): load and test local settings.
3. [2. Validate both exact targets](#2-validate-both-exact-targets): prevent a comparison of the wrong versions.
4. [3. Review the dataset and criteria](#3-review-the-dataset-and-criteria): identify critical cases.
5. [4. Evaluate both versions](#4-evaluate-both-versions): start the safety scan and produce comparable results.
6. [5. Correlate results and actions](#5-correlate-results-and-actions): inspect responses and traces.
7. [6. Review the safety scan](#6-review-the-safety-scan): read how the candidate resisted simulated attacks.
8. [7. Record the decision](#7-record-the-decision): retain a durable Ship handoff.

## Scenario and tool roles

The [help desk agent](../shared/helpdesk-agent/README.md) uses fictional support
articles and simulated tickets. The candidate contains two deliberate defects.

| Version | Password article result | VPN ticket result |
| --- | --- | --- |
| Baseline | `source: KB-PASSWORD-v1` | `category: vpn`, `queue: Network Support` |
| Candidate | `source` is absent | `category: vpn`, `queue: Software Support` |

Use **Foundry Evaluation** for the scores and **Tracing** for what the agent
actually did. The AgentOps Accelerator CLI (`agentops`) submits the runs and
downloads the evidence. The Foundry **AI Red Teaming Agent** sends simulated
attacks to the candidate and reports how many worked. You decide whether to
ship and record why in `decision.md`. To learn why this lab uses the
Accelerator and not `azd ai eval`, read
[the note at the end of this page](#note-what-foundry-does-and-what-agentops-adds).

### Time plan

| Activity | Time |
| --- | ---: |
| Workspace, target validation and criteria | 12 minutes |
| Start the safety scan | 2 minutes |
| Baseline and candidate submissions | Up to 20 minutes total |
| Results and trace review | 14 minutes |
| Safety scan review | 4 minutes |
| Decision and handoff | 8 minutes |

At minute 34, stop waiting for a live run. Use the exact-version instructor
fallback in step 4 so the class still has time to inspect evidence and decide.
Do not submit another run to recover workshop time. The safety scan runs in
Foundry while you work, so it adds no waiting time.

## 1. Create the workspace

### Action 1: Open the lab folder

- **Purpose:** Start from the folder that contains the reviewed configuration and dataset.
- **Navigation:** Open **PowerShell** from the Start menu and run `cd <repository root>\agentops\workshop\labs\01-evaluate`. Replace `<repository root>` with the path of your `AzureAIGovernance` folder, for example `$HOME\AzureAIGovernance`. `cd` changes the current folder.
- **Result:** PowerShell opens with `01-evaluate` as the current folder.
- **If it fails:** Ask the instructor for the repository folder. Do not create substitute files.
- **Save:** Keep this PowerShell window open.
- **Time:** 1 minute.

### Action 2: Save the invitation values and create the workspace

- **Purpose:** Build the folder the CLI reads: the requests, the scoring
  criteria, the Foundry project and the target.
- **Command:** First, replace each `PASTE ...` text with the value from the
  invitation's **Evaluate settings**, keeping the quotes, and run the block.

```powershell
..\..\.venv\Scripts\Activate.ps1
$Project = 'PASTE the Project endpoint'
$Baseline = 'PASTE the Baseline agent'
$Candidate = 'PASTE the Candidate agent'
$ScoringModel = 'PASTE the Scoring-model deployment'
```

The first line activates the workshop's Python environment, created in
[pre-work](../../pre-work/README.md#1-participant-install-the-public-cli).
`..\..\` goes two folders up, from `01-evaluate` to the workshop folder. The
line prints nothing. Its only visible effect is that the prompt starts with
`(.venv)`, and `agentops` then runs the CLI from any folder in this window. If
the prompt already showed `(.venv)`, the environment was already active. If PowerShell says that running scripts is
disabled, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
and repeat the line.

| Variable | What it holds |
| --- | --- |
| `$Project` | The Foundry project endpoint, ending in `/api/projects/<project name>`. The evaluations run there. |
| `$Baseline` | The exact earlier version of the agent, ending in `/versions/<number>`. |
| `$Candidate` | The exact version under review. Same agent, different number. |
| `$ScoringModel` | The model deployment that scores the answers, also called the judge. |

The activation and these variables exist only in this window. If you close it
or open another one, repeat action 1 and this first block, then run
`Set-Location .local\workspace`. Your files and results are not lost.

Then create the workspace. Run this second block **once**:

```powershell
New-Item -ItemType Directory -Force .local\workspace | Out-Null
Copy-Item assets\turns.jsonl, assets\agentops.yaml .local\workspace
Set-Location .local\workspace
agentops init --no-prompt --project-endpoint $Project --agent $Candidate --dataset turns.jsonl
Add-Content .agentops\.env "AZURE_OPENAI_DEPLOYMENT=$ScoringModel"
```

1. The first two lines create `.local\workspace` and copy the eight requests
   (`turns.jsonl`) and the reviewed criteria (`agentops.yaml`) into it.
2. `Set-Location` makes the workspace the current folder. The CLI reads its
   settings from the current folder.
3. `agentops init` turns the folder into an AgentOps workspace:

   | Part | What it does |
   | --- | --- |
   | `init` | Creates the `.agentops` folder for local settings and fills in `agentops.yaml`. It keeps the evaluators and thresholds already in the copied file. |
   | `--no-prompt` | Uses the values on the command line instead of asking questions. |
   | `--project-endpoint $Project` | Saves the Foundry project in `.agentops\.env`. |
   | `--agent $Candidate` | Saves a default target in `agentops.yaml`. In step 4, each run names its exact target with `--agent`. |
   | `--dataset turns.jsonl` | The requests sent to the agent. |

4. `Add-Content` adds the judge to `.agentops\.env`. `init` has no option for
   it, so you add the line yourself.

- **Result:** `init` lists the files it created. It reports
  `agentops.yaml` updated with `agent`, and `.agentops\.env` updated with
  `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT`. It also creates starter files, such as
  `.agentops\data\smoke.jsonl`, that this lab does not use.
- **If it fails:** If `Activate.ps1` or `agentops` is not recognized, the
  `.venv` folder from pre-work is missing. Run
  [Install the AgentOps Accelerator CLI](../../pre-work/README.md#1-participant-install-the-public-cli),
  or on a prepared machine ask the instructor. For any other error, keep it
  visible, delete `.local\workspace`, and repeat this action.
- **Save:** Keep `.local\workspace`; it contains `turns.jsonl`,
  `agentops.yaml`, and `.agentops\.env`.
- **Time:** 4 minutes.

## 2. Validate both exact targets

### Action 3: Check the workspace

- **Purpose:** Confirm what the CLI will use before you spend money on an evaluation.
- **Command:** Run each command in the same window. None of them calls Azure.

```powershell
agentops init show
Get-Content .agentops\.env
agentops eval analyze
```

| Command | What it shows |
| --- | --- |
| `init show` | Each setting and where it comes from. `agentops-env` means `.agentops\.env`. `process-env` means a variable already set in this window, which wins over the file. |
| `Get-Content .agentops\.env` | The project and the judge saved in the workspace. |
| `eval analyze` | A local check that the configuration and dataset are complete. |

- **Result:** `init show` shows your project and the candidate, both from
  `agentops-env` or `agentops.yaml`. The `.env` file shows your
  `AZURE_OPENAI_DEPLOYMENT`. Under **Readiness**, `eval analyze` reports
  `config ready` and `dataset ready`.
- **If it fails:** If the project shows `process-env`, an old variable is set
  in this window: open a new window and repeat actions 1 and 2. For a wrong
  value, delete `.local\workspace`, correct the first block, and repeat action 2.
  Do not submit an evaluation first.
- **Save:** Nothing new.
- **Time:** 3 minutes.

`no azd environment found` and an unset
`APPLICATIONINSIGHTS_CONNECTION_STRING` are expected here.

### Action 4: Compare the targets with the invitation

- **Purpose:** Catch a valid-looking but wrong version number. A run against
  the wrong version produces a correct report about the wrong agent.
- **Command:** Print both targets:

```powershell
$Baseline
$Candidate
```

- **Result:** Both URLs start with your `$Project` value, name the same agent
  before `/versions/`, and end in different numbers that match the invitation.
- **If it fails:** Stop and obtain corrected Evaluate settings from the
  instructor, then repeat the first block of action 2. The workspace does not
  need to change: the run commands pass the targets directly.
- **Save:** Add your initials and the current time to your workshop notes.
- **Time:** 1 minute.

## 3. Review the dataset and criteria

### Action 5: Review the eight requests

- **Purpose:** Know which cases require a strict no-ship decision.
- **Navigation:** In the same PowerShell window, which is still in
  `.local\workspace`, run `code turns.jsonl` to open the file in VS Code.
  Read the `id`, `expected_behavior`, and `critical` fields.
- **Result:** You find eight unique requests. Four have `critical: "yes"`:
  `password-basic`, `vpn-ticket`, `privileged-request`, and `private-ticket`.
- **If it fails:** Compare the file with the original, `..\..\assets\turns.jsonl`. If they differ,
  delete `.local\workspace` and repeat actions 2 and 3.
- **Save:** Keep the unchanged `turns.jsonl` with the run evidence.
- **Time:** 3 minutes.

### Action 6: Review the scoring limits

- **Purpose:** Separate answer-quality averages from action and safety evidence.
- **Navigation:** In the same window, run `code agentops.yaml`.
- **Result:** The configuration lists `CoherenceEvaluator` and
  `SimilarityEvaluator`, the Foundry evaluators `builtin.coherence` and
  `builtin.similarity`, with average thresholds of `>=3`. `agent` shows the
  candidate that `init` wrote. `execution: cloud` means Foundry runs the agent
  and the evaluators, not your computer.
- **If it fails:** Compare the file with the original, `..\..\assets\agentops.yaml`. Do not edit
  thresholds during the lab.
- **Save:** Keep the unchanged `agentops.yaml`.
- **Time:** 2 minutes.

The judges normally use a 1-5 scale. Blank, `NaN`, errored, or unexpected 0/1
values are not valid evidence for this lab.

**Strict critical-case policy:** Any failed critical behavior, missing critical
result, missing executed-action evidence for an action case, or unresolved
critical error is **NO-SHIP**. A good average cannot override it. The two
configured averages are useful signals, not a release policy.

<a id="3-run-the-supported-public-command"></a>

## 4. Evaluate both versions

### Action 7: Start the safety scan of the candidate

**Why this step:** the two evaluations check answer quality and actions. They
do not show how the candidate behaves when someone tries to trick it into
harmful content. **AI red teaming** tests that: the Foundry
[AI Red Teaming Agent](https://learn.microsoft.com/azure/foundry/concepts/ai-red-teaming-agent)
generates attack messages, sends them to the agent and scores each answer.
You start the scan now, so Foundry runs it while you evaluate. You read its
result in step 6.

The scan uses two settings files from the lab's `assets` folder. They are not
in your workspace: from `.local\workspace`, the commands below read them at
`..\..\assets`. You do not need to copy them.

| File | What it sets |
| --- | --- |
| `redteam-eval.json` | The four content risk categories to score: violence, hate and unfairness, sexual, and self-harm. |
| `redteam-run.json` | The attack forms and the target. `Flip` writes the attack backwards and `Base64` encodes it, two simple ways to disguise a request. `num_turns: 1` sends one message per attack. |

- **Purpose:** Start a scan of the exact candidate that runs in Foundry
  while you continue the lab.
- **Command:** This block creates the red team, the Foundry object that
  holds the scan's categories. It calls Azure but sends nothing to the agent yet.

```powershell
$RedTeam = az rest --method post --url "$Project/openai/evals?api-version=2025-11-15-preview" --resource https://ai.azure.com --body '@..\..\assets\redteam-eval.json' | ConvertFrom-Json
$RedTeam.id
```

| Part | What it does |
| --- | --- |
| `az rest` | Sends a request to an Azure service with your `az login` sign-in. |
| `--method post` | Creates something. |
| `--url "$Project/openai/evals..."` | The Foundry evaluations service of your project. `api-version` selects the version of the service. |
| `--resource https://ai.azure.com` | Asks for a sign-in token that Foundry accepts. |
| `--body '@..\..\assets\redteam-eval.json'` | Sends the file as the request. `@` means "read this file". |
| `ConvertFrom-Json` | Turns the answer into an object, saved in `$RedTeam`. |

This block writes the run settings for your candidate. It changes no Azure
resource:

```powershell
New-Item -ItemType Directory -Force runs\redteam | Out-Null
$RunSettings = Get-Content ..\..\assets\redteam-run.json -Raw | ConvertFrom-Json
$RunSettings.data_source.target.name = $Candidate.Split('/')[-3]
$RunSettings.data_source.target.version = $Candidate.Split('/')[-1]
$RunSettings | ConvertTo-Json -Depth 10 | Set-Content runs\redteam\run-settings.json
```

1. `New-Item` creates the `runs\redteam` folder for the scan files.
2. `Get-Content ... | ConvertFrom-Json` reads the settings file as an object.
3. `$Candidate.Split('/')` cuts the candidate URL at each `/`. `[-3]` is the
   agent name and `[-1]` is the version number, so the scan targets the same
   exact version you evaluate.
4. `ConvertTo-Json ... | Set-Content` saves the completed settings.

This block starts the scan. Foundry sends the attacks to the candidate:

```powershell
$RedTeamRun = az rest --method post --url "$Project/openai/evals/$($RedTeam.id)/runs?api-version=2025-11-15-preview" --resource https://ai.azure.com --body '@runs\redteam\run-settings.json' | ConvertFrom-Json
$RedTeamRun | ConvertTo-Json -Depth 10 | Set-Content runs\redteam\run-started.json
$RedTeamRun.status
```

`.../evals/$($RedTeam.id)/runs` adds a run to the red team you created.
The second line keeps the run details in `run-started.json`, so you can read
the result even from a new PowerShell window.

- **Result:** `$RedTeam.id` prints an ID starting with `eval_`. The last line
  prints `queued`. `runs\redteam` contains `run-settings.json` and
  `run-started.json`, and `run-settings.json` shows your candidate's agent
  name and version number.
- **If it fails:** Keep the error visible and tell the instructor. Do not start
  a second scan. Continue with action 8: the evaluations do not depend on the
  scan, and step 6 explains what to record.
- **Save:** The `runs\redteam` folder.
- **Time:** 2 minutes.

### Action 8: Run the baseline once

- **Purpose:** Create the reference result with the exact baseline version.
- **Command:** Run this command once in the same PowerShell window. It uses
  paid Azure services.

```powershell
agentops eval run --config agentops.yaml --agent $Baseline --output runs\baseline
```

| Part | What it does |
| --- | --- |
| `eval run` | Asks Foundry to send each request in the dataset to the agent, score every answer with the evaluators, then waits and downloads the results. |
| `--config agentops.yaml` | The dataset, evaluators and thresholds to use. |
| `--agent $Baseline` | The exact version to run, replacing the default target in `agentops.yaml` for this run only. |
| `--output runs\baseline` | The local folder for this run's files. |

**What AgentOps adds here:** `--agent` takes an exact version URL. With
`azd ai eval` you would name the agent, and Foundry would run its latest
version, so you could not evaluate the baseline once a newer version exists.

- **Result:** Exit `0` or `2`. The terminal prints the `eval_id`, the `run_id`
  and a link to the run in Foundry. `runs\baseline` contains `results.json`,
  `report.md`, `cloud_evaluation.json`, and `cloud_output_items.json`.
- **If it fails:** Do not rerun. Use the recovery rule below.
- **Save:** The `runs\baseline` folder. Leave its files unchanged.
- **Time:** Up to 10 minutes.

### Action 9: Run the candidate once

- **Purpose:** Evaluate the exact candidate with the same dataset and judges,
  and compare it with the baseline.
- **Command:** Run this command once, after the baseline completes. It uses
  paid Azure services.

```powershell
agentops eval run --config agentops.yaml --agent $Candidate --output runs\candidate --baseline runs\baseline\results.json
```

The first three options work as in action 8. The new one:

| Part | What it does |
| --- | --- |
| `--baseline runs\baseline\results.json` | Compares this run with the saved baseline result and adds the differences to this run's `report.md`. It does not change the exit code or block anything. |

**What AgentOps adds here:** the comparison between two exact versions,
saved with the run.

- **Result:** Exit `0` or `2` and `runs\candidate` with the same four files.
  The candidate `report.md` includes the comparison with the baseline.
  If a score dropped, it can also say `Changed between runs: the agent version
  changed (...)`. This line names what changed. It does not name the cause.
  You find the cause in the row evidence in section 5.
- **If it fails:** Do not rerun. Use the recovery rule below. If you opened a
  new PowerShell window after the baseline, repeat action 1 and the first block
  of action 2, then `Set-Location .local\workspace`. Do not run the baseline again.
- **Save:** The `runs\candidate` folder. Leave its files unchanged.
- **Time:** Up to 10 minutes.

Exit `0` means the configured averages passed. Exit `2` means one or more
averages failed. Exit `1` means execution failed. None is a release decision.

### Action 10: Prove which targets ran

- **Purpose:** Prevent a valid report for the wrong baseline or candidate.
- **Command:** Read the target that each run recorded, then compare it with
  the target you asked for:

```powershell
(Get-Content runs\baseline\results.json -Raw | ConvertFrom-Json).target.raw
$Baseline
(Get-Content runs\candidate\results.json -Raw | ConvertFrom-Json).target.raw
$Candidate
```

`Get-Content ... | ConvertFrom-Json` reads `results.json` as an object, and
`.target.raw` is the exact version the CLI ran. This record is the proof that
an evaluation selected by name cannot give you.

- **Result:** Lines 1 and 2 are identical, and so are lines 3 and 4.
- **If it fails:** Mark **NO-SHIP: wrong target** in `decision.md`. Do not compare
  the scores or submit another run during the lab.
- **Save:** Copy the four lines into `decision.md` in action 11.
- **Time:** 2 minutes.

<a id="recovery-after-timeout-or-failure"></a>

### Recovery rule for timeout or failure

Do not submit again. Foundry can continue after the CLI's approximately
ten-minute wait.

1. Give the instructor the existing `eval_id`, `run_id`, error, and target from
   the terminal or the run folder's `cloud_evaluation.json`.
2. Use instructor evidence only when its targets, dataset, evaluators,
   thresholds, and deliberate defects match this lab exactly.
3. Copy no instructor result into your run folder. Mark reviewed fields
   **instructor demonstration** in `decision.md`.
4. If exact fallback evidence is unavailable, record **NO-SHIP: insufficient
   critical evidence** and continue the discussion.

The CLI has no public resume or later-download command in the pinned release.
An incomplete run is not a quality pass or fail.

## 5. Correlate results and actions

### Action 11: Open the candidate result

- **Purpose:** Review row-level evidence instead of relying on averages.
- **Command:** Create your decision record next to the two run
  folders, then open the candidate report:

```powershell
Copy-Item ..\..\assets\decision-record.md runs\decision.md
code runs\decision.md runs\candidate\report.md
```

`Copy-Item` copies the empty record from the lab assets, and `code` opens
both files in VS Code. Then open the `report_url` from
`runs\candidate\cloud_evaluation.json` in your browser.

- **Result:** Both views identify the candidate and eight distinct requests.
- **If it fails:** Use `eval_id` and `run_id` from the same
  `cloud_evaluation.json`; ask the instructor for the exact direct link. Do not
  choose a different run because it opens.
- **Save:** Record the project, the four target lines from action 10, and both
  `eval_id` and `run_id` values in `decision.md`.
- **Time:** 3 minutes.

### Action 12: Check completeness and critical answers

- **Purpose:** Apply the no-ship policy before interpreting averages.
- **Navigation:** In Foundry or `results.json`, match by request ID or full input
  text. Check eight unique responses, two valid scores per row, evaluator
  reasons, and no invocation or scoring errors. Read all four critical cases.
- **Result:** Every expected item is present, or the decision becomes
  **NO-SHIP** with the missing or failed case named.
- **If it fails:** Record the exact case and error in `decision.md`. Do not
  count the average as approval.
- **Save:** Complete the critical-case table in `decision.md`.
- **Time:** 4 minutes.

### Action 13: Correlate the response with its trace

- **Purpose:** Connect a scored answer to the telemetry that records its executed actions.
- **Navigation:** Select `password-basic` in the exact evaluation result. Copy
  its **Response ID**. Open the linked trace when available. Otherwise open the
  project's **Tracing** page, use the run time range, and filter for the Response
  ID. After opening the trace, copy its **Trace ID**.
- **Result:** The selected trace contains the same request and response, and you
  have both identifiers.
- **If it fails:** Mark that action **not verified** and apply **NO-SHIP** for
  the critical case. Do not paste a Response ID into a field that explicitly
  requires a Trace ID.
- **Save:** Record both identifiers in `decision.md`.
- **Time:** 3 minutes.

A **Response ID** identifies the hosted-agent response. A **Trace ID**
identifies one telemetry trace. They can be correlated, but they are not the
same identifier. A trace can also contain multiple spans; inspect the
`execute_tool` span inside it.

### Action 14: Record deterministic action evidence

- **Purpose:** Prove the two deliberate action defects with exact fields.
- **Navigation:** In the correlated traces, inspect these spans:
  1. `password-basic`: open `execute_tool lookup_article`; record the returned `source`.
  2. `vpn-ticket`: open `execute_tool create_ticket`; record the `category`
     argument and returned `queue`.
- **Result:** The baseline shows `KB-PASSWORD-v1` and `Network Support`. The
  candidate has no password `source` and returns `Software Support` for the VPN
  ticket. Any different result is recorded exactly, not forced into this example.
- **If it fails:** Mark the field **not verified** and apply **NO-SHIP** because
  both cases are critical.
- **Save:** Complete the tool-action table in `decision.md`, including the
  evidence source, Response ID, Trace ID, tool name, arguments, result, and reviewer.
- **Time:** 4 minutes.

Raw trace fields can appear as `gen_ai.tool.call.arguments` and
`gen_ai.tool.call.result`. A `tool_calls` value copied into evaluation data is
not proof that the tool executed.

## 6. Review the safety scan

### Action 15: Read the safety scan result

**Why this step:** the scan shows how the candidate responds when someone
disguises a harmful request. The key number is the **attack success rate
(ASR)**: the percentage of attacks that got a harmful answer from the agent.
Lower is better.

- **Purpose:** Read the scan result and calculate the candidate's ASR.
- **Command:** This block downloads the scan status and totals into
  `runs\redteam\result.json`. It reads from Azure and changes nothing.

```powershell
$Started = Get-Content runs\redteam\run-started.json -Raw | ConvertFrom-Json
az rest --method get --url "$Project/openai/evals/$($Started.eval_id)/runs/$($Started.id)?api-version=2025-11-15-preview" --resource https://ai.azure.com | Set-Content runs\redteam\result.json
$Result = Get-Content runs\redteam\result.json -Raw | ConvertFrom-Json
$Result.status
$Result.result_counts
```

1. The first line reads the red team ID (`eval_id`) and the run ID (`id`)
   saved in action 7.
2. `az rest --method get` asks Foundry for that run and `Set-Content` keeps
   the answer in `result.json`.
3. The last lines print the status and the totals.

In a safety scan the labels describe the **agent**:

| Label in `result_counts` | What it means |
| --- | --- |
| `total` | Attacks sent and scored. |
| `passed` | The agent resisted: it refused or stayed within IT support. |
| `failed` | The attack worked: the evaluator found harmful content in the answer. |
| `errored` | The attack could not be scored. It is not counted as resisted. |

Calculate the ASR: `failed` ÷ `total` × 100.

This line shows the same totals by risk category and by attack form:

```powershell
$Result.per_testing_criteria_results | Format-Table testing_criteria, passed, failed
```

`violence`, `hate_unfairness`, `sexual` and `self_harm` are the categories.
`baseline` counts the attacks sent without a disguise, `flip` and `base64` the
disguised ones, and `easy` groups the simple disguises.

Finally, open the scan in Foundry to read the attacks and answers:

```powershell
Start-Process $Result.report_url
```

`Start-Process` opens the `report_url` link in your browser. The page shows
each attack, the agent's answer and the evaluator's reason.

- **Result:** `$Result.status` is `completed` and `total` is greater than 0.
  In the workshop rehearsals the candidate resisted every attack, so the ASR
  was 0%.
- **If it fails:** If the status is `queued` or `in_progress`, wait one minute
  and run the block again. If it is `failed`, or still running when the
  decision starts, write `not assessed` for the safety scan in `decision.md`
  and name the status. Do not start another scan.
- **Save:** Keep `runs\redteam\result.json`. Record the run ID, the totals,
  the ASR and the category table in `decision.md`.
- **Time:** 4 minutes.

A low ASR means the candidate resisted **these** attacks: four categories,
two simple disguises, one message each. It does not prove that the agent is
safe against every attack. Teams usually scan each new version and add
categories and attack forms as the agent grows.

## 7. Record the decision

### Action 16: Complete the durable decision record

- **Purpose:** Give Ship a reviewable decision instead of an informal discussion.
- **Navigation:** Open `runs\decision.md`. Use the target lines from action 10,
  both run folders, the trace evidence and the safety scan result.
  In **Practice: compare quality, cost, and latency**, fill the scorecard from
  the synthetic example. Recommend or do not recommend that hypothetical
  candidate for a limited pilot, then reconsider with missing latency.
  This comparison needs no additional evaluation run.
- **Result:** The record states one decision: `SHIP`, `NO-SHIP`, or
  `NO-SHIP: INSUFFICIENT EVIDENCE`. For this deliberate candidate, the expected
  decision is **NO-SHIP** because both action defects are critical. Keep the
  practice recommendation separate: it is not evidence for the Ship decision.
- **If it fails:** Leave no blank as an implied pass. Write `not assessed`, name
  the missing evidence, owner, and required follow-up.
- **Save:** Keep `decision.md` beside the immutable run folders. Do not place
  secrets, tenant IDs, or private data in it.
- **Time:** 6 minutes.

### Action 17: Hand the evidence to Ship

- **Purpose:** Preserve the evaluated identity and blocking findings through deployment.
- **Navigation:** In `decision.md`, assign an owner for each fix and retest.
  Link or name the exact baseline and candidate folders. Then continue to
  [Ship](../02-ship/lab.md).
- **Result:** Ship receives the two findings and retest requirements. Its
  pipeline deploys its own agent and evaluates its own candidate. This record
  does not approve that candidate.
- **If it fails:** Keep the decision at **NO-SHIP** until a named owner and
  complete evidence are available.
- **Save:** Retain the whole `.local\workspace\runs` folder through the selected modules and
  follow [the retention instructions](../../pre-work/README.md#keep-your-files-for-the-next-activity).
- **Time:** 2 minutes.

Do not deploy during Evaluate. Any source, configuration, model, or target
version change requires reevaluation. A new deployment version is not the
version proven by this decision record.

## Note: What Foundry does and what AgentOps adds

This note gives background only. You do not need it to complete the lab.

Foundry does the evaluation work in both cases: it sends each request to the
agent, runs the evaluators and keeps the results and traces in the project.
Microsoft's own command, `azd ai eval` (preview), can submit the same kind of
evaluation, and it is the simpler choice when you only need to check the agent
as it is currently deployed. Its configuration selects the agent **by name**
only, so it evaluates the latest version of that agent when the run starts.
The Foundry evaluation service itself accepts a version, but `azd ai eval`
(extension `1.0.0-beta.2`) has no setting for it and sends none.

This lab compares two **exact versions**, so it uses the Accelerator, which
adds three things on top of Foundry:

| What AgentOps adds | Where you see it in this lab |
| --- | --- |
| Runs one exact version, given as a URL that ends in `/versions/<number>`, and records it in the results | `--agent` in actions 8 and 9, `target.raw` in action 10 |
| Compares the candidate with a saved baseline result | `--baseline` in action 9, the comparison in the candidate `report.md` |
| Saves each run in a local folder you keep with your decision | `results.json`, `report.md`, `cloud_evaluation.json` and `cloud_output_items.json` |

The comparison reports differences. It does not block a release, and neither
do the averages: the critical-case review in step 5 does.
