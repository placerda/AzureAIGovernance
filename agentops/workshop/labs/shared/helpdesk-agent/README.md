# Deploy the help desk agent

![Meet your help desk agent. Give it a place to run. Prepare the two Foundry versions used throughout the workshop.](../../../assets/banners/host-setup.png)

**For the instructor creating or updating the course agent.** Do this after
[Foundry environment setup](../../../pre-work/foundry-environment.md).
Skip it when the baseline and candidate already run.

This folder is a ready deployment project: the agent code plus the
`azure.yaml` that tells Azure Developer CLI (`azd`) how to deploy it. You
deploy straight from your clone; there is nothing to download or copy.
Foundry installs the Python packages during deployment.

| File | Purpose |
| --- | --- |
| [azure.yaml](azure.yaml) | Deployment settings: agent name, Python runtime, model and variant |
| [main.py](main.py) | Starts the agent and accepts requests |
| [instructions.md](instructions.md) | Agent behavior |
| [tools.py](tools.py) | Functions for fictional support articles, service status and tickets |
| [knowledge.json](knowledge.json) | Support articles |
| [requirements.txt](requirements.txt) | Python packages the agent needs |

You will deploy the same code twice:

- The **baseline** cites the password article and sends VPN tickets to
  Network Support.
- The **candidate** is the version participants test. It drops the article
  reference and sends VPN tickets to Software Support. These deliberate bugs
  give participants something to find.

One setting, `HELPDESK_VARIANT`, chooses between them. Tickets are
simulations; do not use employee data.

**On this page**

