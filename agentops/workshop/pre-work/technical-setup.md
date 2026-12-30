# AgentOps workshop: instructor technical setup

![Set the stage. Let the learning happen. Prepare the essentials so the group can focus on the agent.](../assets/banners/instructor.png)

**For the instructor only.** You prepare the environment, deploy the agent
versions, run the evaluations yourself and invite the class.
Participants do not use this page; they follow [participant pre-work](README.md).
How to teach each module is in the [instructor guide](../instructor-guide/README.md).

**Your route.** This page is the start and the end. Steps 2 and 3 happen on
other pages; each ends with a **Next** link that brings you to the following
step. Keep the same PowerShell window open from step 1 to step 3.

**Opened a new PowerShell window?** Closing the window or restarting the
computer keeps your files, the workspace, the results and the Azure resources.
It loses only the PowerShell variables, such as `$RepoRoot`, `$ProjectEndpoint`
and `$Baseline`. In the new window, before continuing:

1. Set `$RepoRoot` with the **Clone already exists** block in
   [Set the course folder](#set-the-course-folder).
2. **Before** [step 1 of the agent deployment](../labs/shared/helpdesk-agent/README.md#1-connect-the-folder-to-your-project)
   saves the project values, run the first block of
   [Foundry environment step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in)
   again. It reads the project values and signs you in.
3. **After** that step, run [Restore the project values](#restore-the-project-values)
   instead. It reads the saved values, so you do not type them again.
4. In the Evaluate section, follow the new-window note in item 2. You only
   paste the four values again; the workspace already exists.

<a id="restore-the-project-values"></a>

#### Restore the project values

Step 1 of the agent deployment saves the project values in the agent's `azd`
environment, a file in the `.azure` folder of the agent folder. That file stays
on your computer after the window closes, and Git ignores it.

**What this block does:** reads the saved values back into the same
PowerShell variables that Foundry environment step 5 creates, then selects the
workshop subscription. It creates nothing in Azure.

```powershell
$AgentFolder = "$RepoRoot\agentops\workshop\labs\shared\helpdesk-agent"
$Saved = azd env get-values --cwd $AgentFolder --output json | ConvertFrom-Json
if (-not $Saved.AZURE_AI_PROJECT_ID) {
    throw 'No saved project values. Run Foundry environment step 5 and step 1 of the agent deployment first.'
}
$TenantId = $Saved.AZURE_TENANT_ID
$SubscriptionId = $Saved.AZURE_SUBSCRIPTION_ID
$ResourceGroup = $Saved.AZURE_RESOURCE_GROUP
$ProjectId = $Saved.AZURE_AI_PROJECT_ID
$FoundryResource = $Saved.AZURE_AI_ACCOUNT_NAME
$ProjectName = $Saved.AZURE_AI_PROJECT_NAME
$ProjectEndpoint = $Saved.AZURE_AI_PROJECT_ENDPOINT
$ModelDeployment = $Saved.AZURE_AI_MODEL_DEPLOYMENT_NAME
$JudgeDeployment = $Saved.AGENTOPS_JUDGE_DEPLOYMENT
if (-not $JudgeDeployment) {
    $JudgeDeployment = (Read-Host 'Scoring deployment name (normally agentops-eval)').Trim()
    azd env set AGENTOPS_JUDGE_DEPLOYMENT $JudgeDeployment --cwd $AgentFolder
}
az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) {
    az login --tenant $TenantId --output none
    az account set --subscription $SubscriptionId
    if ($LASTEXITCODE -ne 0) { throw 'Approved subscription unavailable.' }
}
"Project: $ProjectName | Endpoint: $ProjectEndpoint"
```

- `azd env get-values` prints every value saved in the `azd` environment.
  `--cwd $AgentFolder` runs it as if PowerShell were in the agent folder, so
  it works from any folder. `--output json` prints the values as JSON, and
  `ConvertFrom-Json` turns them into an object whose fields have the same names.
- Each `$Name = $Saved.NAME` line copies one saved value into the variable the
  later steps use.
- The scoring deployment name is asked only if the environment was saved
  before this value was added to it. `azd env set` then saves it too.
- `az account set --subscription` selects the workshop subscription. The Azure
  CLI sign-in survives a new window, so `az login --tenant` runs only when the
  sign-in has expired.

**Expected result:** the last line shows your project name and endpoint.

| Step | Where you do it | What you get |
| --- | --- | --- |
| 1. [Get the files and tools](#1-get-the-files-and-tools) | This page | The course files and the tools on your computer |
| 2. [Create or reuse the Foundry environment](#2-create-or-reuse-the-foundry-environment) | [Foundry environment setup](foundry-environment.md) | Project, models, monitoring, access and sign-in |
| 3. [Deploy the help desk agent](#3-deploy-the-help-desk-agent) | [Help desk deployment](../labs/shared/helpdesk-agent/README.md) | Baseline and candidate versions, saved in `versions.txt` |
| 4. [Prepare your module](#4-prepare-your-module) | Back on this page | Each lab run once by you; for Ship, the class repository |
| 5. [Invite and rehearse](#5-invite-and-rehearse) | This page | A participant-tested invitation |
| 6. [Final check before the workshop](#final-check-before-the-workshop) | This page | A lab or demo decision for each module |
| 7. [Retention and cleanup](#retention-and-cleanup) | This page | Workshop resources removed after the retention date |

**Project and agent already deployed for an earlier workshop?** Reuse them. Start with [access and rehearsal](#rehearse-with-participant-access).
Do not redeploy agents just to teach again.

Two other people may be involved: the **Azure administrator** grants project
permissions, and the **workshop organizer** owns the schedule and the class
list. You may cover these roles yourself.

<a id="common-preparation"></a>

Do steps 1 to 3 **once for the whole workshop**: every module uses the same
files, Foundry project and agent versions. Then do step 4 once for each module
you teach, and step 5 once. This also applies when you teach only Ship, Observe
and Operate, or Advanced.

<a id="1-prepare-the-instructor-machine"></a>

## 1. Get the files and tools

<a id="a-download-the-workshop-source-and-open-powershell"></a>

### A. Get the course files and open PowerShell

Open PowerShell and run `git --version`. If Git is missing, use the
[Git installation instructions](README.md#use-a-prepared-machine-or-install-only-missing-tools).
Run one block at a time. If a command fails, stop before running the next one.

#### Set the course folder

Every command on these pages finds the course files through `$RepoRoot`, the
folder that holds your clone. Set it first.

**First time:** open PowerShell in the folder where you want to keep the
course files. The clone will be created in an `AzureAIGovernance` subfolder
there, the repository's own name:

```powershell
$RepoRoot = Join-Path $PWD.Path 'AzureAIGovernance'
```

**Clone already exists** (an earlier workshop, or you reopened PowerShell):
use the full path of that clone, wherever PowerShell is open, and check it:

```powershell
$RepoRoot = 'C:\full\path\to\AzureAIGovernance'
Test-Path "$RepoRoot\agentops\workshop"
```

**Expected result:** `True`. If you see `False`, the path is not the course
clone: correct it before continuing.

#### Download or update the files

**First time?** Download the course files:

**What this block does:** downloads only the `agentops` folder. The repository
also holds other, unrelated projects that the workshop does not use.

```powershell
git clone --filter=blob:none --sparse --branch main https://github.com/placerda/AzureAIGovernance.git $RepoRoot
git -C $RepoRoot sparse-checkout set agentops
```

**Expected result:** Git finishes without an error, and `$RepoRoot` holds the
`agentops` folder plus a few repository files such as `README.md`. Skip the rest of this section and go to step B.

**Already have the clone?** Check its remote and the branch before updating:

```powershell
git -C $RepoRoot remote get-url origin
git -C $RepoRoot status --short --branch
```

**Expected result:**

```text
https://github.com/placerda/AzureAIGovernance.git
## main...origin/main
```

The first line is the course repository (the `.git` suffix is optional).
`## main` means you are on the `main` branch, and no lines below it means you
have no local changes. If the output differs:

- **Another URL:** this folder is not the course clone. Set the course folder
  again, or make a new clone in an empty folder.
- **Another branch name after `##`:** run `git -C $RepoRoot switch main`.
- **File lines below `##`:** you changed course files. Commit or save them
  elsewhere first.

Then update:

```powershell
git -C $RepoRoot pull --ff-only origin main
```

**Expected result:** a list of updated files, or `Already up to date.`

Keep this PowerShell window open: later steps use `$RepoRoot`. If you close
it, set `$RepoRoot` again with the **Clone already exists** block in
[Set the course folder](#set-the-course-folder). You do not need to clone or
update again.

If you change course files, push them to `main` before the class.

<a id="b-install-only-the-tools-your-role-needs"></a>

### B. Install the deployment tools

Follow the [Python 3.11 and Azure CLI tool checks](README.md#use-a-prepared-machine-or-install-only-missing-tools).
Then run `azd version`. If it is not recognized, run `winget install microsoft.azd`
or use the [Windows azd installer](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd?pivots=os-windows).
If you install a tool, reopen PowerShell and set `$RepoRoot` again with the
**Clone already exists** block in [Set the course folder](#set-the-course-folder).

Check that Azure Developer CLI can deploy Foundry agents:

```powershell
azd ai agent --help
```

If the agent commands are missing, install the extension and run the help
command again. Continue when it shows the available agent commands.

```powershell
azd extension install microsoft.foundry
```

Any text editor works. You don't need VS Code or a VS Code extension.

<a id="prepare-and-check-the-evaluation-tools"></a>

### C. Install and check the AgentOps Accelerator CLI

The [AgentOps Accelerator](https://aka.ms/agentops-accelerator) CLI (`agentops`)
sends the test requests to Foundry and brings back the scores. Install it now,
before creating anything in Azure, so that a package problem shows up early.
Keep using the PowerShell window from step A.

The CLI is installed once in the workshop folder, and every lab uses it from
there. Go to that folder:

```powershell
Set-Location "$RepoRoot\agentops\workshop" -ErrorAction Stop
```

If PowerShell cannot find the path, `$RepoRoot` is wrong: set it again.

If the tool is not installed yet, create its Python environment, activate it
and install the pinned packages. Run one line at a time. If `.venv` already
exists, skip the first line. The same lines upgrade an existing `.venv` to the
pinned version.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install uv
python -m uv pip install -r requirements.txt
```

What each line does:

- `py -3.11 -m venv .venv` creates a Python 3.11 environment in `.venv`, the
  folder every lab uses.
- `.\.venv\Scripts\Activate.ps1` activates it. The prompt starts with
  `(.venv)`, and `python` and `agentops` in this window now come from `.venv`,
  from any folder.
- `python -m pip install uv` uses pip once to install
  [uv](https://docs.astral.sh/uv/), a faster package installer, inside `.venv`.
- `python -m uv pip install` installs the packages with uv into the active
  `.venv`. `-r requirements.txt` reads the pinned list. uv verifies the SHA-256
  hash of the AgentOps Accelerator wheel and stops if it differs.

Activation lasts only for the current window. In a new window, activate again
with `& "$RepoRoot\agentops\workshop\.venv\Scripts\Activate.ps1"`, which works
from any folder. If PowerShell says that running scripts is disabled, run
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first. It applies
only to that window.

> **Note: if uv is not available or not approved.** Replace the last two lines
> with one pip command. It installs the same pinned versions and checks the
> same hash:
>
> ```powershell
> python -m pip install -r requirements.txt
> ```

> **Note: where the CLI comes from.** `requirements.txt` installs AgentOps
> Accelerator 1.0.0 from its
> [GitHub release](https://github.com/Azure/agentops/releases/tag/v1.0.0).
> It is the same file that PyPI publishes, and uv or pip checks its SHA-256 hash.
> To install the same version from PyPI instead, run:
>
> ```powershell
> python -m pip install "agentops-accelerator==1.0.0"
> ```
>
On any machine, check that the packages are compatible and that the CLI
prints its version:

```powershell
& "$RepoRoot\agentops\workshop\.venv\Scripts\Activate.ps1"
python -m pip check
agentops --version
```

- The first line activates the workshop `.venv` from any folder. `&` runs the
  script at that full path.
- `python -m pip check` confirms that the installed packages satisfy each
  other's version requirements, whichever tool installed them.
- `agentops --version` prints the installed CLI version.

**Expected result:** `No broken requirements found.` and `agentops 1.0.0`.
The labs require exactly this version. If you see another version, run the
install block above again.

If PowerShell says that `Activate.ps1` **is not recognized**, `$RepoRoot` is
empty or wrong in this window, or `.venv` was not created. Set `$RepoRoot`
again as in step A. If it is right and `.venv` is missing, run the install
block above.

If a package fails to install, send the package name and `requirements.txt` to
your software administrator. Ask them to publish those exact versions in your
approved package source, or to give you a prepared machine. Don't switch to
older versions, because participants must use the same versions.

When both checks pass, return to the course folder:

```powershell
Set-Location -LiteralPath $RepoRoot
```

<a id="c-obtain-approved-values-and-authenticate"></a>

## 2. Create or reuse the Foundry environment

**Done on another page.** Open [Foundry environment setup](foundry-environment.md)
and follow it to the end. It creates the Foundry project with its two model
deployments, or reuses a project your organization already approved. Its last
**Next** link takes you to step 3.

The tools from step 1 do not create any Azure resources.

<a id="instructoradmin-prepare-the-shared-help-desk-agent"></a>

## 3. Deploy the help desk agent

The **baseline** is the earlier version used for comparison. The **candidate**
is the version participants will test.

**Done on another page.** Open [help desk deployment](../labs/shared/helpdesk-agent/README.md)
and follow steps 1 to 4. You deploy straight from your clone: the folder
already holds the agent code and its deployment settings. It deploys the
baseline and the candidate and sends test requests. Its last **Next** link
brings you back here, to step 4.

**Agent already deployed for an earlier workshop?** Skip the deployment and
keep the `versions.txt` saved then.

Continue below only after both versions answer and their tool results are
visible. A successful local installation is not a deployed agent.

## 4. Prepare your module

Do this for each module you will teach, a few days before class.

### Evaluate

<a id="instructoradmin-prepare-the-evaluation-workspace"></a>
<a id="3-instructoradmin-rehearse-the-public-cli-and-retain-the-baseline"></a>
<a id="3-run-both-evaluations-and-save-the-results"></a>

Run the lab yourself once, exactly as participants will. This proves that
the environment, the CLI and tracing work together, and your results are the
fallback you show if a participant's run fails.

1. **Create the workspace (lab actions 1 to 4).** You can use the PowerShell
   window from the agent deployment or a new one, on another day. In a new
   window, first set `$RepoRoot` with the **Clone already exists** block in
   [Set the course folder](#set-the-course-folder), then check that the Azure
   sign-in still works:

   ```powershell
   az account show --query '{tenantId:tenantId,user:user.name}' --output table
   ```

   `az account show` prints the account the Azure CLI is signed in with.
   `--query` keeps only the tenant and user, and `--output table` prints them
   as a table. If it fails or shows another tenant, sign in again with the
   first block of
   [Foundry environment step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in).

   Print your two version URLs, then open the lab folder:

   ```powershell
   Get-Content "$RepoRoot\agentops\workshop\.local\versions.txt"
   Set-Location "$RepoRoot\agentops\workshop\labs\01-evaluate"
   ```

   Then follow [the Evaluate lab](../labs/01-evaluate/lab.md) actions 2 to 4
   in this window. Action 2 explains each command and parameter. Paste these
   values into its first block:

   | Variable | Value |
   | --- | --- |
   | `$Project` | The project endpoint from [Foundry environment step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in). |
   | `$Baseline` | The text after `Baseline: ` in `versions.txt`, saved at [the end of agent deployment](../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references). |
   | `$Candidate` | The text after `Candidate: ` in the same file. |
   | `$ScoringModel` | The judge deployment name, for example `agentops-eval`. |

   **Expected:** action 3 shows your project and candidate, and `eval analyze`
   reports `config ready` and `dataset ready`. The participants receive the
   same four values in the invitation.
2. **Run both evaluations (lab actions 7 to 9).** In the same window, run the
   baseline, wait for it to finish, then run the candidate. Each takes up to
   11 minutes and uses paid Azure services. Lab actions 5 and 6 only read the
   workspace files; you can skip them in the rehearsal.

   **Expected:** each run ends with exit `0` or `2` and writes its folder under
   `.local\workspace\runs`. `2` only means an average fell below its threshold.
   All eight requests have an answer and both scores, and action 9 shows that
   each `target.raw` matches its version URL. Exit `1` or a timeout: do not run
   again; see the recovery note below.

   **Opened a new PowerShell window after the baseline?** This happens when
   you close the window or restart the computer. The workspace and results are
   saved, but the PowerShell variables are not. Set `$RepoRoot`, run
   `Set-Location "$RepoRoot\agentops\workshop\labs\01-evaluate"`, run the first
   block of lab action 2 again, then `Set-Location .local\workspace`, and run
   the candidate. Do not run the baseline again.
3. **Open the traces (lab step 5, actions 10 to 12).** **Expected:** the
   traces for `password-basic` and `vpn-ticket` open and show the same request
   and response. If they do not, fix monitoring before class
   ([Foundry environment step 3](foundry-environment.md#3-connect-monitoring)).

Keep your results folder until class. If a run times out, follow the lab's
[recovery section](../labs/01-evaluate/lab.md#recovery-rule-for-timeout-or-failure)
instead of running it again.

#### Plan model capacity and cost

**Why this step:** each model deployment has a token and request limit per
minute that the whole class shares. If too many participants start an
evaluation in the same minute, Foundry throttles the calls and the runs slow
down. You do not need to measure anything: the model below comes from real
runs of this lab, and you only check the class size against it.

**What the model is based on.** Two complete Evaluate runs (baseline v4 and
candidate v5, 8 cases each) on December 27, 2026, read per minute from the
Foundry resource metrics, with both deployments at 230,000 tokens per minute
(TPM) and 230 requests per minute (RPM):

| Deployment | Model | Busiest minute for one person | Tokens for one 8-case run |
| --- | --- | ---: | ---: |
| `agentops-agent` | gpt-5.4-mini, Global Standard | 7,651 TPM and 16 RPM | 7,211 |
| `agentops-eval` | gpt-5-mini, Global Standard | 22,622 TPM and 15 RPM | 24,226 |

The agent and the evaluator peak in different minutes: the agent answers the
cases first, then the evaluator scores them. The evaluator's token peak is the
limit that binds first. One person uses about 10% of it.

**How many people can start at the same time.** Keeping 20% of each limit free
for retries and rate-limit estimates, **8 participants** can start the same
evaluation together. Larger classes start in groups of up to 8, with 2 minutes
between groups. A run takes about 2 to 3 minutes, so the last group waits at
most the time shown in the table.

**What one participant consumes in the whole workshop.** The estimate counts
7 evaluations of 8 cases (2 in Evaluate, 2 pipeline runs in Ship, 3 in
Advanced), 2 holdout evaluations of 4 cases and 9 direct agent calls (smoke
tests and Observe). That is about 66,000 agent tokens and 194,000 evaluator
tokens, 73 agent sessions.

**Prices used (Azure retail, USD, December 2026):**

- gpt-5.4-mini Global: $0.75 per million input tokens, $4.50 per million output tokens.
- gpt-5-mini Global: $0.25 per million input tokens, $2.00 per million output tokens.
- Hosted agent compute: $0.0994 per vCPU-hour and $0.0118 per GiB-hour.
  The agent uses 0.5 vCPU and 1 GiB. Each session is billed until the
  15-minute idle timeout, and the estimate assumes one session per call,
  which is the upper bound.

Per participant this gives about **$0.20 in model tokens** and **$1.16 in
agent compute**, so about **$1.36**. The compute share dominates because idle
sessions stay billed for 15 minutes.

| Participants | Evaluator TPM if all start together | Agent RPM if all start together | Start groups of up to 8 | Extra wait for the last group | Model tokens | Agent compute | Class total with rehearsal and 50% margin |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 49% | 35% | 1 | none | $0.98 | $5.80 | $12 |
| 10 | 98% | 70% | 2 | 2 min | $1.97 | $11.60 | $22 |
| 15 | 148% | 104% | 2 | 2 min | $2.95 | $17.40 | $33 |
| 20 | 197% | 139% | 3 | 4 min | $3.94 | $23.20 | $43 |
| 30 | 295% | 209% | 4 | 6 min | $5.91 | $34.79 | $63 |
| 40 | 393% | 278% | 5 | 8 min | $7.88 | $46.39 | $83 |
| 50 | 492% | 348% | 7 | 12 min | $9.85 | $57.99 | $104 |
| 100 | 984% | 696% | 13 | 24 min | $19.70 | $115.98 | $206 |

The two percentage columns show the load if everyone started in the same
minute, against each deployment's 230,000 TPM and 230 RPM limit. Above 100%,
calls are throttled. The last column adds one instructor rehearsal and a 50%
margin for repeated runs. It excludes Application Insights ingestion, which
is a few cents for this volume.

**Decision:**

- Up to 8 participants: everyone can start together.
- More than 8: tell the class to start the evaluation steps in the groups in
  the table. Alternatively, ask the administrator to raise both deployments to
  `participants × 28,000` TPM and `participants × 20` RPM, which keeps the
  same 20% margin, or to the nearest available quota.
- If the model, deployment size, dataset or lab steps change, the model above
  no longer applies.

[Foundry rate limits](https://learn.microsoft.com/azure/foundry/openai/how-to/quota?view=foundry)
count estimated tokens when a request arrives, so short bursts can still be
throttled below 100%. See
[hosted agent costs](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent-costs)
for how session compute is billed.

### Ship

Participants build their own release pipeline in a **class repository** that
you prepare once for the whole class. Each participant works on a branch and
deploys versions under one alias-specific agent identity, so nobody overwrites
another participant.
Allow 90 minutes for the GitHub Actions lab. Allow 120 minutes for
Azure Pipelines because participants must also create and select their
pipeline. The Azure administrator's preparation time is separate.

#### 1. Create the empty class repository

Choose the pipeline tool the class will use, GitHub Actions or Azure Pipelines,
and create an **empty** repository, with no
README, `.gitignore` or license:

- **GitHub Actions:** a public GitHub repository, for example
  `agentops-ship-class`, in an organization the participants belong to.
  If policy requires a private repository on GitHub.com, use GitHub Enterprise
  with **Required reviewers** available for that repository. GitHub Team does
  not support that rule for private repositories. See
  [GitHub deployment protection rule availability](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments#required-reviewers).
- **Azure Pipelines:** an Azure Repos repository in an Azure DevOps project the
  participants can use. When you create it, clear **Add a README**.

Give the participants write access: the **Write** role on GitHub, or the
project's **Contributors** group on Azure DevOps, which can also create pipelines.

For a public GitHub repository, files and workflow run information are visible
outside the class. The next step puts the Foundry project endpoint in
`agentops.yaml`, and pipeline logs and artifacts can contain workshop details
and evaluation results. Use only a dedicated workshop environment and
synthetic data approved for public disclosure. Do not commit credentials,
personal data or production information. Grant write access only to trusted
participants because pipeline code can use the configured Azure identity and
secrets. If the endpoint or expected outputs cannot be shared publicly, use a
private repository with the required approval capability or choose Azure
Pipelines before preparing the class.

#### 2. Push the starting files

Use the PowerShell window from [step 1](#1-get-the-files-and-tools) in which
you also ran [environment setup step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in).
If it closed, set `$RepoRoot` with the **Clone already exists** block in
[Set the course folder](#set-the-course-folder), then run
[Restore the project values](#restore-the-project-values).

The starting files are already in the workshop files you downloaded in
step 1, in the [class repository seed](../labs/02-ship/class-repo/README.md).
You only copy that folder and push it.

Before your first commit, follow **Tell Git who you are** in the
[Ship pre-work](README.md#ship) if you have not set a Git name and email.

**a) Copy the starting files.**

**What this block does:** copies the seed folder to `agentops-ship-class` in your user folder and writes your project endpoint in `agentops.yaml`.

```powershell
$ErrorActionPreference = 'Stop'
if (-not $RepoRoot -or -not $ProjectEndpoint) { throw 'Set $RepoRoot and run Restore the project values in this window first.' }
$Class = Join-Path $HOME 'agentops-ship-class'
if (Test-Path $Class) {
    if (-not (Test-Path (Join-Path $Class '.git'))) {
        throw "$Class already exists but is not the prepared class repository. Move or remove it."
    }
    $ActualClassRemote = [string](git -C $Class remote get-url origin)
    $ActualClassRemote = $ActualClassRemote.Trim()
    throw "$Class already exists with origin '$ActualClassRemote'. Reuse it only after comparing it with the class repository URL, or move it and start again."
}
Copy-Item "$RepoRoot\agentops\workshop\labs\02-ship\class-repo" $Class -Recurse
Remove-Item "$Class\README.md"
(Get-Content "$Class\agentops.yaml") -replace 'FOUNDRY_ENDPOINT', $ProjectEndpoint |
    Set-Content "$Class\agentops.yaml"
```

**b) Push to the class repository.**

**What this block does:** asks for the empty class repository's URL, then commits the files and pushes them to its `main` branch.

```powershell
Set-Location $Class
git init -b main
git add -A
git commit -m 'Prepare the Ship class repository'
git remote add origin (Read-Host 'Empty class repository URL').Trim()
git push -u origin main
```
**Expected result:** the class repository shows `azure.yaml`, `agentops.yaml`,
`turns.jsonl`, `scripts` and `src` on `main`.

#### 3. Let the pipelines sign in to Azure

**AZURE ADMINISTRATOR.** The pipelines deploy agents and run evaluations with
their own identity, never with a participant's password.

- **GitHub Actions:** create an app registration and add two
  [federated credentials](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
  for the class repository, one for the `dev` environment and one for
  `production`. Copy its **Application (client) ID**.

  GitHub uses an
  [immutable subject](https://learn.microsoft.com/entra/workload-id/workload-identities-github-immutable-subjects)
  for repositories created, renamed or transferred since July 15, 2026, so a
  new class repository almost always uses it. The portal's **GitHub Actions**
  scenario builds the older name-based subject, which then fails with
  `AADSTS700213: No matching federated identity record found`. Read the
  prefix that the class repository actually sends:

  **What this block does:** prints the subject prefix that GitHub puts in the
  class repository's sign-in token. Read-only.

  ```powershell
  gh api repos/<owner>/<class-repository>/actions/oidc/customization/sub --jq .sub_claim_prefix
  ```

  `gh api` calls the GitHub REST API with your GitHub CLI sign-in.
  `repos/<owner>/<class-repository>/actions/oidc/customization/sub` is the
  repository's OIDC subject setting. Replace `<owner>` and
  `<class-repository>` with the class repository's owner and name.
  `--jq .sub_claim_prefix` prints only the prefix, for example
  `repo:contoso@5544123/agentops-class@821093847`.

  In each federated credential, choose **Other issuer**, set **Issuer** to
  `https://token.actions.githubusercontent.com` and set **Subject identifier**
  to the printed prefix followed by `:environment:dev` or
  `:environment:production`. If the prefix has no `@` numbers, the repository
  still uses name-based subjects, and the portal's **GitHub Actions** scenario
  with entity type **Environment** works as is.
- **Azure Pipelines:** in the Azure DevOps project, open **Project settings >
  Service connections** and create an **Azure Resource Manager** connection with
  [workload identity federation](https://learn.microsoft.com/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops),
  scoped to the workshop resource group. Name it `agentops-azure` and select
  **Grant access permission to all pipelines**.

Then give that identity **Foundry User** on the parent Foundry resource so the
evaluation judge can run inference. Preserve **Foundry User** and
**Contributor** on the workshop Foundry project for deployment. Use the same
**Access control (IAM)** steps as
[environment setup step 4](foundry-environment.md#4-give-people-access).

#### 4. Add the class settings

Every pipeline reads the same settings: which project to deploy to, which
models to use and where to send traces. You enter them once, in the class
repository.

**a) Print the values you already have.**

**What this block does:** prints the project values from [environment setup step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in). Read-only. In a new window, run
[Restore the project values](#restore-the-project-values) first.

```powershell
[ordered]@{
    AZURE_TENANT_ID = $TenantId
    AZURE_SUBSCRIPTION_ID = $SubscriptionId
    AZURE_RESOURCE_GROUP = $ResourceGroup
    AZURE_AI_PROJECT_ID = $ProjectId
    FOUNDRY_PROJECT_ENDPOINT = $ProjectEndpoint
    AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $ProjectEndpoint
    AZURE_AI_MODEL_DEPLOYMENT_NAME = $ModelDeployment
    AZURE_OPENAI_DEPLOYMENT = $JudgeDeployment
}
```

**b) Look up three more values.**

**What this block does:** reads the Foundry resource's region and endpoint and the judge model's name from Azure. Read-only.

```powershell
$Account = az cognitiveservices account show --name $FoundryResource --resource-group $ResourceGroup |
    ConvertFrom-Json
$Judge = az cognitiveservices account deployment show --name $FoundryResource `
    --resource-group $ResourceGroup --deployment-name $JudgeDeployment | ConvertFrom-Json
[ordered]@{
    AZURE_LOCATION = $Account.location
    AZURE_OPENAI_ENDPOINT = $Account.properties.endpoint
    AZURE_OPENAI_MODEL_NAME = $Judge.properties.model.name
}
```

**c) Copy two values from the portal.**

- `APPLICATIONINSIGHTS_CONNECTION_STRING`: the **Connection String** on the
  Application Insights resource's **Overview** page.
- `AZURE_CLIENT_ID`, GitHub Actions only: the **Application (client) ID** from
  step 3.

Enter each value, with its exact name, in the class repository's settings:

- **GitHub Actions:** **Settings > Secrets and variables > Actions > Variables >
  New repository variable**. Add the connection string on the **Secrets** tab
  as `APPLICATIONINSIGHTS_CONNECTION_STRING`.
- **Azure Pipelines:** **Pipelines > Library > + Variable group**, named
  `agentops`. Leave out `AZURE_CLIENT_ID`, add
  `APPLICATIONINSIGHTS_CONNECTION_STRING` with the lock icon selected, and add
  `AZURE_SERVICE_CONNECTION` with the value `agentops-azure`. Under
  **Pipeline permissions**, select **Open access**.

Define every name even if a pipeline seems not to use it: Azure Pipelines
passes an undefined `$(NAME)` through as literal text.

#### 5. Create the approval environments

The pipeline pauses before each release until a person approves it. In GitHub
or Azure DevOps, `dev` and `production` are the two stages of the pipeline:
`production` holds the approval rule.

In Azure, both pipeline environments use the same workshop Foundry project to
keep setup short. The `dev` environment deploys and evaluates an exact version
of `helpdesk-ALIAS`. The `production` environment protects the endpoint-selector
change for that same identity. In a real rollout, environments usually bind to
separate Foundry projects.

- **GitHub Actions:** **Settings > Environments**, create `dev` with no rules,
  then `production` with **Required reviewers** set to a team that contains
  the participants.
  Clear **Prevent self-review**, so each participant can approve their own release.
- **Azure Pipelines:** **Pipelines > Environments**, create `dev` and
  `production`. On `production`, open **Approvals and checks > Approvals**, add
  the participants and allow approvers to approve their own runs. On both, open
  **Security > Pipeline permissions** and select **Open access**.

#### 6. Run the lab yourself

Follow [the Ship lab](../labs/02-ship/lab.md) with the pipeline tool you chose and the
alias `rehearsal`. Use a repository account that has only the participant
access from step 1, so a missing permission shows up now and not in class.
Finish with one rejected run and one released run.

<details>
<summary>More about pipelines on each platform</summary>

[azd GitHub pipeline](https://learn.microsoft.com/azure/developer/azure-developer-cli/pipeline-github-actions),
[GitHub environments](https://docs.github.com/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment),
[Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments?view=azure-devops)
and [approvals](https://learn.microsoft.com/azure/devops/pipelines/process/approvals?view=azure-devops).

</details>

### Observe and Operate

Participants observe their own released agent from Ship, or your baseline agent
if they skip Ship. They read its traces, query them, run the health check and
create and test an alert. There is nothing to package.

1. **Check trace access.** [Environment setup step 4](foundry-environment.md#4-give-people-access)
   already gives everyone the monitoring roles, including **Privileged
   Monitoring Data Reader** for the protected generative AI content.
   **Set the trace data rules.** For protected tables,
   protection applies only to `AppGenAIContent`, not to copies in other tables,
   exports or datasets. In the connected Log Analytics workspace, open
   **Settings > Tables**, find `AppGenAIContent` and note its retention
   (90 days by default for Application Insights tables). Send only the lab's
   synthetic requests during rehearsal. Tell participants the class group that may see
   their evidence and the **Keep your work until** date they use in
   [lab action 6](../labs/03-observe-operate/lab.md#5-discover-the-telemetry-fields).
   See [protect generative AI content](https://learn.microsoft.com/azure/azure-monitor/app/protect-sensitive-content)
   and [table retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure).
2. **Prepare alert creation.** Participants create the alert in
   [lab step 7](../labs/03-observe-operate/lab.md#7-create-and-fire-the-alert)
   with the **Monitoring Contributor** role from environment setup. Without a managed identity, the
   [rule uses the last editor's permissions at the time of the edit](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-create-log-alert-rule#configure-alert-rule-details).
   Use no action group unless recipients
   agreed to receive notifications.
3. **Discover and save the current telemetry mapping.** In the assigned
   Application Insights resource's **Logs** view, run the lab's discovery
   query with the Trace ID correlated to the rehearsal Response ID. Keep the
   working agent, version, tool argument and tool result keys. Do not give
   participants an unscoped query that searches the entire telemetry bag.
4. **Fire the rehearsal alert.** Use the account that will save the rule to
   run the alert query in the same **Logs** view. Create the rule after the
   query returns a recent rehearsal failure. Send the Outlook request again
   and retain the fired alert instance. Participants use this exact-version
   result as the fallback if telemetry ingestion exceeds the class window.
5. **Run the lab yourself** with the test account: follow
   [the Observe and Operate lab](../labs/03-observe-operate/lab.md) with your
   `rehearsal` agent from Ship, or your baseline agent. Traces can take a few
   minutes to appear after each request.

### Advanced (optional)

Advanced uses the existing class project and each participant's Ship branch.
Participants review a prepared insight first, then create their own dataset
from their synthetic Outlook trace.

1. Follow the [trace-to-dataset prerequisites](https://learn.microsoft.com/azure/foundry/observability/how-to/traces-to-dataset#prerequisites)
   and [trace-based workflow permissions](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluation-permissions#add-permissions-for-trace-based-workflows).
   Verify that the assigned project is in a supported region. In Foundry,
   open **Manage > Project details > Users** and confirm the test participant
   has **Foundry User** or higher; inherited access counts. Confirm the project's
   identity roles from
   [environment setup step 4](foundry-environment.md#give-the-projects-identity-access).
   Ask the administrator to resolve missing access before class. Use only workshop-generated traces and keep
   private-content redaction enabled where offered. Redaction is documented for
   trace-based dataset generation jobs. Do not rely on it for the manual
   **Add to dataset** action: participants review the row themselves. Because
   the project identity reads protected content, a dataset row is visible to
   people with project access who do not hold the protected-content role.
2. Follow [Prepare Foundry Insights evidence for Advanced](../instructor-guide/insights-prep/README.md)
   before class. Test the prepared evidence with the participant account.
   If it cannot open the insight and its evidence under existing permissions,
   select `Offline simulation` in **Advanced settings**. Participants do
   not start scans or change monitor settings.
3. Run [the Advanced lab](../labs/04-advanced/lab.md) as the test participant on
   your `rehearsal` branch after Ship and Observe. Allow 185 minutes. In Action 2,
   the account must complete the Insights decision using the assigned evidence,
   add its exact Outlook trace to a new dataset, and read one matching row. If the
   dataset step fails, resolve the access or regional limitation before
   offering the hands-on lab.
4. Retain the last-good, failed and recovery runs and their incident evidence.
   Track the training dataset names and versions for cleanup after the workshop
   retention date. Telemetry retention does not delete dataset versions.

## 5. Invite and rehearse

Do this step once for the whole workshop, after step 4 is done for every module
you will teach. One invitation reaches the participants, and one rehearsal
checks it.

<a id="publish-the-workshop-files-and-invitation"></a>

### Prepare the invitation

Participants find everything they need in one calendar invitation: the links,
the account to sign in with and the values the labs ask for.

1. **Draft it.** In Outlook, select **Calendar > New event**, name it
   **AgentOps workshop** and add the participants. Paste the message below into
   the body. Delete the lines and headings for modules you do not teach, then
   replace the remaining `<...>` placeholders. Keep the label wording unchanged:
   the participant pages refer to each label by name.
2. **Test it before sending.** Keep the event as a draft and use it yourself in
   [the rehearsal below](#rehearse-with-participant-access).
   Send it only after the rehearsal works.

<details open>
<summary>Invitation message to copy</summary>

```text
Hi everyone,

You are invited to the AgentOps workshop on <date>, <start time> to <end time> (<time zone>).

Before the session, complete the pre-work for the modules whose settings appear below:
https://github.com/placerda/AzureAIGovernance/blob/main/agentops/workshop/pre-work/README.md

Access
- Foundry project: <project link>
- Project name: <name shown on the project page>
- Sign-in account: <account you must use>
- Network access: <VPN instructions, or "Not needed">
- Tenant ID: <tenant ID>

Evaluate settings
- Project endpoint: <https://RESOURCE.services.ai.azure.com/api/projects/PROJECT>
- Baseline agent: <PROJECT ENDPOINT/agents/NAME/versions/NUMBER>
- Candidate agent: <PROJECT ENDPOINT/agents/NAME/versions/NUMBER>
- Scoring-model deployment: <deployment name, normally agentops-eval>

Ship settings
- Class repository: <URL of the class repository>
- Pipeline tool: <GitHub Actions | Azure Pipelines>, <link to its instructions page>

Observe settings
- Project endpoint: <https://RESOURCE.services.ai.azure.com/api/projects/PROJECT>
- Agent to observe if you skip Ship: <baseline agent name>
- Agent version if you skip Ship: <baseline version number>
- Application Insights resource: <resource name>

Advanced settings
- Insights evidence: <prepared insight link, training agent and version, trace links for two Outlook examples and the VPN control, or "Offline simulation">
- Scoring-model deployment: <deployment name, normally agentops-eval>

Keep your work until: <retention date>
Please do not share these links outside the class. If a link or sign-in does
not work, reply to this invitation before the session.

<your name>
```

</details>

**Where to find each value**

- **Foundry project, Project name** and **Project endpoint:** the project's
  **Manage > Project details** page, as in [environment setup step 5](foundry-environment.md#5-copy-the-project-values-and-sign-in).
- **Tenant ID:** the same step 5.
- **Baseline agent** and **Candidate agent:** `versions.txt`, saved in
  [agent deployment step 4](../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references).
  **Agent to observe if you skip Ship** is the name inside the baseline URL.
  **Agent version if you skip Ship** is the final version number in that URL.
- **Scoring-model deployment:** **Build > Models** in the Foundry project.
- **Sign-in account** and **Network access:** ask the Azure administrator.
- **Class repository** and **Pipeline tool:** the repository from
  [Ship preparation](#ship), and the tool's instructions page linked from
  [the Ship lab](../labs/02-ship/lab.md) on GitHub.
- **Application Insights resource:** the resource connected in
  [environment setup step 3](foundry-environment.md#3-connect-monitoring).
- **Insights evidence:** the rehearsal output from
  [Advanced preparation](#advanced-optional). If you share Trace IDs instead
  of direct trace links, include the training agent's **Traces** page link.
  Include **Observe settings** when you invite participants to Advanced.
- **Keep your work until:** the date agreed with the workshop organizer.

The workshop organizer is the support contact.

<a id="instructoradmin-shared-environment-and-permissions"></a>

### Rehearse with participant access

The administrator has already assigned access during [environment setup](foundry-environment.md#4-give-people-access).
Now sign in with the test account the administrator created for you, which has
exactly the participant roles, and follow the draft invitation as a participant
would. Do not use your own instructor account: it has broader permissions and
can hide access problems.

The rehearsal shows that the labs work for one person. Whether the quota
supports the whole class at once comes from the
[capacity and cost plan](#plan-model-capacity-and-cost).

<a id="open-the-project-and-files-with-the-test-account"></a>
<a id="try-one-evaluation-with-participant-permissions"></a>

1. **Open the project.** Open **Foundry project** from the invitation with the
   test account and compare the displayed name with **Project name**.
2. **Complete the pre-work** for your modules from the invitation's link, on a
   machine like the ones participants will use. Use **Network access** first if
   a VPN is required.
3. **Evaluate:** run [lab step 4](../labs/01-evaluate/lab.md#4-evaluate-both-versions)
   once, baseline then candidate, and check with
   [step 5](../labs/01-evaluate/lab.md#5-correlate-results-and-actions)
   that all eight requests have answers, both scores and no errors. Exit `2`
   means a quality threshold failed, not that sign-in failed.
4. **Ship, Observe and Operate, Advanced:** your runs from [step 4](#4-prepare-your-module)
   already used participant access. Open the class repository with the test
   account and check that you can see your `ship/rehearsal` branch and its runs.

If a run times out, use the Evaluate lab's recovery procedure instead of
resubmitting. For access denied, give the administrator the failing action,
account or agent, and error. Do not grant broad access or disable network
restrictions.

<a id="evaluate-readiness-checks"></a>

### Readiness checks

- [ ] A person with participant permissions completed the pre-work and started each hands-on lab.
- [ ] Evaluate uses the versions named in the invitation; all eight requests were reviewed.
- [ ] Ship: the class repository has its settings and environments, and your `rehearsal` branch has one rejected and one released run.
- [ ] Observe and Operate: the deterministic trace appears, the scoped query works, and a fired rehearsal alert is retained.
- [ ] Each rehearsal fits the lab time, with a capacity plan for simultaneous runs.

<a id="readiness-gate"></a>

## Final check before the workshop

Before the workshop day, decide for **each module you will teach** how you
will run it:

- **As a hands-on lab**, if you completed that module's checklist in
  [step 4](#4-prepare-your-module) and ran the lab yourself from start to finish.
- **As a demo**, if anything in that checklist is missing, such as the
agent versions, the class repository or a rehearsal run. Present the module with the
  slides and explain the steps, but do not ask participants to run it.

Tell participants which format each module will use, in the invitation or in a
follow-up message, so nobody prepares for a lab that will not run.

## Retention and cleanup

Keep the versioned agents and approved evidence through the selected modules.
Participants do not delete cloud resources.

**WORKSHOP ORGANIZER, after the retention date:**

1. Save the required reports and tool records outside any Azure resources being removed.
2. In [Azure portal](https://portal.azure.com), open **Resource groups** and select the group used in environment setup.
3. Review its resource list. Continue only if every listed resource was created solely for this workshop and deletion is approved.
4. Select **Delete resource group**, enter its exact name and confirm deletion.

This permanently removes the resources and their data in that group; see
[resource-group deletion](https://learn.microsoft.com/azure/azure-resource-manager/management/delete-resource-group).
If the class reused an existing project, **do not delete its resource group**.
Give its owner the retained workshop agent versions, model deployments,
trace-derived datasets and access assignments so they can remove only the
items approved for removal. Workshop telemetry in that project's Application
Insights resource stays until its table retention ends.
