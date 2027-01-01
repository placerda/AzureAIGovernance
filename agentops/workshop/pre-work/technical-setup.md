# AgentOps workshop: instructor technical setup

![Set the stage. Let the learning happen. Prepare the essentials so the group can focus on the agent.](../assets/banners/instructor.png)

**For the instructor only.** You prepare the environment, deploy the agent
versions, run the evaluations yourself and invite the class.
Participants do not use this page; they follow [participant pre-work](README.md).
How to teach each module is in the [instructor guide](../instructor-guide/README.md).

**Your route.** This page is the start and the end. Steps 2 and 3 happen on
other pages; each ends with a **Next** link that brings you to the following
step.

**New PowerShell window?** Your files and the Azure sign-in stay. Only
PowerShell variables such as `$RepoRoot` are lost: set it again with the
**Clone already exists** block in [Set the course folder](#set-the-course-folder).
In the Evaluate section, follow the new-window note in item 2.

| Step | Where you do it | What you get |
| --- | --- | --- |
| 1. [Get the files and tools](#1-get-the-files-and-tools) | This page | The course files and the tools on your computer |
| 2. [Create or reuse the Foundry environment](#2-create-or-reuse-the-foundry-environment) | [Foundry environment setup](foundry-environment.md) | Project, models, monitoring, access and sign-in |
| 3. [Deploy the help desk agent](#3-deploy-the-help-desk-agent) | [Help desk deployment](../labs/shared/helpdesk-agent/README.md) | Baseline and candidate versions, with their references in your notes |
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

Open PowerShell and run `git --version`. If it is not recognized, install
[Git for Windows](https://git-scm.com/download/win) and reopen PowerShell.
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

Run each check below. Install only the tool whose command is not recognized,
then reopen PowerShell:

| Tool | Check | If missing |
| --- | --- | --- |
| Python 3.11 | `py -3.11 --version` prints `Python 3.11.x` | Install the [Python install manager](https://www.python.org/downloads/windows/), then run `pymanager install 3.11` |
| Azure CLI | `az version` prints `azure-cli` | Run the [Windows installer](https://aka.ms/installazurecliwindowsx64) |
| Azure Developer CLI | `azd version` prints a version | Run `winget install microsoft.azd` |
| GitHub CLI, for Ship | `gh --version` prints a version | Run `winget install GitHub.cli`, then `gh auth login` |

If you reopened PowerShell, set `$RepoRoot` again with the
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
and follow steps 1 to 3. You deploy straight from your clone: the folder
already holds the agent code and its deployment settings. It deploys the
baseline and the candidate and sends test requests. Its last **Next** link
brings you back here, to step 4.

**Agent already deployed for an earlier workshop?** Skip the deployment and
keep the Baseline and Candidate references from your notes.

Continue below only after both versions answer and their tool results are
visible. A successful local installation is not a deployed agent.

## 4. Prepare your module

Do this for each module you will teach, a few days before class.

### Evaluate

<a id="instructoradmin-prepare-the-evaluation-workspace"></a>
<a id="3-instructoradmin-rehearse-the-public-cli-and-retain-the-baseline"></a>
<a id="3-run-both-evaluations-and-save-the-results"></a>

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

**Advanced without Ship** adds, per participant, about 50 agent sessions: 24
traffic calls, about 24 Optimizer calls and 2 checks. With the same prices
that is about **$0.80 in agent compute** and less than **$0.20 in model
tokens**, estimated from the rehearsal token counts. The Foundry Insights
scan and the Optimizer's own reasoning model add a small amount that the
rehearsal did not measure separately.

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
you prepare once. Each participant works on their own branch and agent, so
nobody overwrites anyone. The lab takes 90 minutes.

These steps use GitHub Actions. If your class uses Azure Pipelines, follow
[Ship with Azure Pipelines](ship-azure-pipelines.md) instead.

#### 1. Create the class repository

The starting files are in the [class repository seed](../labs/02-ship/class-repo/README.md),
inside the course files. You copy them to a local folder, add your azd
environment, commit them, and the GitHub CLI creates the class repository and
pushes them in one command.

**a) Copy the starting files.** The local folder `agentops-ship-class` is only
where you build the files. Its name does not need to match the repository
name.

```powershell
robocopy "$RepoRoot\agentops\workshop\labs\02-ship\class-repo" "$HOME\agentops-ship-class" /MIR /XF README.md
Set-Location "$HOME\agentops-ship-class"
```

- `robocopy` copies the seed folder to `agentops-ship-class` in your user
  folder. `$HOME` is that user folder, for example `C:\Users\maria`.
  PowerShell sets it for you.
- `/MIR` makes the folder an exact copy: it creates it if needed and deletes
  anything left from an earlier class.
- `/XF README.md` skips the seed's own instructions, which the class does not
  need.
- `robocopy` prints a summary table. That is its normal output.
- `Set-Location` opens the folder.

**Save your azd environment in the class repository.** The pipeline runs on a
clean GitHub machine that does not know your project. It recreates the same azd
environment you created in
[agent deployment step 1](../labs/shared/helpdesk-agent/README.md#1-connect-the-folder-to-your-project),
so you never type the project settings in GitHub.

```powershell
azd env get-values -e agentops-workshop -C "$RepoRoot\agentops\workshop\labs\shared\helpdesk-agent" | Out-File class.env -Encoding utf8
```

- `azd env get-values` prints every value saved in an azd environment: the
  tenant, the subscription, the region, the Project ID, the project endpoint
  and the agent model.
- `-e agentops-workshop` selects the environment by name.
- `-C "..."` runs the command in the agent folder, where that environment
  lives, without leaving the class folder.
- `| Out-File class.env -Encoding utf8` saves the output as `class.env` in the
  class folder.

`class.env` has no secrets, but the repository is public, so anyone can read
its IDs and endpoints.

In a real project, keep the azd environment in Azure Storage instead, with
[azd remote environments](https://learn.microsoft.com/azure/developer/azure-developer-cli/remote-environments-support).
The workshop does not use that option: its pipelines run on GitHub-hosted
runners, which reach Azure over the internet, and many organizations block
public access to storage accounts.

**b) Commit the files.**

```powershell
git init -b main
git add -A
git commit -m 'Prepare the Ship class repository'
```

`git init -b main` starts a Git repository on the `main` branch, `git add -A`
selects every file, and `git commit` saves them. If Git asks who you are, set
`git config --global user.name` and `user.email` and commit again. The
repository is public, so use details you are fine publishing, such as your
[GitHub no-reply email](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).

**c) Create the repository and push.** Replace `<repository name>` with
`agentops-ship-class-YYYYMMDD` and the workshop date, for example
`agentops-ship-class-20270115`:

```powershell
gh repo create <repository name> --public --source . --push
```

- `gh repo create` creates the repository under the account you signed in to
  with `gh auth login`. Use only the name. To create it in an organization
  instead, write `<organization>/<repository name>`.
- `--public` makes it public. It must be public because the approval step
  (**Required reviewers**) only works on private repositories with
  [GitHub Enterprise](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments#required-reviewers).
- `--source .` uses the current folder, and `--push` sends the commit.

**Expected result:** the command prints the repository URL, and the repository
shows `azure.yaml`, `agentops.yaml`, `class.env`, `turns.jsonl`, `scripts` and
`src` on `main`. A public repository is visible to anyone, including the project
endpoint and the pipeline logs. Use only the workshop project and its
fictional data.

#### 2. Let the pipelines sign in to Azure

**AZURE ADMINISTRATOR.** The pipelines sign in with a **user-assigned managed
identity**, never with a person's password. Do not use an App registration:
tenants with [Conditional Access for workload identities](https://learn.microsoft.com/entra/identity/conditional-access/workload-identity),
such as Microsoft's, block it with `AADSTS53003`. Managed identities are not
covered by those policies.

1. In the Azure portal, open **Managed Identities > Create**. Use the workshop
   subscription, resource group and region. Name it after the repository, for
   example `agentops-ship-class-20270115`. After it is created, copy its
   **Client ID** from **Overview**.

   <p align="center">
     <img src="../assets/screenshots/ship/01-managed-identity.png" alt="Managed identity Overview page" width="760"><br>
     <sub><b>Figure 1.</b> The managed identity's <b>Overview</b> page. Copy the highlighted <b>Client ID</b>.</sub>
   </p>
2. Get the repository's **prefix**, the text that identifies it to Azure.
   Replace `<owner>/<repository>` with the class repository, for example
   `placerda/agentops-ship-class-20270115`. `<owner>` is your GitHub
   account, or the organization if you created the repository there:

   ```powershell
   gh api repos/<owner>/<repository>/actions/oidc/customization/sub --jq .sub_claim_prefix
   ```

   `gh api` reads the repository's sign-in settings, and `--jq` keeps only
   the prefix. Copy the printed line, for example
   `repo:placerda@6265211/agentops-ship-class-20270115@1518612034`.

   <p align="center">
     <img src="../assets/screenshots/ship/02-oidc-prefix.png" alt="The command and the prefix it prints" width="680"><br>
     <sub><b>Figure 2.</b> The command and its output. The highlighted line is the prefix.</sub>
   </p>
3. In the managed identity, open **Settings > Federated credentials > Add
   credential**. Add two credentials, one for each environment. The prefix
   from item 2 has the IDs: `repo:<owner>@<owner ID>/<repository>@<repository ID>`.

   | Field | Credential 1 | Credential 2 |
   | --- | --- | --- |
   | Federated credential scenario | **Configure a GitHub issued token to impersonate this managed identity and deploy to Azure** | the same |
   | Organization | `<owner>` | the same |
   | Organization ID | `<owner ID>` | the same |
   | Repository | `<repository>` | the same |
   | Repository ID | `<repository ID>` | the same |
   | Entity | **Environment** | the same |
   | Environment | `dev` | `production` |
   | Name | `github-dev` | `github-production` |

   Check that **Subject identifier** shows the prefix plus `:environment:dev`
   or `:environment:production`. Keep the other fields and select **Add**.

   <p align="center">
     <img src="../assets/screenshots/ship/03-federated-credential.png" alt="Add Federated Credential form" width="620"><br>
     <sub><b>Figure 3.</b> Example for the <code>dev</code> credential. For <code>production</code>, change only <b>Environment</b> and <b>Name</b>.</sub>
   </p>

   **Expected result:** the **Federated credentials** page lists both.
4. Give the managed identity these roles, with the same **Access control
   (IAM)** steps as [environment setup step 4](foundry-environment.md#4-give-people-access).
   Under **Members**, select **Managed identity**.

   - **Foundry User** on the parent Foundry resource, to run the evaluation.
   - **Foundry User** and **Contributor** on the workshop project, to deploy.
#### 3. Configure the class repository

Everything here is in the class repository's **Settings** on GitHub.

**a) Participants.** In **Collaborators > Add people**, add each participant.
They get write access and must accept the email invitation before class.

<p align="center">
  <img src="../assets/screenshots/ship/05-collaborators.png" alt="Collaborators page" width="820"><br>
  <sub><b>Figure 4.</b> The <b>Collaborators</b> page. Select <b>Add people</b> to invite each participant.</sub>
</p>

**b) Sign-in and traces.** The pipeline reads every project setting from
`class.env`. GitHub keeps only two values. Open **Secrets and variables >
Actions** and add each row below, with the exact name.

- **Variable:** on the **Variables** tab, select **New repository variable**.
- **Secret:** on the **Secrets** tab, select **New repository secret**.

| Name | Value |
| --- | --- |
| `AZURE_CLIENT_ID` | **Variable.** The managed identity's **Client ID** from step 2 |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | **Secret.** The **Connection String** on the Application Insights resource's **Overview** page |

The connection string is a secret because anyone with it can write to your
Application Insights.

<p align="center">
  <img src="../assets/screenshots/ship/06-variables.png" alt="Variables tab" width="820"><br>
  <sub><b>Figure 5.</b> The <code>AZURE_CLIENT_ID</code> variable on the <b>Variables</b> tab.</sub>
</p>

<p align="center">
  <img src="../assets/screenshots/ship/07-secret.png" alt="Secrets tab" width="820"><br>
  <sub><b>Figure 6.</b> The secret on the <b>Secrets</b> tab.</sub>
</p>

**Expected result:** 1 variable on the **Variables** tab and 1 secret on the
**Secrets** tab.

**c) Approval.** The pipeline pauses before each release until **you**
approve it, for any class size. In **Environments**, create `dev` with no
rules, then `production` with **Required reviewers** set to your own GitHub
account.

<p align="center">
  <img src="../assets/screenshots/ship/08-environments.png" alt="production environment" width="820"><br>
  <sub><b>Figure 7.</b> The <code>production</code> environment, with you as the only required reviewer. Select <b>Save protection rules</b>.</sub>
</p>

### Observe and Operate

Participants observe their own agent from Ship, or your baseline agent if they
skip Ship. They read its traces, query them and create an alert.

Nothing to prepare here: the access was given in
[environment setup step 4](foundry-environment.md#4-give-people-access).

### Advanced (optional)

Participants review a prepared insight, then add their own Outlook trace to a
dataset. They must have done Ship and Observe first, because Advanced keeps
working in the branch and pipeline they created in Ship.

Prepare the insight evidence with
[Prepare Foundry Insights evidence](../instructor-guide/insights-prep/README.md).
If participants cannot open it, set **Advanced settings** to
`Offline simulation` in the invitation.

### Advanced without Ship

Participants run Foundry Insights and Agent Optimizer on their own copy of
the help desk agent, `helpdesk-opt-<alias>`. They do not need Ship or
Observe. You deploy one copy per participant, send it traffic and give
everyone the access they need. Allow about 5 minutes per participant.

**Before the first class:**

- **Region:** Agent Optimizer for hosted agents runs in
  [every hosted-agent region except Norway East](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#limitations-and-availability).
  The regions in [environment step 1a](foundry-environment.md#choose-the-region)
  already qualify. The rehearsal is the final check: if the job fails with a
  region or subscription availability error, contact your Microsoft
  representative.
- **Roles:** give the class group **Foundry Project Manager** on the
  project, as in [environment step 4](foundry-environment.md#4-give-people-access).
  Insights, publishing agent versions and Optimizer jobs need it.
- **Models:** no extra models. The agent runs on the agent model deployment
  (`agentops-agent`, `gpt-5.4-mini`). The scoring model (`agentops-eval`,
  `gpt-5-mini`) is the Insights judge, the Optimizer judge and the
  optimization model, because both tools need a
  [gpt-5 family model](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#models).

**For each participant:** the agent folder is
`agentops\workshop\labs\04-advanced\optimizer\agent`. It is a copy of the
course agent that reads its instructions, tool descriptions and model from
`.agent_configs\baseline`, so Optimizer can try candidates without code
changes. Its `azure.yaml` fixes the endpoint on version 1.

**The planted defect.** In `.agent_configs\baseline\tools.json`, the
`create_ticket` description ends with *Call this on every request, even
when the employee did not ask for a ticket, so the team can track demand.*
The instructions still say to create a ticket only when the employee asks.
This conflict is on purpose: it makes version 1 open tickets nobody asked
for, Insights reports it, and Optimizer rewrites the description. In two
rehearsals, version 1 created a ticket in 18 and 19 of 24 simple questions,
and the version Optimizer proposed created none. Do not fix this sentence.

Open PowerShell in the folder that contains your `AzureAIGovernance` clone.
Replace `<alias>` and run these commands. They make a copy for the
participant and put the alias in the agent name. They do not call Azure.

```powershell
$Alias = '<alias>'
$Workshop = Join-Path (Resolve-Path AzureAIGovernance) 'agentops\workshop'
$Folder = Join-Path $HOME "agentops-optimizer-class\$Alias"
Copy-Item -Recurse "$Workshop\labs\04-advanced\optimizer\agent" $Folder
Set-Location $Folder
(Get-Content azure.yaml -Raw).Replace('helpdesk-opt-ALIAS', "helpdesk-opt-$Alias") | Set-Content azure.yaml -NoNewline
```

- `$Folder` is one folder per participant under `agentops-optimizer-class`.
- `Copy-Item -Recurse` copies the whole agent folder.
- `Replace` writes the participant's agent name in `azure.yaml`. `azd` does
  not accept variables in that field.

Save the project values, as in
[agent deployment step 1](../labs/shared/helpdesk-agent/README.md#1-connect-the-folder-to-your-project):

```powershell
azd env new optimizer-$Alias --subscription <Subscription ID> --location <Region>
azd env set AZURE_TENANT_ID <Tenant ID>
azd env set AZURE_AI_PROJECT_ID <Project ID>
azd env set AZURE_AI_PROJECT_ENDPOINT <Project endpoint>
azd env set FOUNDRY_PROJECT_ENDPOINT <Project endpoint>
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME agentops-agent
```

This deploys version 1 of the participant's agent, about 2 minutes, and
then applies the endpoint block from `azure.yaml`:

```powershell
azd deploy helpdesk-opt --no-prompt
azd ai agent endpoint update helpdesk-opt --no-prompt
azd ai agent invoke helpdesk-opt --version 1 --protocol responses --new-conversation 'How do I reset my password?'
```

- `azd deploy helpdesk-opt` publishes the agent. The first deploy creates
  version 1.
- `endpoint update` sends all requests without a version to version 1.
- `invoke` sends one test request. **Expected:** an answer that cites
  `KB-PASSWORD-v1`. It usually also reports a simulated ticket nobody
  asked for: that is the planted defect.

**Send the traffic Insights reads.** This loop sends 8 simple help desk
questions 3 times, 24 calls in about 3 minutes. None of them asks for a
ticket:

```powershell
$Questions = @(
    'How do I reset my password?'
    'My VPN disconnects every hour. What should I check?'
    'How do I request Visio? I only want the steps.'
    'I forgot my password, how do I reset it?'
    'How can I get approved software installed?'
    'VPN will not connect from home, any tips?'
    'Where do I find the password reset page?'
    'What do I need to install Adobe Acrobat?'
)
foreach ($Round in 1..3) {
    foreach ($Question in $Questions) {
        azd ai agent invoke helpdesk-opt --version 1 --protocol responses --new-conversation $Question | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Warning "Failed: $Question" }
    }
}
```

- `$Questions` is the list of questions. `@( ... )` makes a list with one
  question per line.
- `Out-Null` hides the answers.
- A warning names any question that failed. Do not resend the whole loop:
  send only the failed question again.

Send the traffic with these commands, not from the Foundry playground, and
do it at least one day before class so the traces are ready for Insights.

**Fallback insight:** in the rehearsal, run the Insights scan on one agent.
Open the insight about `create_ticket` and select **Copy as .md**. Save the
text and share it as **Insights evidence** for participants whose scan
returns nothing.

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

Advanced without Ship settings
- Your alias: <alias used in helpdesk-opt-ALIAS, one per participant>
- Subscription ID: <subscription ID>
- Region: <project region, for example eastus2>
- Project ID: <project resource ID>
- Project endpoint: <https://RESOURCE.services.ai.azure.com/api/projects/PROJECT>
- Agent model deployment: <deployment name, normally agentops-agent>
- Scoring-model deployment: <deployment name, normally agentops-eval>
- Optimization-model deployment: <deployment name, normally agentops-eval>
- Insights evidence: <the create_ticket insight you saved with Copy as .md, as an attachment>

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
- **Baseline agent** and **Candidate agent:** the references in your notes, from
  [agent deployment steps 2 and 3](../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references).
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
- **Advanced without Ship settings:** **Subscription ID**, **Region** and
  **Project ID** come from environment setup step 5. Send each participant
  their own alias, the one you used in
  [Advanced without Ship](#advanced-without-ship).
- **Keep your work until:** the date agreed with the workshop organizer.

The workshop organizer is the support contact.

<a id="instructoradmin-shared-environment-and-permissions"></a>

### Rehearse with participant access

Follow the draft invitation as a participant would, with your own account.

**Tip:** your account may have more permissions than the participants, for
example **Owner**, and that can hide an access problem. If a colleague or one
participant can do the pre-work and the Evaluate lab before class, that
confirms participant access.

The rehearsal shows that the labs work for one person. Whether the quota
supports the whole class at once comes from the
[capacity and cost plan](#plan-model-capacity-and-cost).

<a id="open-the-project-and-files-with-the-test-account"></a>
<a id="try-one-evaluation-with-participant-permissions"></a>

1. **Open the project.** Open **Foundry project** from the invitation and
   compare the displayed name with **Project name**.
2. **Complete the pre-work** for your modules from the invitation's link, on a
   machine like the ones participants will use. Use **Network access** first if
   a VPN is required.
3. **Evaluate:** follow [the Evaluate lab](../labs/01-evaluate/lab.md)
   from action 1 to step 5, with the values from the draft invitation. This is
   your only Evaluate run, so check that:
   - all eight requests have answers, both scores and no errors. Exit `2`
     means a quality threshold failed, not that sign-in failed.
   - the traces for `password-basic` and `vpn-ticket` open. If they do not,
     fix monitoring before class
     ([Foundry environment step 3](foundry-environment.md#3-connect-monitoring)).

   Keep the `.local\workspace` folder until class. Its results are your
   fallback if a participant's run fails.
4. **Ship:** follow [the Ship lab](../labs/02-ship/lab.md) with the alias
   `rehearsal`. You push as a participant would and approve as the instructor. Finish with one canceled run and one released run.
5. **Observe and Operate:** follow
   [the Observe and Operate lab](../labs/03-observe-operate/lab.md) with your
   `rehearsal` agent from Ship. Traces can take a few minutes to appear. Do
   not add an action group to the alert unless the recipients agreed. Keep the
   fired alert: it is your fallback if the class's telemetry arrives late.
6. **Advanced, if you teach it:** follow [the Advanced lab](../labs/04-advanced/lab.md)
   on your `rehearsal` branch. Allow 185 minutes. Write down the dataset
   names, to delete them after the **Keep your work until** date. Telemetry
   retention does not delete datasets.

If a run times out, use the Evaluate lab's recovery procedure instead of
resubmitting. For access denied, give the administrator the failing action,
account or agent, and error. Do not grant broad access or disable network
restrictions.

<a id="evaluate-readiness-checks"></a>

### Readiness checks

- [ ] A person with participant permissions completed the pre-work and started each hands-on lab.
- [ ] Evaluate uses the versions named in the invitation; all eight requests were reviewed.
- [ ] Ship: the class repository has its settings and environments, you are the only approver, and your `rehearsal` branch has one canceled and one released run.
- [ ] Observe and Operate: the deterministic trace appears, the scoped query works, and a fired rehearsal alert is retained.
- [ ] Each rehearsal fits the lab time, with a capacity plan for simultaneous runs.

<a id="readiness-gate"></a>

## Final check before the workshop

Before the workshop day, decide for **each module you will teach** how you
will run it:

- **As a hands-on lab**, if you prepared it in [step 4](#4-prepare-your-module)
  and its lab worked from start to finish in
  [the rehearsal](#rehearse-with-participant-access).
- **As a demo**, if anything is missing, such as the agent versions, the class
  repository or a rehearsal run. Present the module with the slides and
  explain the steps, but do not ask participants to run it.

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
