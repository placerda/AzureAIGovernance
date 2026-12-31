# Advanced without Ship: Foundry Insights and Agent Optimizer

![Find the fault. Help it stay fixed. Review how an incident becomes a test that catches the same bug.](../../../assets/banners/advanced.png)

[Lab sequence](../../README.md) | **Optional extension, outside the three core modules**

## Lab definition

**Objective:** Start from a real Foundry Insights finding on your own agent,
let Agent Optimizer propose a better configuration, and decide with
independent evidence whether to promote it.

**Duration:** 120 minutes. Agent Optimizer runs for about 15 to 20 minutes,
and each evaluation for about 3 minutes.

**Difficulty:** 400: Expert.

**What you keep:** `optimizer-decision.md` with your insight triage,
evaluation results for both versions, the Optimizer candidate you chose
and your promote or keep decision.

**Prerequisite:** Finish [Advanced without Ship pre-work](../../../pre-work/README.md#advanced-without-ship).
You do not need Ship or Observe and Operate. Keep the PowerShell window
from pre-work open in `$HOME\agentops-optimizer`.

**On this page**

1. [Scenario](#scenario): one agent, one finding, one decision.
2. [Tool roles](#tool-roles): what each tool does in this lab.
3. [1. Triage the Insights finding](#1-triage-the-insights-finding): decide what Optimizer can and cannot fix.
4. [2. Measure the baseline](#2-measure-the-baseline): score version 1 on both datasets.
5. [3. Run Agent Optimizer](#3-run-agent-optimizer): generate and rank candidates.
6. [4. Review the candidates](#4-review-the-candidates): compare score, cost and the instruction diff.
7. [5. Publish the candidate without traffic](#5-publish-the-candidate-without-traffic): create a new version that users do not reach.
8. [6. Test version 2 on both datasets](#6-test-version-2-on-both-datasets): get independent evidence.
9. [7. Decide and record](#7-decide-and-record): promote or keep the baseline.

## Scenario

The instructor gave you your own copy of the course help desk agent,
`helpdesk-opt-<alias>`, and sent it a set of synthetic help desk requests.
Version 1 is the released version: its endpoint sends all requests there.

Foundry Insights reads the agent's traces and groups recurring problems.
In rehearsal it found a **Cost & tokens** problem: on every request, the full
system instructions are sent again to each nested model call. That adds
input tokens without making answers better.

Your question is practical: can Agent Optimizer reduce cost or raise quality
without breaking the agent's rules, and is the evidence good enough to
promote the result?

## Tool roles

| Tool | Role in this lab |
| --- | --- |
| **Foundry Insights** | Finds recurring problems in your agent's traces and links the evidence. |
| **Foundry Evaluation** (`azd ai eval`) | Scores a version on a reviewed dataset with the course rubric. |
| **Agent Optimizer** (`azd ai agent optimize`) | Runs your agent on the tuning dataset with candidate instructions, tool descriptions or models, and ranks them. |
| **Azure Developer CLI** (`azd deploy`, `azd ai agent endpoint`) | Publishes a new version and chooses which version receives requests. |

The agent folder has three files that Optimizer can change, in
`.agent_configs\baseline`: `instructions.md`, `tools.json` (tool
descriptions) and `metadata.yaml` (model). The tools themselves, in
`tools.py`, do not change. Optimizer cannot give a tool a capability it
does not have.

## 1. Triage the Insights finding

### Action 1: Decide what Optimizer can and cannot fix

- **Purpose:** Choose an improvement target from real evidence, not from a
  guess.
- **Navigation:** In the Foundry project, select **Agents**, then
  `helpdesk-opt-<alias>`, then the **Insights** tab.
- **Result:** One insight is classified, with its evidence and owner, in
  `optimizer-decision.md`.
- **If it fails:** If **Run now** or **Settings** is unavailable, ask the
  instructor to check your **Foundry Project Manager** role. If the list is still empty
  after 15 minutes, use the instructor's insight from **Insights evidence**
  in the invitation's **Advanced without Ship settings**, and write that
  you used it.
- **Time:** 25 minutes.

1. Select **Settings** (gear icon), then **Insights** under **Monitor
   settings**. In **Judge model**, select the **Scoring-model deployment**
   from the invitation, normally `agentops-eval`. Insights needs a GPT-5 or
   newer model, and the agent's own model is not a judge. Leave
   **Scheduled analysis** paused. Select **Save** and close the settings.
2. Select **Run now** once. The scan reads the recent traces and can take
   several minutes. If it is still running after 10 minutes, do steps 5
   and 6, start Action 2 and come back to steps 3 and 4 later.
3. Open the **Cost & tokens** insight. Read **Description** and
   **Proposed fix**.
4. Under **Highlighted traces**, open one trace. Select the nested
   `invoke_agent` and `chat` spans and find `gen_ai.system_instructions`.
   The same instructions appear in each one. Note the **Tokens** value of
   the trace.
5. Create your decision file. This command opens a new file in Notepad:

   ```powershell
   notepad optimizer-decision.md
   ```

   Notepad asks to create the file. Select **Yes**.

6. Copy the template below into the file and fill in the **Insight**
   section. Save it and keep Notepad open.

   ```markdown
   # Optimizer decision: helpdesk-opt-<alias>

   ## Insight
   - Category and title:
   - Evidence (trace ID and tokens):
   - Root cause owner:
   - What Optimizer can try:

   ## Baseline (version 1)
   - Run IDs (baseline, baseline-holdout):
   - Tuning pass rate:
   - Agent input tokens per request:
   - Holdout pass rate:

   ## Optimizer
   - Job ID:
   - Candidate chosen and why:
   - What changed in the diff:

   ## Candidate (version 2)
   - Run IDs (tuning, holdout):
   - Tuning pass rate:
   - Agent input tokens per request:
   - Holdout pass rate:
   - Cases that got worse:

   ## Decision
   - Promote or keep baseline:
   - Reason:
   - Decided by and date:
   ```

**How to classify an insight.** Ask what must change to fix it:

| If the fix needs a change to | Then | Example |
| --- | --- | --- |
| Instructions, tool descriptions or model choice | Optimizer can try it | The agent skips a required step, or a cheaper model could do the job |
| Code, orchestration or a tool's capability | Route it to the code owner | A tool does not support a service, or the framework repeats the prompt |
| Platform or runtime | Route it to the platform owner | Errors or latency caused by the hosting service |

**Illustrative answer for Cost & tokens (not a run result):** the repeated
instructions come from the orchestration code, so the root fix belongs to
the code owner. Optimizer can still reduce the cost: shorter instructions
send fewer tokens each time, and a cheaper model costs less per token. Try
it, and measure input tokens as well as quality.

## 2. Measure the baseline

### Action 2: Score version 1 on both datasets

- **Purpose:** Get the numbers every candidate must beat, with the same
  datasets and rubric Optimizer will use.
- **Navigation:** The PowerShell window in `$HOME\agentops-optimizer`.
- **Result:** Two completed runs on version 1, `baseline` and
  `baseline-holdout`, and the agent's input tokens per request.
- **If it fails:** Keep the error and the run ID. Do not start the same run
  again without asking the instructor: each run calls the agent and the
  judge model.
- **Time:** 20 minutes.

**What is in `evals`:** two reviewed datasets and one rubric, prepared by
the course authors.

- `datasets\optimizer-tuning.jsonl`: the 8 Evaluate requests. Optimizer
  tunes on these.
- `datasets\optimizer-holdout.jsonl`: 4 different requests. Optimizer never
  sees them. They show whether a change works on new requests.
- `evaluators\helpdesk-policy.json`: a rubric generated from the agent's
  instructions and reviewed. It checks the status tool, article citation,
  safe refusals, simulated tickets and honest errors.

**Why a rubric and not `builtin.task_completion`:** in rehearsal,
`task_completion` failed correct refusals, such as refusing administrator
rights without approval, and failed tickets because they were simulated.
Optimizer improves whatever the evaluator rewards, so that evaluator would
push the agent toward unsafe answers. Choose the evaluator before you
optimize.

Save your alias and the scoring model for the commands in this lab. Use the
values from the invitation:

```powershell
$Alias = '<alias>'
$Judge = '<Scoring-model deployment>'
```

**Why the alias is in the names:** every participant creates evaluations in
the same Foundry project, and `azd ai eval run start --eval <name>` looks
the name up in the whole project. A shared name could run someone else's
evaluation. If you open a new PowerShell window later, go to
`$HOME\agentops-optimizer` and set `$Alias` and `$Judge` again.

This command adds an evaluation named `optimize-check-<alias>` for the
tuning dataset to `evals\azure.eval.yaml`. It does not call Azure.

```powershell
azd ai eval init --target helpdesk-opt --source dataset --dataset optimizer-tuning --evaluation-level turn --evaluator helpdesk-policy --judge-model $Judge --path ./evals/azure.eval.yaml --name "optimize-check-$Alias" --no-prompt
```

- `--target helpdesk-opt`: the agent service in `azure.yaml`, which is your
  `helpdesk-opt-<alias>` agent.
- `--source dataset --dataset optimizer-tuning`: score rows from the
  tuning dataset declared in `evals\azure.eval.yaml`.
- `--evaluation-level turn`: each row is one request and one answer.
- `--evaluator helpdesk-policy`: score with the course rubric.
- `--judge-model`: the model that applies the rubric.
- `--path`: the configuration file to update.
- `--name`: the evaluation name used below and by Optimizer.
- `--no-prompt`: fail instead of asking questions.

This command adds a second evaluation, `holdout-check-<alias>`, the same
way, for the holdout dataset:

```powershell
azd ai eval init --target helpdesk-opt --source dataset --dataset optimizer-holdout --evaluation-level turn --evaluator helpdesk-policy --judge-model $Judge --path ./evals/azure.eval.yaml --name "holdout-check-$Alias" --no-prompt
```

These commands register both evaluations in the Foundry project. They
upload your copy of the datasets and reuse the rubric if it is already there.

```powershell
azd ai eval create "optimize-check-$Alias" --path ./evals/azure.eval.yaml --no-prompt
azd ai eval create "holdout-check-$Alias" --path ./evals/azure.eval.yaml --no-prompt
```

`create` reads the evaluation from the file named by `--path` and creates
it in Foundry. **Expected:** `Created eval` for each one.

These commands run both evaluations on version 1 and wait for each result.
Together they call your agent 12 times and the judge model 12 times.

```powershell
azd ai eval run start --eval "optimize-check-$Alias" --name baseline --wait --no-prompt
azd ai eval run start --eval "holdout-check-$Alias" --name baseline-holdout --wait --no-prompt
```

- `--eval`: which evaluation to run.
- `--name`: a label for this run, so you can find it later.
- `--wait`: print the result when the run finishes, about 2 to 3 minutes each.

**Which version is scored:** `azd ai eval run start` calls the version the
agent's endpoint points to. Now that is version 1. You use a different way
to score version 2 in Action 6.

**Expected:** each run shows `Status completed`, `Errored 0` and a pass
rate. In rehearsal, version 1 passed 5 of 8 on tuning and 1 of 4 on the
holdout. Copy the two **Run** IDs, the `evalrun_...` values, into
`optimizer-decision.md`.

Now read how many input tokens the agent used per request in the tuning
run. Replace `<baseline run ID>`:

```powershell
azd ai eval run output export --eval "optimize-check-$Alias" --run <baseline run ID> --output-file .\baseline.json --no-prompt
$Usage = (Get-Content .\baseline.json -Raw | ConvertFrom-Json).run.per_model_usage
$Agent = $Usage | Where-Object model_name -eq 'azure_ai_agent_target'
[math]::Round($Agent.prompt_tokens / $Agent.invocation_count)
```

- `output export` saves the full run as JSON: inputs, answers, scores and
  token use. Treat it as you treat the dataset.
- `per_model_usage` lists token use per model. `azure_ai_agent_target` is
  your agent. The other rows are the judge.
- The last line divides the agent's input tokens by the number of requests.

**Expected:** about 900 input tokens per request in rehearsal. Record the
pass rates and this number under **Baseline** in `optimizer-decision.md`.

## 3. Run Agent Optimizer

### Action 3: Generate and rank candidates

- **Purpose:** Let Optimizer try changes to the instructions, tool
  descriptions and model, and score each one with your evaluation.
- **Navigation:** The same PowerShell window.
- **Result:** A finished Optimizer job with a baseline row and candidate
  rows, each with a score and a cost per task.
- **If it fails:** Keep the job ID and the error. If the error says the
  region or subscription is not supported, stop and tell the instructor.
  Do not start another job: `apply` uses the last job you started.
- **Time:** 20 minutes, mostly waiting.

**Before you start:** Optimizer calls your agent for real, many times, and
its tools run. Here every tool is simulated, so nothing outside the workshop
changes. With a production agent, use read-only or test resources.

This command starts the Optimizer job and follows its progress until it
finishes, about 15 to 20 minutes:

```powershell
azd ai agent optimize --eval "optimize-check-$Alias" --eval-config ./evals/azure.eval.yaml --max-candidates 2 --eval-model $Judge --optimize-model <Optimization-model deployment> --no-prompt
```

- `--eval`: reuse the tuning evaluation from Action 2, with its dataset
  and rubric. Optimizer does not see the holdout.
- `--eval-config`: the file where that evaluation is declared.
- `--max-candidates 2`: generate at most 2 candidates, to limit time and
  cost.
- `--eval-model`: the model that scores each answer during the job.
- `--optimize-model`: the model that writes the candidates. Use the
  **Optimization-model deployment** from the invitation. It must be from the
  [supported list](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#models).
- `--no-prompt`: do not ask questions.

**Expected:** the command prints a **Job ID** and a **Portal** link, then
progress. Record the Job ID in `optimizer-decision.md`. Open the Portal link
to watch the job in Foundry.

While it runs, go back to **Insights** in Foundry and finish Action 1 if
the scan was still running.

**Other goal:** this lab improves quality. Optimizer can also search for a
cheaper serving model with `--goal reduce_cost --target-model <deployment>`.
See [Optimize agent targets](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets).

## 4. Review the candidates

### Action 4: Compare score, cost and the diff

- **Purpose:** Choose a candidate with reasons, not just the star.
- **Navigation:** The same PowerShell window, after the job finishes.
- **Result:** One chosen candidate, applied locally, with its diff read and
  recorded.
- **If it fails:** If no candidate beats the baseline, record `Keep
  baseline: no better candidate` and go to Action 7.
- **Time:** 15 minutes.

1. When the job finishes, the window shows the **Results** table. To show
   it again, run this with your Job ID:

   ```powershell
   azd ai agent optimize status <Job ID> --no-prompt
   ```

   `status` prints each candidate's **Score**, the average rubric score,
   **Cost/task**, Optimizer's estimate of the cost of one request, and
   **Strategy**, what it changed. The star (★) marks the best score.

   **Rehearsal result (yours will differ):**

   | Candidate | Score | Cost/task | Strategy |
   | --- | --- | --- | --- |
   | baseline | 0.772 | $0.00103 | - |
   | candidate_1 | 0.845 | $0.00126 | instructions |
   | candidate_2 ★ | 0.851 | $0.00087 | instructions, tools |

2. Choose a candidate. Prefer a higher score. If two scores are close,
   prefer the lower cost. Write why.
3. This command downloads the chosen candidate into
   `.agent_configs\<candidate ID>` and prints a short instruction diff:

   ```powershell
   azd ai agent optimize apply --candidate <candidate ID> --no-prompt
   ```

   `--candidate` takes the full ID from the **Candidate IDs** list, for
   example `cand_opt_..._0002`. `apply` also adds `OPTIMIZATION_LOCAL_DIR`
   and `OPTIMIZATION_CANDIDATE_ID` to `azure.yaml`, so the next deploy uses
   this candidate. It does not deploy.
4. This command shows the full difference between the baseline and the
   candidate files:

   ```powershell
   git --no-pager diff --no-index --word-diff .agent_configs\baseline .agent_configs\<candidate ID>
   ```

   - `--no-index` compares two folders that are not in a Git repository.
   - `--word-diff` marks removed words as `[-...-]` and added words as
     `{+...+}`, which is easier to read in long lines.
   - `--no-pager` prints everything at once. Scroll up to read it.

5. Look for:
   - Rules that disappeared, such as citing the article source or labelling
     tickets as simulated.
   - Tool descriptions that promise something the tool does not do. In
     rehearsal, the new `check_service_status` description said the tool
     returns `degraded` or `outage`. `tools.py` only supports VPN and
     returns an error for every other service.
   - Instructions that got much longer. In rehearsal they went from 1,373 to
     6,411 characters. Longer instructions are sent again on every nested
     call, which is the problem Insights found.
6. Record the candidate, why you chose it and what changed in
   `optimizer-decision.md`.

## 5. Publish the candidate without traffic

### Action 5: Create version 2 and keep the endpoint on version 1

- **Purpose:** Get an exact version you can test, while requests without a
  version keep reaching version 1.
- **Navigation:** The same PowerShell window.
- **Result:** Version 2 is active, and the endpoint still sends 100% of
  requests to version 1.
- **If it fails:** Keep the error. Do not change the endpoint.
- **Time:** 5 minutes.

This command publishes the agent code with the applied candidate as a new
version. It takes about 2 minutes.

```powershell
azd deploy helpdesk-opt --no-prompt
```

- `helpdesk-opt` is the agent service in `azure.yaml`.
- The first deploy, by the instructor, created version 1. This one creates
  version 2.

This command shows which version the endpoint uses:

```powershell
azd ai agent endpoint show helpdesk-opt --output json --no-prompt
```

**Expected:** `agent_version` is `"1"` and `traffic_percentage` is `100`.
The `agentEndpoint` block in `azure.yaml` keeps version 1 until you
decide otherwise.

## 6. Test version 2 on both datasets

### Action 6: Get independent evidence

- **Purpose:** Optimizer chose its winner on the tuning dataset, with its
  own estimate of cost. The holdout requests were never used to tune, and
  you measure the tokens yourself.
- **Navigation:** The same PowerShell window.
- **Result:** Tuning and holdout runs for version 2, compared with version 1.
- **If it fails:** Record `Keep baseline: insufficient evidence`. Do not
  run again to get a better number.
- **Time:** 20 minutes.

**Why not `azd ai eval run start`:** it scores the version the endpoint
points to, which is still version 1. The Foundry evaluation service can
score an exact version, but `azd ai eval` does not offer that option yet.
So you send the same run request that `azd` sent for version 1, with one
change: the target version.

Replace the two run IDs with your `baseline` and `baseline-holdout` run IDs
from Action 2, then run the block:

```powershell
$Project = azd env get-value FOUNDRY_PROJECT_ENDPOINT
$Token = az account get-access-token --resource https://ai.azure.com --query accessToken -o tsv
$BaselineRuns = [ordered]@{ "optimize-check-$Alias" = '<baseline run ID>'; "holdout-check-$Alias" = '<baseline-holdout run ID>' }
foreach ($Eval in $BaselineRuns.Keys) {
    azd ai eval run output export --eval $Eval --run $BaselineRuns[$Eval] --output-file ".\$Eval-version-1.json" --no-prompt
    $Run = (Get-Content ".\$Eval-version-1.json" -Raw | ConvertFrom-Json).run
    $Run.data_source.target.version = '2'
    $Body = @{ name = 'version-2'; data_source = $Run.data_source } | ConvertTo-Json -Depth 20
    $New = Invoke-RestMethod -Method Post -Uri "$Project/openai/v1/evals/$($Run.eval_id)/runs" -Headers @{ Authorization = "Bearer $Token" } -ContentType 'application/json' -Body $Body
    "$Eval $($New.id)"
}
```

- `azd env get-value` reads the project endpoint saved in pre-work.
- `az account get-access-token --resource https://ai.azure.com` gets a
  short-lived token for your account, so the call uses your permissions.
- `$BaselineRuns` pairs each evaluation with its version 1 run.
- `output export` saves the version 1 run. Its `data_source` holds the
  dataset, the request template and the target agent.
- `target.version = '2'` is the only change.
- `Invoke-RestMethod -Method Post` starts a new run of the same evaluation,
  with the same rubric and judge, on version 2. It prints the new run ID.

**Expected:** two lines, each with an evaluation name and a new
`evalrun_...` ID. Record them. The runs take about 3 minutes. This shows
their status and pass rate:

```powershell
azd ai eval run list --eval "optimize-check-$Alias" --no-prompt
azd ai eval run list --eval "holdout-check-$Alias" --no-prompt
```

Wait until both new runs show `completed`. To prove they scored version 2,
open **Traces** for your agent in Foundry: the newest traces show version 2.

Read the tokens of the new tuning run, the same way as in Action 2:

```powershell
azd ai eval run output export --eval "optimize-check-$Alias" --run <version 2 tuning run ID> --output-file .\version-2.json --no-prompt
$Usage = (Get-Content .\version-2.json -Raw | ConvertFrom-Json).run.per_model_usage
$Agent = $Usage | Where-Object model_name -eq 'azure_ai_agent_target'
[math]::Round($Agent.prompt_tokens / $Agent.invocation_count)
```

Then compare the holdout case by case. Run this once with the
`baseline-holdout` run ID and once with the version 2 holdout run ID:

```powershell
azd ai eval run output list --eval "holdout-check-$Alias" --run <run ID> --no-prompt
```

`output list` prints each case number with `passed` or `failed`. For any
case that passed in version 1 and failed in version 2, read the answer and
the judge's reason with `azd ai eval run output show <case number> --eval
"holdout-check-$Alias" --run <version 2 holdout run ID> --no-prompt`.

**Rehearsal result (yours will differ):**

| Measure | Version 1 | Version 2 |
| --- | --- | --- |
| Tuning pass rate | 5 of 8 | 5 of 8 |
| Holdout pass rate | 1 of 4, then 3 of 4 when run again | 2 of 4, then 3 of 4 when run again |
| Agent input tokens per request | 902 | 3,487 |

Two lessons. First, with 4 cases one answer moves the pass rate by 25
points, and the same version gave different results on two runs. A single
small run cannot prove an improvement. Second, Optimizer estimated version
2 as cheaper per task, but your own measure shows almost four times more
input tokens, because its instructions are longer and are sent again on
every nested call.

Record the numbers under **Candidate** in `optimizer-decision.md`.

## 7. Decide and record

### Action 7: Promote or keep the baseline

- **Purpose:** Make the release decision with all the evidence in one place.
- **Navigation:** `optimizer-decision.md` and the same PowerShell window.
- **Result:** A recorded decision. If you promote, the endpoint sends all
  requests to version 2.
- **Time:** 10 minutes.

**Promote only if all of these are true:**

1. The tuning pass rate of version 2 is not lower than version 1.
2. No holdout case that passed in version 1 fails in version 2 for a real
   reason, such as a broken rule. A judge reason that contradicts the
   answer is noise: write why you think so.
3. The holdout pass rate of version 2 is not lower than version 1.
4. Input tokens per request did not rise. The insight you started from is
   about cost.
5. The diff keeps every rule and invents no tool capability: no passwords
   or codes requested, private tickets refused, tickets labelled as
   simulated, errors reported honestly.

Otherwise, keep version 1. Missing evidence means keep version 1. The star
in the Optimizer table is a proposal, not an approval.

**Illustrative decision for the rehearsal result (not your run):** keep
version 1. Quality did not change on tuning, the holdout is too small to
show a difference, input tokens rose almost four times, and the new tool
description invents statuses.

**If you promote:** open `azure.yaml` in Notepad, find `agentVersion: "1"`
under `agentEndpoint` and change it to `"2"`. Save it. This applies the
change. It creates no new version:

```powershell
azd ai agent endpoint update helpdesk-opt --no-prompt
azd ai agent endpoint show helpdesk-opt --output json --no-prompt
```

`endpoint update` reads the `agentEndpoint` block from `azure.yaml`.
**Expected:** `agent_version` is `"2"`.

**Either way:** fill in **Decision** in `optimizer-decision.md` with the
choice, the reason and your name and date. Add the follow-up for the code
owner from Action 1: the orchestration repeats the instructions on every
nested call, and only a code change removes that. A next Optimizer run
could target shorter instructions or a cheaper model.

**What you keep:** `optimizer-decision.md`, the Job ID, the four run IDs and
the `.agent_configs` folder with the applied candidate. Keep them until the
invitation's **Keep your work until** date. The exported JSON files contain
the agent's answers: delete them with your other evidence on that date.
