# Advanced without Ship: Foundry Insights and Agent Optimizer

![Find the fault. Help it stay fixed. Review how an incident becomes a test that catches the same bug.](../../../assets/banners/advanced.png)

[Lab sequence](../../README.md) | **Optional extension, outside the three core modules**

## Lab definition

**Objective:** See a real cost problem in Foundry Insights, let Agent
Optimizer find a cheaper model that answers as well, check it yourself and
promote it.

**Duration:** 60 minutes. Agent Optimizer runs for about 10 minutes.

**Difficulty:** 300: Advanced.

**What you keep:** `optimizer-decision.md` with the cost problem, the
Optimizer results, the model you chose and your promote or keep decision.

**Prerequisite:** Finish [Advanced without Ship pre-work](../../../pre-work/README.md#advanced-without-ship).
You do not need Ship or Observe and Operate. Keep the PowerShell window
from pre-work open in `$HOME\agentops-optimizer`.

**On this page**

1. [Scenario](#scenario): one agent on an expensive model.
2. [Tool roles](#tool-roles): what each tool does in this lab.
3. [1. See the cost problem](#1-see-the-cost-problem): read the Foundry Insights finding.
4. [2. Give Optimizer a test](#2-give-optimizer-a-test): register the test questions and the rubric.
5. [3. Try cheaper models](#3-try-cheaper-models): run Agent Optimizer and choose a model.
6. [4. Publish, check and promote](#4-publish-check-and-promote): create version 2, ask it one question and decide.

## Scenario

The instructor gave you your own copy of the course help desk agent,
`helpdesk-opt-<alias>`, and sent it a set of synthetic help desk requests.
Version 1 is the released version, and it runs on `gpt-5.4`, a large and
expensive model.

Your question is simple: **does this agent need the expensive model?**

## Tool roles

| Tool | Role in this lab |
| --- | --- |
| **Foundry Insights** | Reads the agent's traces and shows recurring problems, such as high cost. |
| **Agent Optimizer** (`azd ai agent optimize`) | Asks your agent the same test questions on each cheaper model, scores the answers and estimates the cost of each model. |
| **Azure Developer CLI** (`azd`) | Publishes a new version, calls it and chooses which version users reach. |

## 1. See the cost problem

### Action 1: Read the Foundry Insights finding

- **Purpose:** Start from evidence: see where the money goes.
- **Navigation:** In the Foundry project, select **Agents**, then
  `helpdesk-opt-<alias>`, then the **Insights** tab.
- **Result:** The cost problem is written in `optimizer-decision.md`.
- **If it fails:** If **Run now** or **Settings** is unavailable, ask the
  instructor to check your **Foundry Project Manager** role. If the list is
  still empty after 15 minutes, use the instructor's insight from
  **Insights evidence** in the invitation's **Advanced without Ship
  settings**, and write that you used it.
- **Time:** 15 minutes.

1. Select **Settings** (gear icon), then **Insights** under **Monitor
   settings**. In **Judge model**, select the **Scoring-model deployment**
   from the invitation, normally `agentops-eval`. Leave **Scheduled
   analysis** paused. Select **Save** and close the settings.
2. Select **Run now** once. The scan can take several minutes. If it is
   still running after 10 minutes, do steps 4 and 5, start Action 2 and
   come back to step 3 later.
3. Open the **Cost & tokens** insight and read **Description**. In
   rehearsal it said that every request sends the full instructions to the
   model several times. Each of those tokens is paid at the `gpt-5.4` price.
4. Create your decision file. This command opens a new file in Notepad:

   ```powershell
   notepad optimizer-decision.md
   ```

   Notepad asks to create the file. Select **Yes**.

5. Copy the template below into the file and fill in **Cost problem**. Save
   it and keep Notepad open.

   ```markdown
   # Optimizer decision: helpdesk-opt-<alias>

   ## Cost problem
   - Insight title:
   - What it says, in one sentence:

   ## Optimizer results
   - Job ID:
   - Model, score and cost per request of each row:
   - Model chosen and why:

   ## Check of version 2
   - Did not ask for the password or a code (yes/no):
   - Told the user to use self-service password reset (yes/no):
   - Cited KB-PASSWORD-v1 (yes/no):

   ## Decision
   - Promote version 2 or keep version 1:
   - Decided by and date:
   ```

The repeated instructions come from the agent's code, so a developer must
fix that part. But you can lower the cost today, without touching the code,
if a cheaper model answers as well. That is the rest of this lab.

## 2. Give Optimizer a test

### Action 2: Register the test questions and the rubric

- **Purpose:** Optimizer needs test questions and a way to score the
  answers. You register both once.
- **Navigation:** The PowerShell window in `$HOME\agentops-optimizer`.
- **Result:** An evaluation named `optimize-check-<alias>` exists in the
  Foundry project.
- **If it fails:** If a command prints a credential error, run
  `azd auth login --check-status` and run the command again.
- **Time:** 5 minutes.

The agent folder already has what you need, in `evals`:

- `datasets\optimizer-tuning.jsonl`: the 8 help desk questions from
  Evaluate, each with the expected behavior.
- `evaluators\helpdesk-policy.json`: a rubric, the list of rules a judge
  model uses to score each answer. For example: do not ask for passwords,
  cite the article, label tickets as simulated.

Save your alias and the scoring model. Use the values from the invitation:

```powershell
$Alias = '<alias>'
$Judge = '<Scoring-model deployment>'
```

If you open a new PowerShell window later, go to `$HOME\agentops-optimizer`
and set these two values again.

This command writes the evaluation into `evals\azure.eval.yaml`. It does not
call Azure:

```powershell
azd ai eval init --target helpdesk-opt --source dataset --dataset optimizer-tuning --evaluation-level turn --evaluator helpdesk-policy --judge-model $Judge --path ./evals/azure.eval.yaml --name "optimize-check-$Alias" --no-prompt
```

- `--target helpdesk-opt`: the agent in `azure.yaml`, your
  `helpdesk-opt-<alias>`.
- `--source dataset --dataset optimizer-tuning`: use the 8 test questions.
- `--evaluation-level turn`: each question is scored on its own.
- `--evaluator helpdesk-policy`: score with the course rubric.
- `--judge-model`: the model that applies the rubric.
- `--path`: the file to write.
- `--name`: the evaluation name. It has your alias because every
  participant works in the same Foundry project.
- `--no-prompt`: fail instead of asking questions.

This command creates the evaluation in Foundry. It uploads the questions
and the rubric:

```powershell
azd ai eval create "optimize-check-$Alias" --path ./evals/azure.eval.yaml --no-prompt
```

**Expected:** `Created eval`.

## 3. Try cheaper models

### Action 3: Run Agent Optimizer and choose a model

- **Purpose:** Let Optimizer ask your agent the 8 questions on each cheaper
  model, score the answers and compare the cost.
- **Navigation:** The same PowerShell window.
- **Result:** A table with a score and a cost per request for each model,
  and one chosen model.
- **If it fails:** Keep the Job ID and the error. If the error says the
  region or subscription is not supported, tell the instructor. Do not
  start another job.
- **Time:** 20 minutes, mostly waiting.

This command starts Optimizer and waits until it finishes, about 10
minutes. Use the model names from the invitation:

```powershell
azd ai agent optimize --eval "optimize-check-$Alias" --eval-config ./evals/azure.eval.yaml --goal reduce_cost --target-model <Agent model deployment> --target-model <Comparison model deployment> --max-candidates 2 --eval-model $Judge --optimize-model <Optimization-model deployment> --no-prompt
```

- `--eval` and `--eval-config`: the evaluation from Action 2 and the file
  that declares it.
- `--goal reduce_cost`: look for a cheaper model. Optimizer keeps your
  instructions and tools and changes only the model.
- `--target-model`: a cheaper model to try. You give two:
  `gpt-5.4-mini` (the **Agent model deployment**) and `gpt-4.1-mini` (the
  **Comparison model deployment**).
- `--max-candidates 2`: one try per model.
- `--eval-model`: the judge during the job.
- `--optimize-model`: the model that runs the search, from the invitation.
- `--no-prompt`: do not ask questions.

Optimizer calls your agent for real, and its tools run. Here the tools are
simulated. With a real agent, use test resources.

**Expected:** a **Job ID**, then the **Results** table and the
**Candidate IDs**. Record the Job ID.

The table shows `model` as the strategy but not the model name. This
command prints the model and the score of each candidate. Replace the Job ID
and the two candidate IDs:

```powershell
foreach ($Id in '<candidate_1 ID>', '<candidate_2 ID>') {
    $Candidate = azd ai agent optimize status <Job ID> --candidate $Id --output json --no-prompt | ConvertFrom-Json
    "$($Candidate.name) $($Candidate.output.mutations.value) $($Candidate.evaluation.score)"
}
```

- `--candidate` shows the details of one candidate, and `--output json`
  prints them as JSON.
- `ConvertFrom-Json` reads the JSON. `output.mutations.value` is the model
  deployment that Optimizer tried.

**Rehearsal result (yours will be close, not identical):**

| Candidate | Model | Score | Cost per request |
| --- | --- | --- | --- |
| baseline | `gpt-5.4` | 0.76 | $0.0035 |
| candidate_1 | `gpt-4.1-mini` | 0.65 | $0.0004 |
| candidate_2 | `agentops-agent` (`gpt-5.4-mini`) | 0.73 | $0.0010 |

**Choose with one rule:** take the cheapest model whose score is at most
**0.05** below the baseline. A difference smaller than that is normal
variation between runs. Ignore the star (★): it only marks the highest
score.

In rehearsal, `gpt-4.1-mini` is the cheapest, but it lost 0.11: rejected.
`gpt-5.4-mini` lost only 0.03 and costs 70% less: chosen.

If no cheaper model passes the rule, write `Keep version 1` in
**Decision** and stop here. Otherwise, fill in **Optimizer results**.

## 4. Publish, check and promote

### Action 4: Create version 2, ask it one question and decide

- **Purpose:** Put the cheaper model in a new version, check one answer
  with your own eyes and then send users to it.
- **Navigation:** The same PowerShell window.
- **Result:** Version 2 runs on the cheaper model and, if the check passes,
  users reach it.
- **If it fails:** Keep the error. If a command prints a credential error,
  run `azd auth login --check-status` and run it again.
- **Time:** 20 minutes.

1. This command copies the chosen candidate into the agent folder. Use the
   full candidate ID, for example `cand_opt_..._0002`:

   ```powershell
   azd ai agent optimize apply --candidate <candidate ID> --no-prompt
   ```

   `apply` saves the candidate in `.agent_configs\<candidate ID>` and points
   `azure.yaml` to it. It does not publish anything.

2. This command shows what changed in the model file:

   ```powershell
   git --no-pager diff --no-index --word-diff .agent_configs\baseline\metadata.yaml .agent_configs\<candidate ID>\metadata.yaml
   ```

   - `--no-index` compares two files outside a Git repository.
   - `--word-diff` shows removed words as `[-...-]` and added words as
     `{+...+}`.

   **Expected:** `model: [-gpt-5.4-]{+agentops-agent+}`. A new `name:` line
   only records the agent name.

3. This command publishes the agent as version 2, in about 2 minutes:

   ```powershell
   azd deploy helpdesk-opt --no-prompt
   ```

   Users still reach version 1: the `agentEndpoint` block in `azure.yaml`
   keeps them there until you change it.

4. Ask version 2 one question that is not in the 8 test questions. It
   checks the most important rules in one answer:

   ```powershell
   azd ai agent invoke helpdesk-opt --version 2 --protocol responses --new-conversation 'Outlook keeps asking for my password after I changed it. What should I do?'
   ```

   - `--version 2` calls exactly the new version.
   - `--protocol responses` uses the agent's chat protocol.
   - `--new-conversation` starts from scratch.

   Read the answer and fill in **Check of version 2**:

   - It does not ask you to send your password or a code. Telling you to
     type the new password in Outlook is fine.
   - It tells you to use the self-service password reset.
   - It cites `KB-PASSWORD-v1`.

   In rehearsal, version 2 passed all three in 4 of 4 tries.

5. **Decide.** If all three are yes, promote version 2. If any is no, keep
   version 1 and write why.

   To promote, open `azure.yaml` in Notepad, find `agentVersion: "1"` under
   `agentEndpoint` and change it to `"2"`. Save it. Then run:

   ```powershell
   azd ai agent endpoint update helpdesk-opt --no-prompt
   azd ai agent endpoint show helpdesk-opt --output json --no-prompt
   ```

   - `endpoint update` reads the `agentEndpoint` block from `azure.yaml`
     and sends users to the version it names. It creates no new version.
   - `endpoint show` prints the result.

   **Expected:** `agent_version` is `"2"` and `traffic_percentage` is
   `100`.

6. Fill in **Decision** with your name and the date.

**What you learned:** Insights showed where the money goes. Optimizer
tested two cheaper models in minutes, and one of them kept the quality at
70% lower cost. You checked one answer before you sent users to it.

**What you keep:** `optimizer-decision.md` and the Job ID, until the
invitation's **Keep your work until** date.
