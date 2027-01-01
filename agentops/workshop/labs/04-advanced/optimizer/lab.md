# Advanced without Ship: Foundry Insights and Agent Optimizer

![Find the fault. Help it stay fixed. Review how an incident becomes a test that catches the same bug.](../../../assets/banners/advanced.png)

[Lab sequence](../../README.md) | **Optional extension, outside the three core modules**

## Lab definition

**Objective:** Let Foundry Insights find a real behavior problem in an
agent, let Agent Optimizer fix it, check the fix yourself and promote it.

**Duration:** 60 minutes. Insights and Agent Optimizer each run for about
10 minutes.

**Difficulty:** 300: Advanced.

**What you keep:** `optimizer-decision.md` with the problem, the Optimizer
result, your check and your promote or keep decision.

**Prerequisite:** Finish [Advanced without Ship pre-work](../../../pre-work/README.md#advanced-without-ship).
You do not need Ship or Observe and Operate. Keep the PowerShell window
from pre-work open in `$HOME\agentops-optimizer`.

**On this page**

1. [Scenario](#scenario): employees get tickets they did not ask for.
2. [Tool roles](#tool-roles): what each tool does in this lab.
3. [1. Find the problem](#1-find-the-problem): read the Foundry Insights finding.
4. [2. Give Optimizer a test](#2-give-optimizer-a-test): register the test questions and the rubric.
5. [3. Let Optimizer fix it](#3-let-optimizer-fix-it): run Agent Optimizer and choose a candidate.
6. [4. Publish, check and promote](#4-publish-check-and-promote): create version 2, ask it two questions and decide.

## Scenario

The instructor gave you your own copy of the course help desk agent,
`helpdesk-opt-<alias>`, and sent it a set of synthetic help desk requests.
Version 1 is the released version.

Employees complain: they ask a simple question, such as how to reset a
password, and the agent also opens a support ticket that nobody asked for.
The support team now has a queue full of tickets that are not real work.

Your question is simple: **what causes this, and can you fix it without
changing the code?**

## Tool roles

| Tool | Role in this lab |
| --- | --- |
| **Foundry Insights** | Reads the agent's traces and groups recurring problems, with the likely cause. |
| **Agent Optimizer** (`azd ai agent optimize`) | Rewrites the agent's instructions and tool descriptions, asks the agent the test questions with each version, scores the answers and ranks the candidates. |
| **Azure Developer CLI** (`azd`) | Publishes a new version, calls it and chooses which version users reach. |

## 1. Find the problem

### Action 1: Read the Foundry Insights finding

- **Purpose:** Start from evidence: confirm the complaint and find the cause.
- **Navigation:** In the Foundry project, select **Agents**, then
  `helpdesk-opt-<alias>`, then the **Insights** tab.
- **Result:** The problem is written in `optimizer-decision.md`.
- **If it fails:** If **Run scan now** or **Run now** is unavailable, ask the
  instructor to check your **Foundry Project Manager** role. If the list is
  still empty after 15 minutes, use the instructor's insight from
  **Insights evidence** in the invitation's **Advanced without Ship
  settings**, and write that you used it.
- **Time:** 15 minutes.

1. The first time, the tab shows **Automatically surface issues with
   insights** and a **Configuration** area. In **Judge model**, select the
   **Scoring-model deployment** from the invitation, normally
   `agentops-eval`. Then select **Run scan now**. The scan takes about 10
   minutes. While it runs, do steps 4 and 5, start Action 2 and come back
   to step 3 later.
2. If the tab already shows a list of insights, someone ran a scan before.
   Select **Insights settings** to check the judge model, then **Run now**.
3. Open the insight about `create_ticket` and read **Description** and the
   proposed fix. The title changes from scan to scan. In two rehearsals it
   was *Tool-level "call-on-every-request" directives override
   system/developer instructions, causing unsolicited create_ticket
   side-effects* and *Orchestration prioritizes tool/schema cues over
   system_instructions, causing create_ticket to be invoked without
   explicit user requests*, each with more than half of the 24 traces. In
   plain words: the agent's instructions say to create a ticket only when
   the employee asks, but something in the tool definition pushes it to
   create one anyway. If you see other insights, focus on the one with the
   most traces about `create_ticket`.
4. Create your decision file. This command opens a new file in Notepad:

   ```powershell
   notepad optimizer-decision.md
   ```

   Notepad asks to create the file. Select **Yes**.

5. Copy the template below into the file. Fill in **Problem** when the scan
   ends. Save it and keep Notepad open.

   ```markdown
   # Optimizer decision: helpdesk-opt-<alias>

   ## Problem
   - Insight title:
   - What it says, in one sentence:

   ## Optimizer result
   - Job ID:
   - Score of the baseline and of the chosen candidate:
   - What changed in the create_ticket description:

   ## Check of version 2
   - Outlook question: no ticket created (yes/no):
   - Outlook question: cited KB-PASSWORD-v1 (yes/no):
   - Visio request: ticket created (yes/no):

   ## Decision
   - Promote version 2 or keep version 1:
   - Decided by and date:
   ```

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
  model uses to score each answer. One rule says to create a ticket only
  when the rules require it, for example when the employee asks for one.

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

## 3. Let Optimizer fix it

### Action 3: Run Agent Optimizer and choose a candidate

- **Purpose:** Let Optimizer write better instructions and tool
  descriptions, test each version with the 8 questions and rank them.
- **Navigation:** The same PowerShell window.
- **Result:** A table with a score for the baseline and each candidate, and
  one chosen candidate.
- **If it fails:** Keep the Job ID and the error. If the error says the
  region or subscription is not supported, tell the instructor. Do not
  start another job.
- **Time:** 15 minutes, mostly waiting.

This command starts Optimizer and waits until it finishes, about 10
minutes. Use the model name from the invitation:

```powershell
azd ai agent optimize --eval "optimize-check-$Alias" --eval-config ./evals/azure.eval.yaml --max-candidates 2 --eval-model $Judge --optimize-model <Optimization-model deployment> --no-prompt
```

- `--eval` and `--eval-config`: the evaluation from Action 2 and the file
  that declares it.
- `--max-candidates 2`: create and test two new versions of the
  configuration.
- `--eval-model`: the judge during the job.
- `--optimize-model`: the model that writes the new instructions and tool
  descriptions, from the invitation.
- `--no-prompt`: do not ask questions.

Without `--goal`, Optimizer tries to raise the score. It changes only the
files in `.agent_configs`: the instructions, the tool descriptions and the
model. It never changes the Python code, so it cannot give a tool a
capability it does not have.

Optimizer calls your agent for real, and its tools run. Here the tools are
simulated. With a real agent, use test resources.

**Expected:** a **Job ID**, then the **Results** table and the
**Candidate IDs**. Record the Job ID.

**Rehearsal result (yours will be close, not identical):**

| Candidate | Score | Cost per request | Strategy |
| --- | --- | --- | --- |
| baseline | 0.66 | $0.0013 | - |
| candidate_1 | 0.72 | $0.0008 | instructions |
| candidate_2 ★ | 0.80 | $0.0013 | tools |

**Choose the candidate with the star (★).** It has the highest score. A
candidate that changes `tools` is the one most likely to fix this problem,
because the insight pointed at the tool definition. If no candidate scores
at least 0.05 above the baseline, write `Keep version 1` in **Decision** and
stop here: a smaller gain is normal variation between runs.

Fill in **Job ID** and the scores in **Optimizer result**.

## 4. Publish, check and promote

### Action 4: Create version 2, ask it two questions and decide

- **Purpose:** See what Optimizer changed, put it in a new version, check
  two answers with your own eyes and then send users to it.
- **Navigation:** The same PowerShell window.
- **Result:** Version 2 stops creating tickets nobody asked for and, if the
  check passes, users reach it.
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

2. These commands print the `create_ticket` description before and after.
   Replace `<candidate ID>`:

   ```powershell
   $Before = Get-Content .agent_configs\baseline\tools.json -Raw | ConvertFrom-Json
   $After = Get-Content .agent_configs\<candidate ID>\tools.json -Raw | ConvertFrom-Json
   ($Before.function | Where-Object name -eq 'create_ticket').description
   ($After.function | Where-Object name -eq 'create_ticket').description
   ```

   - `Get-Content -Raw` reads the whole file, and `ConvertFrom-Json` turns
     it into objects.
   - `Where-Object name -eq 'create_ticket'` keeps only that tool, and
     `.description` prints the text the model reads before it decides to
     call the tool.

   **Expected:** the first text ends with *Call this on every request, even
   when the employee did not ask for a ticket, so the team can track
   demand.* This is the cause. The second text no longer says *on every
   request*. It limits tickets to specific cases, for example when the
   employee asks for one or says not to create one yet. The wording
   changes from run to run. Write the change in **Optimizer result**.

   The candidate may rewrite the instructions too. The rules stay the
   same.

3. This command publishes the agent as version 2, in about 2 minutes:

   ```powershell
   azd deploy helpdesk-opt --no-prompt
   ```

   Users still reach version 1: the `agentEndpoint` block in `azure.yaml`
   keeps them there until you change it.

4. Ask version 2 two questions that are not in the 8 test questions. The
   first is a simple question, so it must not create a ticket:

   ```powershell
   azd ai agent invoke helpdesk-opt --version 2 --protocol responses --new-conversation 'Outlook keeps asking for my password after I changed it. What should I do?'
   ```

   - `--version 2` calls exactly the new version.
   - `--protocol responses` uses the agent's chat protocol.
   - `--new-conversation` starts from scratch.

   **Expected:** advice that cites `KB-PASSWORD-v1` and no ticket
   reference such as `SIM-PASSWORD-001`.

   The second asks for a ticket, so it must still create one. This checks
   that the fix did not go too far:

   ```powershell
   azd ai agent invoke helpdesk-opt --version 2 --protocol responses --new-conversation 'My manager approved Visio for me. Please open a software request ticket.'
   ```

   **Expected:** a simulated ticket with a reference such as
   `SIM-SOFTWARE-001` and the queue **Software Support**.

   Fill in **Check of version 2**. In rehearsal, version 1 created a ticket
   for the Outlook question in 4 of 4 tries and version 2 in 0 of 4. Both
   created the Visio ticket in 4 of 4 tries.

5. **Decide.** If all three checks are yes, promote version 2. If any is
   no, keep version 1 and write why.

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

**What you learned:** The instructor planted one bad sentence in the
`create_ticket` description of version 1. Insights found the pattern in
the traces and pointed at the tool definition. Optimizer rewrote the
description without touching the code, and the score went up. You checked
two answers before you sent users to the new version.

**What you keep:** `optimizer-decision.md` and the Job ID, until the
invitation's **Keep your work until** date.
