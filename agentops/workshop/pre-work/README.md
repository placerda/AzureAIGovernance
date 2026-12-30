# AgentOps workshop: participant pre-work

![A little setup. More time to explore. Get your files ready, sign in, and bring your curiosity.](../assets/banners/prework.png)

Let's get your computer ready so you can focus on the agent during the workshop.
Complete the common preparation, then only the sections for your modules.

**Watching a demo?** Just read the invitation; no other pre-work is needed.
Instructors start with [their own guide](../instructor-guide/README.md).
Taking only the local Optimizer exercise? Go straight to
[Optimizer practice (optional)](#optimizer-practice-optional).

After preparation, return to the [numbered labs](../labs/README.md):
Evaluate, Ship, then Observe and Operate. Complete only the modules selected
for your session; Advanced is optional.

**On this page**

- [Optimizer practice (optional)](#optimizer-practice-optional)
- [Common preparation](#common-preparation)
- [Evaluate](#evaluate)
- [Ship](#ship)
- [Observe and Operate](#observe-and-operate)
- [Advanced (optional)](#advanced-optional)
- [Ready for the workshop?](#ready-for-the-workshop)
- [Keep your files for the next activity](#keep-your-files-for-the-next-activity)

## Optimizer practice (optional)

**PARTICIPANT:** From [Get the lab files](#get-the-lab-files), follow only the
repository download steps. Open `agentops/workshop/labs/04-advanced/optimizer`
and look for `lab.md`, `tuning.csv`, and `holdout.csv`. If your download does not
include them, use the workshop revision named in your invitation or ask the
instructor for it.

**INSTRUCTOR/ADMIN:** Name the workshop revision containing the exercise in
the invitation. No Foundry project, Azure sign-in, Accelerator installation,
or earlier module is required for this local exercise.

Start [Decide whether to promote an Optimizer candidate](../labs/04-advanced/optimizer/lab.md).

## Common preparation

### Open the invitation

1. Open the **AgentOps workshop** calendar invitation. Its settings sections
   show which modules you will take.
2. Open the invitation's **Foundry project** link and sign in with the account it names.
   Follow **Network access** if a VPN connection is required.

Every hands-on module starts from the course repository. Prepare the local
AgentOps Accelerator CLI for Evaluate, Observe and Operate, or Advanced.
Ship installs the CLI inside its pipeline. Each module adds a few values
from the invitation:

| Continue with | What you need from the invitation | What you will do |
| --- | --- | --- |
| [Evaluate](#evaluate) | **Evaluate settings** | Evaluate two agent versions in the shared project |
| [Ship](#ship) | **Ship settings** | Build a release pipeline and release your own agent |
| [Observe and Operate](#observe-and-operate) | **Observe settings** | Investigate a complaint with traces, a query and an alert |
| [Advanced](#advanced-optional) | **Advanced settings**, your Ship branch and your Outlook trace | Prioritize the issue, build a regression gate and recover from a bad release |

**Can't open a link?** Reply to the invitation's organizer before the session.
They will arrange access.

### Use a prepared machine, or install only missing tools

**Every hands-on module needs Git, Python 3.11 and Azure CLI. Observe and
Operate also needs Azure Developer CLI (`azd`) and its Foundry agents extension.**
Skip installation if the instructor provides a prepared machine.

To check an existing installation, open **Start**, type **PowerShell**, and
press Enter. Run each command below. Install only the tool whose expected
output is missing or whose command is not recognized.

| Tool | Install if missing | Run and look for |
| --- | --- | --- |
| Git | Run the [Git for Windows installer](https://git-scm.com/download/win), then reopen PowerShell | `git --version` prints `git version` |
| Python 3.11 | Install the [Python install manager for Windows](https://www.python.org/downloads/windows/), then run `pymanager install 3.11` | `py -3.11 --version` prints `Python 3.11.x` |
| Azure CLI | Run the [official Windows installer](https://aka.ms/installazurecliwindowsx64), then reopen PowerShell | `az version` prints version details containing `azure-cli` |
| Azure Developer CLI (`azd`), for Observe and Operate | Run `winget install microsoft.azd`, then reopen PowerShell | `azd version` prints version details |

VS Code is a convenient editor, **not a requirement**. Use
[VS Code](https://code.visualstudio.com/download) or an editor you already have.
No VS Code extension or Foundry Toolkit is required.
The labs use VS Code menu names; other editors can open the same files.

If installation is blocked, contact the instructor for an approved machine.

### Get the lab files

The course files are in the [placerda/AzureAIGovernance](https://github.com/placerda/AzureAIGovernance)
repository on GitHub: lab instructions, the sample agent's code, test requests
and evaluation settings. Open **Start > PowerShell** and run:

**What this block does:** downloads the course repository to Documents\AgentOps-workshop.

```powershell
$Root = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'AgentOps-workshop'
New-Item -ItemType Directory -Force $Root | Out-Null
$Repo = Join-Path $Root 'AzureAIGovernance'
$ExpectedRemote = 'https://github.com/placerda/AzureAIGovernance.git'
if (-not (Test-Path $Repo)) {
    git clone --filter=blob:none --sparse $ExpectedRemote $Repo
    if ($LASTEXITCODE -ne 0) { throw 'Download failed. Contact the instructor.' }
    git -C $Repo sparse-checkout set agentops
    if ($LASTEXITCODE -ne 0) { throw 'Download failed. Contact the instructor.' }
} else {
    $ActualRemote = [string](git -C $Repo remote get-url origin)
    $ActualRemote = $ActualRemote.Trim()
    if ($LASTEXITCODE -ne 0 -or $ActualRemote -ne $ExpectedRemote) {
        throw "Existing folder has origin '$ActualRemote', not '$ExpectedRemote'. Move or remove $Repo, then retry."
    }
    git -C $Repo fetch origin main
    if ($LASTEXITCODE -ne 0) { throw 'Repository refresh failed. Contact the instructor.' }
    git -C $Repo switch main
    git -C $Repo pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw 'Repository has local changes or cannot fast-forward. Contact the instructor.' }
}
```

This creates **Documents > AgentOps-workshop > AzureAIGovernance** with only
the workshop's `agentops` folder, not the repository's other projects.
Instructions call this folder the **repository root**. If it already exists from an earlier
attempt, keep it and continue.

On a prepared machine, this folder is already in place; skip this block.

### Sign in to the assigned account

**Why sign in here:** the labs use your permission to work in the workshop's
Azure project. Signing in to the browser alone does not sign in PowerShell.

Open **Start > PowerShell** and run the block below.
Paste **Tenant ID** from the invitation when prompted. Azure CLI is the tool
you use to sign in from PowerShell; the tenant ID makes sure you sign in to the
organization that owns the workshop project.

**What this block does:** signs you in to the workshop's organization.

```powershell
$TenantId = Read-Host 'Tenant ID from the invitation'
az login --tenant $TenantId --allow-no-subscriptions --output none
if ($LASTEXITCODE -ne 0) { throw 'Sign-in failed. Contact the instructor.' }
az account show --query '{tenantId:tenantId,user:user.name}' --output table
if ($LASTEXITCODE -ne 0) { throw 'Cannot check the selected account.' }
```

**Check the selected account:**

1. Compare the output's `TenantId` with **Tenant ID** in the invitation.
2. Check that `User` is the invitation's **Sign-in account**.

If either differs, stop and send the instructor the output; do not continue
with another account.

<a id="1-participant-install-the-public-cli"></a>

### Install the AgentOps Accelerator CLI

**What this gives you:** Evaluate, Observe and the optional Advanced holdout
use this local CLI. Ship installs its own copy in the pipeline.

In File Explorer, open `agentops\workshop` inside the repository.
Type `powershell` in its address bar and press Enter.
On a prepared machine, skip the installation block. Otherwise, run the complete
block:

**What this block does:** installs the AgentOps Accelerator CLI in its own Python environment.

```powershell
py -3.11 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed. Contact the instructor.' }
.\.venv\Scripts\Activate.ps1
python -m pip install uv
if ($LASTEXITCODE -ne 0) { throw 'uv installation failed. Use the pip alternative below or contact the instructor.' }
python -m uv pip install -r .\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Package installation failed. Contact the instructor.' }
agentops --version
if ($LASTEXITCODE -ne 0) { throw 'AgentOps Accelerator CLI unavailable. Contact the instructor.' }
```

What each line does:

- `py -3.11 -m venv .venv` creates a Python 3.11 environment in the `.venv`
  folder. `-m venv` runs Python's environment module, and `.venv` is the
  folder name that every lab expects.
- `.\.venv\Scripts\Activate.ps1` **activates** the environment. The prompt
  starts with `(.venv)`, and from now on `python` and `agentops` in this window
  come from `.venv`, whatever folder you are in.
- `python -m pip install uv` uses pip once to install
  [uv](https://docs.astral.sh/uv/), a faster package installer, inside `.venv`.
- `python -m uv pip install` installs the workshop packages with uv into the
  active `.venv`. `-r .\requirements.txt` reads the pinned package list.
  uv checks the SHA-256 hash of the AgentOps Accelerator file and stops if it
  does not match.
- `agentops --version` confirms that the CLI runs.
- Each `if ($LASTEXITCODE -ne 0)` line stops the block with a clear message
  when the command before it fails.

**Check:** installation finishes and `agentops` prints its version.
The `.venv` folder keeps the tool's Python packages separate from other projects.

> **Note: activate in every new window.** Activation lasts only for the
> current PowerShell window. Whenever you open a new window for a lab, activate
> again with the full path, which works from any folder:
>
> ```powershell
> & "<repository folder>\agentops\workshop\.venv\Scripts\Activate.ps1"
> ```
>
> Replace `<repository folder>` with the full path of the `AzureAIGovernance`
> folder, the one you cloned or extracted, which contains the `agentops`
> folder. For example, if you cloned it into `C:\Users\maria\source`, the
> command is:
>
> ```powershell
> & "C:\Users\maria\source\AzureAIGovernance\agentops\workshop\.venv\Scripts\Activate.ps1"
> ```
>
> To find the path, open the `AzureAIGovernance` folder in File Explorer and
> click the address bar. `&` runs the script at that path. Each lab also starts
> with this step.

> **Note: if PowerShell says that running scripts is disabled.** Run this line
> once in the window, then activate again:
>
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> ```
>
> `-Scope Process` changes the policy only for this window and ends when you
> close it. `-ExecutionPolicy Bypass` lets this window run local scripts such
> as `Activate.ps1`.

> **Note: if uv is not available or not approved.** Some organizations allow
> only pip. Replace the uv lines with this single pip command. It installs the
> same pinned versions and checks the same hash, but it takes longer:
>
> ```powershell
> python -m pip install -r .\requirements.txt
> ```
>
> `-m pip install` runs pip from the active `.venv`, and `-r` reads the same
> `requirements.txt`.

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
> `"agentops-accelerator==1.0.0"` asks for exactly version 1.0.0 from your
> configured package source.
>
On every machine, including a prepared machine, run this from the
`agentops\workshop` folder:

**What this block does:** activates the environment and checks that it has no
broken or conflicting dependencies.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Evaluation dependencies conflict. Contact the instructor.' }
agentops --version
if ($LASTEXITCODE -ne 0) { throw 'AgentOps Accelerator CLI unavailable. Contact the instructor.' }
```

`pip check` compares the installed packages with the versions each package
requires. It works the same way whether uv or pip installed them.

**Expected result:** `pip check` prints `No broken requirements found`, and the
CLI prints `agentops 1.0.0`.

**Package unavailable or version not found:** stop and send the error to the
instructor. They must provide access to the required packages or a prepared
machine. Do not select an older version or change your package source.

## Evaluate

You will use the class's shared Foundry project, where the instructor has
deployed two versions of the sample agent. During the lab you evaluate both
and compare the results.

**You do not create your own environment or deploy an agent.** Those steps are
in [instructor environment setup](foundry-environment.md) and
[help desk deployment](../labs/shared/helpdesk-agent/README.md).

<a id="2-participant-initialize-the-supported-evaluation-workspace"></a>

### Create your workspace

Run [lab actions 1 to 3](../labs/01-evaluate/lab.md#1-create-the-workspace)
now. Action 2 asks you to paste the four values in the invitation's
**Evaluate settings** and creates the workspace with `agentops init`. Action 3
checks it. The lab calls the version
under review the **candidate**, the earlier version the **baseline**, and the
model deployment that grades the answers the **scoring model**. You do not
deploy any of them.

Creating the workspace does not run an evaluation.
Report mismatched values to the instructor.

**Ready for the session:** once action 3 shows your project and candidate, and
`config ready` and `dataset ready`, your local setup is complete. In class you
open a new PowerShell window, repeat action 1 and the first block of action 2,
run `Set-Location .local\workspace`, and continue from action 4.

## Ship

You will create your own release pipeline in the class repository and use it to
release your own copy of the help desk agent. The instructor has already set up
the repository, its Azure sign-in and its approval step.

For GitHub Actions, you need a GitHub.com account with write access to the
class repository. Give your GitHub username to the instructor before the
session. The GitHub username is separate from the workshop sign-in account.
The standard GitHub class repository is public, so its files and workflow run
information can be visible outside the class. Do not commit credentials or
personal data.

1. **Tell Git who you are.** Your commits carry this name and email. First
   check whether Git already has them:

   ```powershell
   git config --global user.name
   git config --global user.email
   ```

   Each command prints the saved value. **If both print a value, skip to the
   next step.** If one prints nothing, set it with the matching command below.
   Use details approved for publication. For GitHub, you can use your
   [GitHub-provided no-reply email address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address).

   ```powershell
   git config --global user.name "<Your Name>"
   ```

   ```powershell
   git config --global user.email "<your email>"
   ```

   `--global` saves the value for every repository on this computer. Local
   only, nothing is sent to GitHub.

2. **Open the class repository.** Open **Class repository** from the invitation
   in the browser and sign in. You should see the repository files, including
   `azure.yaml` and `agentops.yaml`. Git asks for the same sign-in the first
   time you clone, in lab step 1.
3. **Open your pipeline tool's instructions.** Open the **Pipeline tool** link
   from the invitation (GitHub Actions or Azure Pipelines). You follow that page
   alongside the lab.

Do not create a branch or run a pipeline during pre-work.

## Observe and Operate

You will investigate the released help desk agent with its traces, a log query
and an alert. Ship participants take the agent name and version from their
`release-manifest.json`. Participants taking Observe and Operate standalone use
the fallback identity and version in the invitation.

Install and authenticate the command that invokes the exact agent version.

**What this block does:** installs or checks the Foundry agents extension and
lets `azd` reuse your Azure CLI sign-in from the start of this page.

```powershell
azd version
if ($LASTEXITCODE -ne 0) { throw 'Azure Developer CLI is unavailable. Install it from the table above, reopen PowerShell, and retry.' }
azd ext install azure.ai.agents --version 1.0.0-beta.23
if ($LASTEXITCODE -ne 0) { throw 'Foundry agents extension installation failed. Contact the instructor.' }
azd ai agent version
if ($LASTEXITCODE -ne 0) { throw 'Foundry agent commands are unavailable.' }
azd config set auth.useAzCliAuth true
azd auth login --check-status
if ($LASTEXITCODE -ne 0) { throw 'Azure Developer CLI cannot use your Azure CLI sign-in. Rerun the sign-in block above.' }
```

1. Open **Foundry project** from the invitation and select **Agents**. You
   should see the identity and released version from `release-manifest.json`,
   or **Agent to observe if you skip Ship** and **Agent version if you skip
   Ship**.
2. In the [Azure portal](https://portal.azure.com), search for the
   **Application Insights resource** named in **Observe settings** and open it.
   Select **Logs**; the query editor should open without an access error.

If either page is denied, send the link to the instructor.

**What trace content you can see:** the agent's traces record the requests you
send, its answers and its tool arguments and results. You read that content
only through your own access to the assigned Application Insights resource.
Send only the lab's test requests. Never type real names, email addresses,
customer details or secrets into the agent. In
[lab action 6](../labs/03-observe-operate/lab.md#5-discover-the-telemetry-fields)
you decide which fields may leave the trace, who may see them and when you
delete your copies.

## Advanced (optional)

Advanced continues your Ship branch and pipeline. Finish the
[Ship](../labs/02-ship/lab.md) and [Observe and Operate](../labs/03-observe-operate/lab.md)
labs first. Keep `response-notes.md` with the Outlook Trace ID, agent
version and proposed regression case. In the assigned Foundry project,
open the agent used for that request and locate the same trace in
**Traces**. If it is missing or inaccessible, send the project link and
error to the instructor before the lab.

Open the **Insights evidence** listed under **Advanced settings**. If it
says `Offline simulation`, or if the links are denied, use the offline file
linked from Action 2 of the [Advanced lab](../labs/04-advanced/lab.md#2-add-the-outlook-regression-and-runbook).
You still need your live Outlook trace for the dataset exercise.

**Before you add your trace to a dataset:** Foundry reads the trace with the
project's own managed identity, not with your account. The new dataset row is
a copy governed by dataset access, so it may be readable by users who cannot
read the original protected table. It stays until the workshop organizer
deletes the dataset version. Telemetry retention does not remove it.
Add only your synthetic Outlook trace, and apply the **Trace data decision**
from Observe and Operate to the dataset row.

<a id="readiness-gate"></a>

## Ready for the workshop?

You are ready when the links in the invitation open with your sign-in account,
the AgentOps Accelerator CLI prints its version and each module you run has its pre-work done. For
Evaluate, your workspace shows the values from the invitation.

<a id="retention-and-cleanup"></a>

## Keep your files for the next activity

Keep your files, branch and agents until the invitation's **Keep your work until** date.
Then delete your local evidence folders, exports and screenshots.
Participants do not delete cloud resources.

<a id="instructoradmin-prepare-the-evaluation-workspace"></a>
<a id="instructoradmin-package-and-rehearse-the-learner-bundle"></a>

Instructors prepare the class with the [technical setup](technical-setup.md).
