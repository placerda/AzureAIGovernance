# AgentOps workshop: participant pre-work

![A little setup. More time to explore. Get your files ready, sign in, and bring your curiosity.](../assets/banners/prework.png)

Let's get your computer ready so you can focus on the agent during the workshop.
Complete the common preparation, then only the sections for your modules.

**Watching a demo?** Just read the invitation; no other pre-work is needed.
Instructors start with [their own guide](../instructor-guide/README.md).
Taking Advanced without Ship? Do the common preparation, then go to
[Advanced without Ship](#advanced-without-ship).

After preparation, return to the [numbered labs](../labs/README.md):
Evaluate, Ship, then Observe and Operate. Complete only the modules selected
for your session; Advanced is optional.

**On this page**

- [Common preparation](#common-preparation)
- [Evaluate](#evaluate)
- [Ship](#ship)
- [Observe and Operate](#observe-and-operate)
- [Advanced (optional)](#advanced-optional)
- [Advanced without Ship](#advanced-without-ship)
- [Ready for the workshop?](#ready-for-the-workshop)
- [Keep your files for the next activity](#keep-your-files-for-the-next-activity)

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
| [Advanced without Ship](#advanced-without-ship) | **Advanced without Ship settings** | See a cost problem in Foundry Insights, let Agent Optimizer find a cheaper model and promote it |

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
| Azure Developer CLI (`azd`), for Observe and Operate and Advanced without Ship | Run `winget install microsoft.azd`, then reopen PowerShell | `azd version` prints version details |

VS Code is a convenient editor, **not a requirement**. Use
[VS Code](https://code.visualstudio.com/download) or an editor you already have.
No VS Code extension or Foundry Toolkit is required.
The labs use VS Code menu names; other editors can open the same files.

If installation is blocked, contact the instructor for an approved machine.

### Get the lab files

The course files are in the [placerda/AzureAIGovernance](https://github.com/placerda/AzureAIGovernance)
repository on GitHub: lab instructions, the sample agent's code, test requests
and evaluation settings.

In File Explorer, open the folder where you want to keep them, for example
**Documents**. Type `powershell` in the address bar and press Enter. Then run:

```powershell
git clone https://github.com/placerda/AzureAIGovernance.git
```

`git clone` downloads the repository into a new `AzureAIGovernance` folder.
The workshop is in its `agentops\workshop` folder. You can ignore the other
folders. Instructions call `AzureAIGovernance` the **repository root**.

**Already downloaded it earlier?** Get the latest version instead:

```powershell
git -C AzureAIGovernance pull
```

`-C AzureAIGovernance` runs Git inside that folder, and `pull` downloads the
changes.

On a prepared machine, the folder is already in place. Skip this step.

### Sign in to the assigned account

**Why sign in here:** the labs use your permission to work in the workshop's
Azure project. Signing in to the browser alone does not sign in PowerShell.

In PowerShell, replace `<Tenant ID>` with the **Tenant ID** from the
invitation and run:

```powershell
az login --tenant <Tenant ID> --allow-no-subscriptions
```

`az login` opens the browser to sign in. `--tenant` picks the organization
that owns the workshop project. `--allow-no-subscriptions` lets the sign-in
finish even if your account sees no Azure subscription.

Then check who you are signed in as:

```powershell
az account show --query "{tenant:tenantId, user:user.name}" --output table
```

**Expected result:** `Tenant` is the invitation's **Tenant ID**, and `User` is
its **Sign-in account**. If either differs, stop and send the output to the
instructor. Do not continue with another account.

<a id="1-participant-install-the-public-cli"></a>

### Install the AgentOps Accelerator CLI

**What this gives you:** Evaluate, Observe and the optional Advanced holdout
use this command-line tool. Ship installs its own copy in the pipeline. On a
prepared machine, skip to **Check the installation**.

In File Explorer, open `AzureAIGovernance\agentops\workshop`, type `powershell`
in the address bar and press Enter. Run one line at a time:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install uv
python -m uv pip install -r requirements.txt
```

- `py -3.11 -m venv .venv` creates a separate Python 3.11 environment in the
  `.venv` folder, so the workshop packages do not mix with other projects.
- `.\.venv\Scripts\Activate.ps1` turns it on. The prompt starts with `(.venv)`.
- `python -m pip install uv` installs [uv](https://docs.astral.sh/uv/), a
  faster package installer.
- `python -m uv pip install -r requirements.txt` installs the workshop
  packages, in the exact versions listed in `requirements.txt`.

**Check the installation.** In the same window, run:

```powershell
python -m pip check
agentops --version
```

`pip check` confirms that the installed packages work together.
`agentops --version` prints the tool's version.

**Expected result:** `No broken requirements found.` and `agentops 1.0.0`.

**If something fails:**

- **`running scripts is disabled`:** run
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate
  again. It applies only to this window.
- **uv is blocked by your organization:** replace the last two install lines
  with `python -m pip install -r requirements.txt`. Same versions, just slower.
- **A package or version is not found:** stop and send the error to the
  instructor. Do not pick another version.

**Opening a new window later?** The `.venv` turns off when you close
PowerShell. Each lab starts by turning it on again, so you do not need to
remember the command.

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

Install the `azd` extension that sends requests to an exact agent version, and
let `azd` reuse your Azure CLI sign-in. Run one line at a time:

```powershell
azd ext install azure.ai.agents --version 1.0.0-beta.23
azd config set auth.useAzCliAuth true
azd auth login --check-status
```

- `azd ext install azure.ai.agents` installs the Foundry agents extension.
  `--version` pins the version the labs were tested with.
- `azd config set auth.useAzCliAuth true` makes `azd` use your `az login`
  sign-in, so you do not sign in twice.
- `azd auth login --check-status` only checks the sign-in. It should say you
  are logged in. If not, run the sign-in step above again.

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

Advanced continues your Ship branch and pipeline. Did not take Ship? Use
[Advanced without Ship](#advanced-without-ship) instead. Finish the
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

## Advanced without Ship

This route of Advanced uses your own copy of the help desk agent, prepared
by the instructor. You do not need Ship or Observe and Operate, and you do
not need the AgentOps Accelerator CLI.

**INSTRUCTOR/ADMIN:** deploys `helpdesk-opt-<alias>` for each participant,
sends it synthetic traffic and fills in **Advanced without Ship settings**
in the invitation. See the
[Instructor technical setup](technical-setup.md#advanced-without-ship).

**PARTICIPANT:** do the steps below before the session.

### Install azd and its two Foundry extensions

Install the Azure Developer CLI if `azd version` is not recognized: run
`winget install microsoft.azd`, then reopen PowerShell. Then run:

```powershell
azd version
azd extension install microsoft.foundry
azd extension install azure.ai.evaluations
```

- `azd version` must print `1.37.0` or later.
- `microsoft.foundry` adds `azd ai agent`, including `azd ai agent optimize`.
- `azure.ai.evaluations` adds `azd ai eval`.

If an extension is already installed, the command says so. Run
`azd extension upgrade --all` to update it.

### Sign in to azd

`azd` keeps its own sign-in, separate from `az`. Replace `<Tenant ID>` with
the **Tenant ID** from the invitation:

```powershell
azd auth login --tenant-id <Tenant ID>
```

`--tenant-id` picks the organization that owns the workshop project. The
browser opens to sign in. Use the invitation's **Sign-in account**.

### Prepare your agent folder

**Why:** the labs run `azd` commands in a folder that describes your agent.
You work in a copy in your home folder, so the repository stays clean.

In PowerShell, replace `<alias>` with the alias from the invitation and run
these commands. They copy the agent folder and put your alias in the agent
name. They do not call Azure.

```powershell
$Alias = '<alias>'
$Workshop = Join-Path (Resolve-Path AzureAIGovernance) 'agentops\workshop'
Copy-Item -Recurse "$Workshop\labs\04-advanced\optimizer\agent" "$HOME\agentops-optimizer"
Set-Location "$HOME\agentops-optimizer"
(Get-Content azure.yaml -Raw).Replace('helpdesk-opt-ALIAS', "helpdesk-opt-$Alias") | Set-Content azure.yaml -NoNewline
Select-String -Path azure.yaml -Pattern 'name: helpdesk-opt-'
```

- Run it in the folder that contains `AzureAIGovernance`, where you ran
  `git clone`.
- `Copy-Item -Recurse` copies the agent, its configuration and the
  evaluation files to `$HOME\agentops-optimizer`. `$HOME` is your user
  folder, for example `C:\Users\<you>`.
- `Replace` changes `helpdesk-opt-ALIAS` to your agent name in `azure.yaml`.
- `Select-String` shows the line, so you can read the result.

**Expected:** `name: helpdesk-opt-<your alias>`. If `Copy-Item` says the
folder exists, you prepared it before: run only `Set-Location` and
`Select-String`.

Now save the project values for `azd` in this folder. Copy each value from
**Advanced without Ship settings** in the invitation:

```powershell
azd env new agentops-optimizer --subscription <Subscription ID> --location <Region>
azd env set AZURE_TENANT_ID <Tenant ID>
azd env set AZURE_AI_PROJECT_ID <Project ID>
azd env set AZURE_AI_PROJECT_ENDPOINT <Project endpoint>
azd env set FOUNDRY_PROJECT_ENDPOINT <Project endpoint>
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME <Agent model deployment>
```

- `azd env new agentops-optimizer` creates a set of saved values.
  `--subscription` and `--location` say where the project is.
- Each `azd env set NAME value` saves one value. The endpoint goes in twice
  because different `azd` commands read different names.

The values stay in the `.azure` folder inside `$HOME\agentops-optimizer`.

### Check that your agent answers

This command calls version 1 of your agent once:

```powershell
azd ai agent invoke helpdesk-opt --version 1 --protocol responses --new-conversation 'How do I reset my password?'
```

- `helpdesk-opt` is the agent service in `azure.yaml`.
- `--version 1` calls exactly version 1.
- `--protocol responses` uses the agent's chat protocol.
- `--new-conversation` starts from scratch.

**Expected:** an answer that cites `KB-PASSWORD-v1`. If you get an access
error, send it to the instructor before the session.

Keep this folder until the invitation's **Keep your work until** date. Start
the [Advanced without Ship lab](../labs/04-advanced/optimizer/lab.md).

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
