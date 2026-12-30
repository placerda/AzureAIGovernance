# Prepare the Foundry environment

![Set the stage. Let the learning happen. Prepare the essentials so the group can focus on the agent.](../assets/banners/instructor.png)

**INSTRUCTOR/ADMIN.** Complete this once, before
[deploying the help desk agent](../labs/shared/helpdesk-agent/README.md).
Participants do not follow this guide.

**One environment for the class:** the instructor prepares one Foundry project,
shared by all participants, with two model deployments and the baseline and
candidate versions of the help desk agent. Each participant signs in with their
own account and runs their own evaluation against the same candidate.
Evaluation results and traces are stored in the shared project, not isolated
by participant.

**What you are preparing:** a Microsoft Foundry project, two model deployments
and monitoring. The agent will use one model to answer requests; evaluation
will use the other to score those answers. A project alone does not deploy the
help desk agent.

Complete steps **A and B** of
[instructor machine preparation](technical-setup.md#1-get-the-files-and-tools) first.
The administrator needs permission to create resources and assign roles in the
workshop resource group, such as **Owner** on that group. Do not give participants
Owner access.

**Before you start:** the workshop organizer confirms the subscription, resource group,
region, model capacity and retention date. Use only the supplied fictional data.
This portal route uses basic project settings; if policy requires a private
network, have the administrator supply a compliant project and connection
instructions. Do not disable network restrictions to follow the course.

**On this page**

- [1. Create or reuse the project](#1-create-or-reuse-the-project)
- [2. Deploy the two models](#2-deploy-the-two-models)
- [3. Connect monitoring](#3-connect-monitoring)
- [4. Give people access](#4-give-people-access)
- [5. Copy the project values and sign in](#5-copy-the-project-values-and-sign-in)

## 1. Create or reuse the project

**What you will have at the end of steps 1 to 3:**

```text
Resource group  rg-agentops-YYYYMMDD-initials      <- you create it in Azure portal (1b)
├── Foundry resource                               <- created for you with the project (1c)
│   ├── Project  agentops-YYYYMMDD-initials        <- you create it in the Foundry portal (1c)
│   └── Model deployments  agentops-agent, agentops-eval   (step 2)
├── Application Insights                          (step 3; may already be created in 1c)
└── Log Analytics workspace                        (step 3; dedicated to Application Insights)
```

You use two portals: **Azure portal** for the resource group, then the
**Foundry portal** for the project. You never create the Foundry resource by
hand: the Foundry portal creates it when you create the project.

<a id="choose-the-region"></a>

### 1a. Choose the region

**Why this matters:** not every Azure region offers everything the workshop
uses. Pick one region and use it for the resource group, the Foundry project
and Application Insights. The region must support all of these:

- [hosted agents (Agent Service)](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions), to run the help desk agent;
- [batch evaluation](https://learn.microsoft.com/azure/foundry/concepts/evaluation-regions-limits-virtual-network#supported-regions-for-batch-evaluations), for the Evaluate and Ship labs;
- [trace-to-dataset generation](https://learn.microsoft.com/azure/foundry/concepts/evaluation-regions-limits-virtual-network#supported-regions-for-data-generation), for the Advanced lab;
- `gpt-5.4-mini` and `gpt-5-mini` with the **Global Standard** deployment type ([step 2](#2-deploy-the-two-models)).

**Recommended:** East US 2. Regions that also met all four conditions when
this guide was checked (December 2026): East US, Central US, North Central US,
South Central US, West US, West US 3 and Sweden Central.

Regions change: if you pick one not listed here, check it against the four
links above first.

A supported region does not guarantee model capacity. If a model deployment
fails for quota in [step 2](#2-deploy-the-two-models), ask the administrator
for more quota, or choose another region from the list before creating
anything else.

### 1b. Create the resource group (Azure portal)

A **resource group** is the folder in Azure that will hold everything the
workshop creates, so you can manage and later delete it together. If the
organizer already gave you an approved workshop resource group, skip to 1c.
Otherwise, the subscription administrator creates it:

1. In [Azure portal](https://portal.azure.com), open **Resource groups > Create**.
2. Select the approved subscription and enter `rg-agentops-YYYYMMDD-initials`.
3. Choose the region from [1a](#1a-choose-the-region), then **Review + create > Create**.
4. If the setup administrator is someone else, open the group, select
   **Access control (IAM) > Add > Add role assignment**, choose **Owner**, select
   the setup administrator under **Members**, then **Review + assign**. This is
   the access used to create the project and deploy the models in steps 1c and 2.

**Expected:** the group exists and is empty. Keep permissions scoped to this
group.

### 1c. Create the project (Foundry portal)

**Why this step:** the project is where the agent runs and where evaluations
and traces are kept. Now switch from Azure portal to the Foundry portal. The
**Advanced options** below are where you link the project to the resource
group from 1b; the portal then creates the Foundry resource and the project
inside that group.

1. Open [Microsoft Foundry](https://ai.azure.com) and sign in with the approved account.
2. Turn on **New Foundry** if the portal offers that switch.
3. Open the project selector at the upper left and select **Create new project**.
4. Enter `agentops-YYYYMMDD-initials`, using your workshop date and initials.
   **Do not select Create yet.**
5. Open **Advanced options**. Select the approved subscription and, in
   **Resource group**, the group you created in 1b.
6. In **Location**, select the same region as the resource group
   ([1a](#1a-choose-the-region)). Check both fields again, then select **Create**.

> [!WARNING]
> If you select **Create** without opening **Advanced options**, the portal
> creates a **new** resource group with a default name and region, and puts the
> Foundry resource there. The project would then be outside your workshop group
> and possibly in an unsupported region. If that happens, ask the administrator
> to delete that new group, and create the project again.

**Expected:** resource creation completes and the new project's **Home** opens.
Back in Azure portal, the resource group from 1b lists the Foundry resource
(type **Foundry**). The project is inside it, so it does not appear as a
separate line. If the creation wizard offered to include typical resources,
the group may also list an Application Insights resource and a Log Analytics
workspace: keep them, step 3 uses them.
For a failed creation, retain the error and ask the administrator to resolve it;
do not create several replacement projects.

### Or: reuse an existing Foundry project

Instead of 1b and 1c:

1. Open its owner-approved browser link and compare the project name with the owner's assignment.
2. Open **Manage > Project details** and find the **Project endpoint**.
3. Continue with the model, monitoring and access steps below, reusing matching resources.

The endpoint must have the form
`https://RESOURCE.services.ai.azure.com/api/projects/PROJECT`.
An Azure OpenAI endpoint or Azure Machine Learning workspace alone is not
a Foundry project, so it cannot be used here.

See [Create a Foundry project](https://learn.microsoft.com/azure/foundry/how-to/create-projects)
for the portal creation reference.

## 2. Deploy the two models

**ADMIN. Why two deployments:** keep the model answering requests separate
from the model grading them. These are model deployments, not agent versions.

| Purpose | Model to select | Deployment name |
| --- | --- | --- |
| Help desk answers and function calls | `gpt-5.4-mini` | `agentops-agent` |
| Coherence and similarity scores | `gpt-5-mini` | `agentops-eval` |

The agent choice follows the
[official Responses tools sample](https://github.com/microsoft-foundry/foundry-samples/blob/cb1c420dfcdf0be8614780ade6a8bf53796943f8/samples/python/hosted-agents/agent-framework/responses/02-tools/azure.yaml).
The scoring choice follows [Foundry's judge guidance](https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/general-purpose-evaluators).
Similarity uses a judge here, not an embedding model.

For each row in the table:

1. In the project, select **Catalog** in the left navigation, open the **Models**
   tab and search for the model name.
2. Open its card, then select **Custom deploy > Custom settings**.
3. Enter the deployment name from the table.
4. In **Deployment type**, select **Global Standard**, only if the owner approves
   global processing.
5. Expand **Model version settings**. Keep the displayed **Model version**. In
   **Model version upgrade policy**, replace the default, **Upgrade once new
   default version becomes available**, with the option that upgrades only when
   the current version expires, so the model does not change between your
   rehearsal and the class.
6. Set **Tokens per Minute Rate Limit** within the available quota. Use the
   [capacity and cost plan](technical-setup.md#plan-model-capacity-and-cost)
   to check how many participants can start together and what the class costs.
7. Keep the default **Guardrails** unless the owner requires another policy.
   Have the owner approve the model version and capacity, then select **Deploy**.
8. Open **Build > Models** and wait for the deployment to show **Succeeded**.

Do not choose **Batch**. If the model, approved deployment type or quota is
unavailable, send the displayed error to the administrator before continuing.
Do not silently substitute a model; the instructor must rehearse the selected
agent and judge together.

**Reusing deployments?** Open each in **Build > Models**. Confirm its underlying
model, version and successful status. Keep its actual deployment name for step 5;
it does not have to be renamed to match the examples.

**Expected:** both deployments appear in **Build > Models**. Save their names
and model versions with the instructor's files.
See [model deployment instructions](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/deploy-foundry-models)
for quota and deployment details.

## 3. Connect monitoring

**Why this step:** learners must see what the tools actually did, not just the
agent's final answer. The agent sends these execution records to Application
Insights, which shows them as traces. The records are stored in the Log
Analytics workspace linked to Application Insights, and that workspace sets how
long they are kept.

**First check whether monitoring is already connected.** Depending on the
options chosen in 1c, the portal may already have created Application Insights
and connected it to the project. No agent is needed for this check. In the
project, select **Manage** at the top, then **Project details** in the left
navigation, and open the **Connections** tab:

- **A row with Category `AppInsights` is listed:** monitoring is connected.
  Its **Target** shows the resource it points to. Confirm it is in your
  workshop resource group and that its workspace meets the requirement
  below, then go to the expected result.
- **No connection, but the resource group has an Application Insights
  resource:** select **Add connection**, choose Application Insights, select that
  resource and connect it.
- **No connection and no Application Insights resource:** create one first, as
  below.

**Workspace requirement.** Application Insights must use a **dedicated Log
Analytics workspace in the workshop resource group**, not a shared workspace
from another team or subscription. The access in step 4 is assigned on this
resource group, so it only covers a workspace that lives there. It also keeps
retention and table protection changes away from other applications.

**Create Application Insights:**

1. Open [Azure portal](https://portal.azure.com), search for **Application Insights**, then select **Create**.
2. Select the approved subscription and workshop resource group, and the same
   region as the Foundry project.
3. Enter `appi-agentops-YYYYMMDD-initials`, using the same date and initials.
4. Under **Log Analytics Workspace**, select a new workspace in the workshop
   resource group. If the selector shows a workspace from another resource
   group, create one there first, for example `log-agentops-YYYYMMDD-initials`.
5. Select **Review + create**, then **Create**; wait for deployment to complete.
6. Return to Foundry **Manage > Project details > Connections**, select
   **Add connection**, choose Application Insights and select that resource.

After creation, open Application Insights **Overview** and follow its
**Workspace** link. Confirm that the workspace's resource group is the
workshop resource group, and keep its name for the next part. See
[Application Insights creation](https://learn.microsoft.com/azure/azure-monitor/app/create-workspace-resource).

**Protect the generative AI content.** Use the standard Azure Monitor log
authorization model and configure `AppGenAIContent` as a protected table
before the workshop. Validate trace access using the instructor's non-admin
test account.

1. In the workspace, open **Settings > Properties**. Keep **Access control
   mode** at **Use resource or workspace permissions**, and keep **Data
   authorization mode** at its default, not **Data actions only**.
2. Open **Settings > Tables**, select the ellipsis (**...**) next to
   `AppGenAIContent`, then **Manage table**. Set **Protection level** to
   **Protected** and select **Save**.
3. After [step 4](#4-give-people-access), sign in with the test account. In
   Application Insights, open **Logs**, switch to **KQL mode** and run
   `genAIContent | take 5`. Rows appear once the help desk agent has been
   invoked. Run `AppGenAIContent | take 5` from the workspace's own **Logs**:
   it returns no rows, because protected content is read through Application
   Insights only.

See [protect generative AI content](https://learn.microsoft.com/azure/azure-monitor/app/protect-sensitive-content)
and [protected tables](https://learn.microsoft.com/azure/azure-monitor/logs/protected-tables-configure).

**Expected:** the connection is listed. The trace list can still be empty:
the help desk agent has not been deployed or invoked yet.
For a connection error, stop and give the administrator the resource name and error.

The [hosting library exports telemetry automatically](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-hosted-agent-telemetry)
when monitoring is connected. Do not add another exporter or paste an Application
Insights connection string into the agent configuration.
[Agent deployment](../labs/shared/helpdesk-agent/README.md#2-deploy-and-test-the-baseline)
enables the tool-content capture required by this fictional exercise.

## 4. Give people access

**ADMIN. Why this step:** participants and the instructor use the agent, run
evaluations and read traces. Opening the project does not grant access to the
traces, so there are two places to assign roles: Foundry for the agent and
models, and the Azure portal for the traces.

**One set of roles for everyone.** This is a workshop on a dedicated resource
group, so the instructor, the attendees and the instructor's test account all
get the same roles.

> [!NOTE]
> **Class group or individual assignments.** If your organization allows it,
> create one Microsoft Entra group with all of these people and assign each
> role once to the group. The steps below say **class group** for this.
> Many organizations do not create groups for a single course. In that case,
> assign each role to every person individually, wherever the steps say
> **class group**.

### Assign Foundry access

| Assign to | Role | Where | Why |
| --- | --- | --- | --- |
| Class group: instructor, attendees and test account | Foundry User | Parent Foundry resource, in Foundry | Use the agent, run evaluations with the scoring model and open traces in Foundry. The models belong to the parent resource, and a role there also applies to the project. |
| Class group, only when the class includes **Advanced** | Foundry Project Manager | Project, in the Azure portal | Foundry Insights on a hosted agent requires it; see [Advanced preparation](../instructor-guide/insights-prep/README.md). Everyone gets it, so the instructor and participants keep the same access. |

**1. Foundry User on the parent resource (in Foundry)**

1. Open **Manage > Resource details**, select the **Users** tab, then
   **Add user**.
2. In **Add people**, select the class group. In **Role**, choose
   **Foundry User**. Select **Add user**.

**Expected:** the **Users** tab lists the class group with **Foundry User**. In
**Manage > Project details > Users**, the same group appears with
**Inherited access**. Rows marked **View only** come from the subscription or
resource group and cannot be edited in Foundry.

**2. Foundry Project Manager on the project (in the Azure portal, Advanced only)**

The project's **Add user** in Foundry has no role choice, so use the Azure portal.

1. In Foundry, open **Manage > Project details** and select **Open in Azure
   portal**. The Azure portal opens on the project itself, not on the parent
   resource.
2. Select **Access control (IAM) > Add > Add role assignment**.
3. Search for **Foundry Project Manager** and select it. Some screens still
   show its previous name, **Azure AI Project Manager**.
4. Under **Members**, select **Select members**, choose the class group, then
   **Review + assign**.

**Expected:** back in **Manage > Project details > Users**, the class group has
a row with **Foundry Project Manager**, next to its inherited **Foundry User**
row. Some screens still show the previous **Azure AI** role names; see
[Foundry roles](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).

### Assign monitoring access in Azure portal

The traces live in Application Insights, and Application Insights stores them
in its Log Analytics workspace. Foundry's **Add user** does not cover these
resources, so assign each role in the Azure portal, on the scope in the
**Where** column. The two scopes are:

- **Workshop resource group:** the one you created in 1b, for example
  `rg-agentops-YYYYMMDD-initials`.
- **Connected Application Insights:** the resource shown in the **Target**
  column of the `AppInsights` row in Foundry **Manage > Project details >
  Connections**. If you created it in step 3, it is
  `appi-agentops-YYYYMMDD-initials`. If the portal created it in 1c, use the
  name shown in **Target**.

| Assign to | Role | Where | Why |
| --- | --- | --- | --- |
| Class group | Monitoring Contributor | Workshop resource group | Read telemetry, inspect retention settings and create alert rules. The resource group contains Application Insights and its dedicated workspace, and an alert rule is a new resource saved there. |
| Class group | Privileged Monitoring Data Reader | Connected Application Insights | Read protected GenAI trace content: the tool arguments and results in the protected `AppGenAIContent` table. Without it, those rows stay hidden. |

> [!NOTE]
> These permissions are specific to the workshop exercises. For read-only
> monitoring, Monitoring Reader or Log Analytics Reader can be used at the
> appropriate resource scope instead of Monitoring Contributor. Privileged
> Monitoring Data Reader is only required to access protected telemetry
> content, such as the protected AppGenAIContent table.

1. In the [Azure portal](https://portal.azure.com), open the scope in the
   **Where** column, then **Access control (IAM)**.
2. Select **Add > Add role assignment** and choose the role.
3. Under **Members**, select **User, group, or service principal**, then
   **Select members**, and select the class group.
4. Finish with **Review + assign**. Repeat for the second row.

**Expected:** each scope's **Access control (IAM) > Role assignments** lists
its role for the class group. New assignments can take up to 10 minutes to
apply to log queries. Then run the test account check in
[step 3](#3-connect-monitoring). If **Add role assignment** is disabled, the
resource group's access administrator must do it.

### Give the project's identity access

The **project managed identity** is the project's own Azure account, separate
from people and from the agent. Some Foundry features run as this identity
instead of as the signed-in user, and it has no access until you assign it;
being a child of the parent resource does not give it any.

| Assign to | Role | Where | Why |
| --- | --- | --- | --- |
| Project managed identity | Foundry User | Parent Foundry resource | Foundry Insights calls the analysis model as this identity. |
| Project managed identity | Reader | Connected Application Insights | Foundry Insights and **Add to dataset** read the traces as this identity. |
| Project managed identity | Privileged Monitoring Data Reader | Connected Application Insights | The same features need the tool arguments and results in the protected `AppGenAIContent` table. |

These features are used in **Advanced**. Assign the three roles anyway, so the
environment is ready for every module.

1. In the [Azure portal](https://portal.azure.com), open the resource in the
   **Where** column, then **Access control (IAM) > Add > Add role assignment**.
2. Choose the role. Under **Members**, select **Managed identity**, then
   **Select members**, and choose the workshop **project**, not the parent
   resource with a similar name.
3. Finish with **Review + assign**. Repeat for each row.

**Expected:** **Access control (IAM) > Check access** for the project's
identity shows the role on each resource.

Foundry automatically creates an identity for the hosted agent. The agent uses
the project's Responses API to call the model and runs its simulated tools
locally. No additional role assignments or app registrations are required for
the agent identity in this workshop. See
[hosted-agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions#agent-access-beyond-defaults).

## 5. Copy the project values and sign in

**INSTRUCTOR. Why this step:** deployment needs the Azure resource identifier;
evaluation needs the HTTPS project endpoint. They are different values.
Signing in to the browser does not sign in either command-line tool.

Copy these values from your own screens. The examples only show the format;
do not paste them. All but the deployment names are on one page: in Foundry,
**Manage > Project details**.

| Value | Where to copy it | Example format |
| --- | --- | --- |
| Tenant ID | **Manage > Project details** > **Tenant ID** | `11111111-2222-3333-4444-555555555555` |
| Project ID | **Manage > Project details** > **Project ID**. It also contains the subscription, resource group, parent resource and project names | `/subscriptions/66666666-7777-8888-9999-000000000000/resourceGroups/rg-agentops-contoso/providers/Microsoft.CognitiveServices/accounts/agentops-contoso-resource/projects/agentops-contoso` |
| Project endpoint | **Manage > Project details** > **Project endpoint**. Not the resource endpoint: it must end in `/api/projects/<project name>` | `https://agentops-contoso-resource.services.ai.azure.com/api/projects/agentops-contoso` |
| Agent model deployment name | **Build > Models** > **Deployments** tab > the deployment of `gpt-5.4-mini` from [step 2](#2-deploy-the-two-models) | `agentops-agent` |
| Scoring deployment name | Same tab > the deployment of `gpt-5-mini` | `agentops-eval` |

In the PowerShell window from machine preparation:

**What this block does:** reads the five copied values, takes the
subscription, resource group, parent resource and project names from the
Project ID, and signs you in to Azure.

```powershell
$TenantId = (Read-Host 'Tenant ID').Trim()
$ProjectId = (Read-Host 'Project ID').Trim()
$ProjectEndpoint = (Read-Host 'Project endpoint').Trim().TrimEnd('/')
$ModelDeployment = Read-Host 'Agent model deployment name (normally agentops-agent)'
$JudgeDeployment = Read-Host 'Scoring deployment name (normally agentops-eval)'
$Parts = $ProjectId.Trim('/').Split('/')
if ($Parts.Count -ne 10 -or $Parts[6] -ne 'accounts' -or $Parts[8] -ne 'projects') {
    throw 'Copy the full Project ID from Manage > Project details.'
}
$SubscriptionId = $Parts[1]
$ResourceGroup = $Parts[3]
$FoundryResource = $Parts[7]
$ProjectName = $Parts[9]
if ($ProjectEndpoint -notmatch "/api/projects/$([regex]::Escape($ProjectName))$") {
    throw 'Wrong Project endpoint. Copy Project endpoint from Manage > Project details; it ends in /api/projects/<project name>.'
}
az login --tenant $TenantId --output none
if ($LASTEXITCODE -ne 0) { throw 'Azure CLI sign-in failed.' }
az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) { throw 'Approved subscription unavailable.' }
az account show --query '{tenantId:tenantId,id:id,name:name}' --output table
```

**Expected:** the table shows the copied Tenant ID and the subscription from the
Project ID. Stop if either differs.

**What this block does:** lets the deployment tool (`azd`) reuse the Azure CLI
sign-in above, so you do not sign in a second time.

```powershell
azd config set auth.useAzCliAuth true
azd auth login --check-status
if ($LASTEXITCODE -ne 0) { throw 'Azure Developer CLI cannot use the Azure CLI sign-in.' }
```

**What this block does:** confirms that the project exists. Read-only.

```powershell
if (-not $ProjectId) { throw 'No project values in this window. Run the first block of this step, or Load the saved project values if you already saved them.' }
az resource show --ids $ProjectId --query id --output tsv
if ($LASTEXITCODE -ne 0) { throw 'Project lookup failed. Check the Project ID and account with the administrator.' }
"Resource group: $ResourceGroup | Parent resource: $FoundryResource | Project: $ProjectName"
"Project endpoint: $ProjectEndpoint"
```

**Expected:** the command prints the same Project ID, then the three names,
which must match **Manage > Project details**. The endpoint ends in
`/api/projects/PROJECT`; it is not a browser address or an Azure OpenAI endpoint.

**What this block does:** saves the values on your computer, so you never type
them again. They go to the `azd` environment `agentops-workshop` of the agent
folder, a file under its `.azure` folder that Git ignores. The agent deployment
reads them from there. Creates nothing in Azure.

```powershell
if (-not $ProjectId -or -not $RepoRoot) { throw 'Set $RepoRoot and run the first block of this step in this window first.' }
$AgentFolder = Join-Path $RepoRoot 'agentops\workshop\labs\shared\helpdesk-agent'
$Location = az resource show --ids $ProjectId --query location --output tsv
azd env new agentops-workshop --subscription $SubscriptionId --location $Location --no-prompt --cwd $AgentFolder
if ($LASTEXITCODE -ne 0) { azd env select agentops-workshop --cwd $AgentFolder }
$Settings = [ordered]@{
    AZURE_TENANT_ID                = $TenantId
    AZURE_SUBSCRIPTION_ID          = $SubscriptionId
    AZURE_LOCATION                 = $Location
    AZURE_RESOURCE_GROUP           = $ResourceGroup
    AZURE_AI_PROJECT_ID            = $ProjectId
    AZURE_AI_ACCOUNT_NAME          = $FoundryResource
    AZURE_AI_PROJECT_NAME          = $ProjectName
    AZURE_AI_PROJECT_ENDPOINT      = $ProjectEndpoint
    FOUNDRY_PROJECT_ENDPOINT       = $ProjectEndpoint
    AZURE_AI_MODEL_DEPLOYMENT_NAME = $ModelDeployment
    AGENTOPS_JUDGE_DEPLOYMENT      = $JudgeDeployment
}
foreach ($name in $Settings.Keys) {
    azd env set $name $Settings[$name] --cwd $AgentFolder
    if ($LASTEXITCODE -ne 0) { throw "Could not save $name." }
}
azd env get-values --cwd $AgentFolder
```

- `az resource show ... --query location` reads the project's Azure region.
- `azd env new agentops-workshop` creates the environment. If it already
  exists, `azd env select` uses it. `--cwd $AgentFolder` runs `azd` as if
  PowerShell were in the agent folder.
- Each `azd env set NAME value` saves one value.
- `azd env get-values` prints what was saved.

**Expected:** the list shows your project ID and endpoint, `agentops-agent`
and `agentops-eval` (or your deployment names).

<a id="load-the-saved-project-values"></a>

### Load the saved project values

**Use this in every new PowerShell window**, after setting `$RepoRoot` with the
**Clone already exists** block in
[Set the course folder](technical-setup.md#set-the-course-folder).
Do not run the blocks above again.

**What this block does:** reads the saved values back into the same variables
and selects the workshop subscription. Creates nothing in Azure.

```powershell
if (-not $RepoRoot) { throw 'Set $RepoRoot with the Clone already exists block first.' }
$AgentFolder = Join-Path $RepoRoot 'agentops\workshop\labs\shared\helpdesk-agent'
$Saved = azd env get-values --cwd $AgentFolder --output json | ConvertFrom-Json
if (-not $Saved.AZURE_AI_PROJECT_ID) { throw 'Nothing saved yet. Run Foundry environment step 5 first.' }
$TenantId        = $Saved.AZURE_TENANT_ID
$SubscriptionId  = $Saved.AZURE_SUBSCRIPTION_ID
$ResourceGroup   = $Saved.AZURE_RESOURCE_GROUP
$ProjectId       = $Saved.AZURE_AI_PROJECT_ID
$FoundryResource = $Saved.AZURE_AI_ACCOUNT_NAME
$ProjectName     = $Saved.AZURE_AI_PROJECT_NAME
$ProjectEndpoint = $Saved.AZURE_AI_PROJECT_ENDPOINT
$ModelDeployment = $Saved.AZURE_AI_MODEL_DEPLOYMENT_NAME
$JudgeDeployment = $Saved.AGENTOPS_JUDGE_DEPLOYMENT
az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) { throw "Azure CLI sign-in expired. Run az login --tenant $TenantId, then this block again." }
"Project: $ProjectName | Endpoint: $ProjectEndpoint"
```

- `azd env get-values --output json` prints the saved values as JSON, and
  `ConvertFrom-Json` turns them into an object. Each next line copies one value
  into its variable.
- `az account set --subscription` selects the workshop subscription. The Azure
  CLI sign-in stays valid in a new window, so you normally do not sign in again.

**Expected:** the last line shows your project name and endpoint.

Keep the project browser link, names and model versions with the instructor's files,
not in the public repository.

**Next:** step 3 of the instructor technical setup, [deploy and test the baseline and candidate](../labs/shared/helpdesk-agent/README.md), in the same PowerShell window.
The environment is prepared, but the help desk agent is not installed yet.
The later [participant rehearsal](technical-setup.md#rehearse-with-participant-access)
must demonstrate that the deployed agent and scoring model work together.