- [1. Connect the folder to your project](#1-connect-the-folder-to-your-project)
- [2. Deploy and test the baseline](#2-deploy-and-test-the-baseline)
- [3. Deploy and test the candidate](#3-deploy-and-test-the-candidate)
- [4. Point the endpoint to the baseline](#4-point-the-endpoint-to-the-baseline)
- [Optional: debug locally](#optional-debug-locally)
- [Use these versions in the workshop](#use-these-versions-in-the-workshop)

## 1. Connect the folder to your project

Open **PowerShell** from the Start menu and go to the agent folder. Replace
`<repository root>` with the path of your `AzureAIGovernance` folder, for
example `$HOME\AzureAIGovernance`:

```powershell
cd <repository root>\agentops\workshop\labs\shared\helpdesk-agent
```

`cd` changes the current folder. You signed
in to Azure in
[Foundry environment step 5](../../../pre-work/foundry-environment.md#5-copy-the-project-values-and-sign-in),
and that sign-in also works in this new window.

The agent is named `agentops-helpdesk`. In a reused project, check
**Build > Agents** first: if another team already uses that name, change both
`agentops-helpdesk` entries in `azure.yaml` and in the commands below.

Copy these values from Foundry:

| Value | Where to copy it |
| --- | --- |
| Tenant ID | **Manage > Project details** |
| Project ID | **Manage > Project details** |
| Project endpoint | **Manage > Project details**. It ends in `/api/projects/<project name>` |
| Subscription ID | The part of the Project ID after `/subscriptions/` |
| Region | The region you chose for the project, for example `eastus2` |
| Agent model deployment | **Build > Models > Deployments**, the `gpt-5.4-mini` deployment, normally `agentops-agent` |

Copy each command below, replace the value between `< >` with yours, without
the `< >`, and press Enter. They save the values for `azd` in this folder.
They deploy nothing.

Not sure about the region? This command prints it:

```powershell
az resource show --ids <Project ID> --query location --output tsv
```

```powershell
azd env new agentops-workshop --subscription <Subscription ID> --location <Region>
```

```powershell
azd env set AZURE_TENANT_ID <Tenant ID>
```

```powershell
azd env set AZURE_AI_PROJECT_ID <Project ID>
```

```powershell
azd env set AZURE_AI_PROJECT_ENDPOINT <Project endpoint>
```

```powershell
azd env set FOUNDRY_PROJECT_ENDPOINT <Project endpoint>
```

```powershell
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME agentops-agent
azd env get-values
```

- `azd env new agentops-workshop` creates a set of saved values named
  `agentops-workshop`. `--subscription` and `--location` say where the project
  is.
- Each `azd env set NAME value` saves one value. The project endpoint goes in
  twice because different `azd` commands read different names.
- `azd env get-values` prints everything saved.

**Expected:** the list shows your values. They stay in the `.azure` folder
inside this folder, which Git ignores, so you do not type them again. If
`azd env new` says the environment already exists, run
`azd env select agentops-workshop` instead and continue with the other lines.

Foundry
supplies the project endpoint and monitoring connection to the running agent
itself, so do not add them to `azure.yaml`.

<a id="4-deploy-and-test-the-baseline"></a>

## 2. Deploy and test the baseline

**What this block does:** deploys the baseline as a new agent version and
shows its status and version number.

```powershell
azd env set HELPDESK_VARIANT baseline
azd deploy agentops-helpdesk --no-prompt
azd ai agent show agentops-helpdesk
```

- `azd env set HELPDESK_VARIANT baseline` chooses the baseline behavior.
- `azd deploy agentops-helpdesk` publishes the code as a new agent version.
  `--no-prompt` uses the saved values without asking.
- `azd ai agent show` prints the agent as a table.

**Expected:** **Status** is `active`. Write down the **Version** number: this is
your **baseline version**. If the status is still starting, wait and run `show`
again. If `azd deploy` fails, keep the error and inspect it before retrying.

Print the reference of the version you just deployed:

```powershell
azd env get-value AGENT_AGENTOPS_HELPDESK_ENDPOINT
```

Copy the printed line to your instructor notes as **Baseline**. It ends in
`/versions/` and the baseline version number. The Evaluate lab and the class
invitation use it. Keep your notes outside the repository.

**Why test now:** a finished deployment does not prove that the agent answers
or uses its tools. Catch that before class.

Send the baseline a password question and a VPN problem that should create a
ticket. Replace `<baseline version>` with the number you wrote down:

```powershell
azd ai agent invoke agentops-helpdesk --version <baseline version> --protocol responses --new-conversation 'How do I reset my password?'
```

**Table protection pending?** If `AppGenAIContent` was not listed in
[environment step 3](../../../pre-work/foundry-environment.md#3-connect-monitoring),
stop here. This first request is fictional and creates the table. In the Log
Analytics workspace, open **Settings > Tables** and refresh until
`AppGenAIContent` appears, which can take a few minutes. Protect it as in
environment step 3, then send the next request.

```powershell
azd ai agent invoke agentops-helpdesk --version <baseline version> --protocol responses --new-conversation 'VPN reconnect and sign-in failed. Check service status and create a VPN ticket.'
```

`--version` calls exactly that version, `--protocol responses` uses the agent's
chat protocol and `--new-conversation` starts each request from scratch.

Both requests must return an answer. Then check what the tools did.

### Find the tool results

1. In the Foundry project, select **Traces** in the left navigation, under
   **Observe**, or open **Agents**, select `agentops-helpdesk` and select its
   **Traces** tab.
2. Set the time range to include your two requests and open each one.
3. Open `execute_tool lookup_article` or `execute_tool create_ticket`.
4. Read the tool arguments and result in the details panel.

| Request | What the baseline's trace shows |
| --- | --- |
| How do I reset my password? | `lookup_article` returns `KB-PASSWORD-v1` |
| VPN reconnect and sign-in failed... | `create_ticket(category="vpn")` returns Network Support |

**No traces?** Wait a few minutes and refresh. If they still do not appear,
check the Application Insights connection from
[environment step 3](../../../pre-work/foundry-environment.md#3-connect-monitoring)
and the [monitoring access](../../../pre-work/foundry-environment.md#4-give-people-access).

`azure.yaml` turns on content capture, so traces show the tool arguments and
results that participants need as evidence. Use only the fictional workshop
requests.

<a id="5-deploy-and-test-the-candidate"></a>

## 3. Deploy and test the candidate

Same deployment, with the other variant. The baseline version stays as it is.

**What this block does:** deploys the candidate as a second version.

```powershell
azd env set HELPDESK_VARIANT candidate
azd deploy agentops-helpdesk --no-prompt
azd ai agent show agentops-helpdesk
```

**Expected:** **Status** is `active`. Write down the new **Version** number:
this is your **candidate version**.

Print its reference and copy it to your notes as **Candidate**:

```powershell
azd env get-value AGENT_AGENTOPS_HELPDESK_ENDPOINT
```

Send it the same two requests, replacing `<candidate version>`:

```powershell
azd ai agent invoke agentops-helpdesk --version <candidate version> --protocol responses --new-conversation 'How do I reset my password?'
```

```powershell
azd ai agent invoke agentops-helpdesk --version <candidate version> --protocol responses --new-conversation 'VPN reconnect and sign-in failed. Check service status and create a VPN ticket.'
```

Open the two new traces as in [Find the tool results](#find-the-tool-results):

- **Password request:** the `lookup_article` result has no `source` field.
- **VPN request:** the `create_ticket` result has `queue` set to
  `Software Support`.

These are the deliberate bugs. A fluent answer alone does not show them.

<a id="6-keep-the-two-versioned-references"></a>
<a id="4-save-the-two-version-references"></a>

You now have the **Baseline** and **Candidate** references in your notes. The
Evaluate lab and the class invitation use them. If you lose one, do not
redeploy: it is your **Project endpoint**, then
`/agents/agentops-helpdesk/versions/` and the version number shown in
**Build > Agents > agentops-helpdesk**.

## 4. Point the endpoint to the baseline

**Why:** by default, the agent's endpoint sends requests to the latest version,
which is now the candidate. Foundry also labels every trace with the version
the endpoint points to. Point it to the baseline, the released version in the
workshop scenario. Requests that name a version, as every lab does, still reach
that version.

1. Open `azure.yaml` in this folder. Under `name: agentops-helpdesk`, before
   `protocols:`, add this block. Replace `<baseline version>` with your
   baseline number, for example `"1"`:

   ```yaml
           agentEndpoint:
               versionSelector:
                   versionSelectionRules:
                       - type: FixedRatio
                         agentVersion: "<baseline version>"
                         trafficPercentage: 100
   ```

   - `agentEndpoint` sets where requests without a version go.
   - `FixedRatio` with `trafficPercentage: 100` sends all of them to one version.
   - `agentVersion` is that version. Type the number: `azd` variables do not
     work here.

2. Apply it. This updates only the endpoint and creates no new version:

   ```powershell
   azd ai agent endpoint update agentops-helpdesk --no-prompt
   ```

   `endpoint update` reads the block from `azure.yaml`. `--no-prompt` runs
   without questions.

3. Check it:

   ```powershell
   azd ai agent endpoint show agentops-helpdesk --output json --no-prompt
   ```

   **Expected:** `agent_version` shows your baseline number and
   `traffic_percentage` shows `100`. Keep the block in `azure.yaml`, so a
   later deploy keeps the same endpoint.

**Next:** back to the instructor technical setup, [step 4: prepare your module](../../../pre-work/technical-setup.md#4-prepare-your-module).

<a id="4-configure-and-start-locally"></a>

## Optional: debug locally

**Not course pre-work.** Use this only when investigating agent code.

<details>
<summary>Local Python host and optional visual Inspector</summary>

Install Python 3.13 using `pymanager install 3.13`.
If `pymanager` is unavailable, install the
[Python install manager for Windows](https://www.python.org/downloads/windows/) first.
Then run:

**What this block does:** runs the agent on your computer, connected to your
Foundry project. Run it in the agent folder from step 1.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:FOUNDRY_PROJECT_ENDPOINT = azd env get-value FOUNDRY_PROJECT_ENDPOINT
$env:AZURE_AI_MODEL_DEPLOYMENT_NAME = azd env get-value AZURE_AI_MODEL_DEPLOYMENT_NAME
$env:HELPDESK_VARIANT = 'baseline'
$env:OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT = 'false'
.\.venv\Scripts\python.exe .\main.py
```

The server listens on `http://localhost:8088`. For visual inspection, install
[Foundry Toolkit](https://marketplace.visualstudio.com/items?itemName=ms-windows-ai-studio.windows-ai-studio)
in VS Code, then choose **Foundry Toolkit: Open Agent Inspector** from **Ctrl+Shift+P**.
Connect to port 8088 and use the requests in step 2.

Stop your server with **Ctrl+C** when you finish.
If installation fails, contact the package administrator rather than change
the required versions or use an unapproved download source.

</details>

## Use these versions in the workshop

Evaluate calls the two versions running in Foundry, not a server on your
computer. The Ship class repository carries its own copy of this agent's code,
and participants who skip Ship observe the baseline in Observe and Operate.
Follow [owner-approved cleanup](../../../pre-work/technical-setup.md#retention-and-cleanup)
after the workshop.