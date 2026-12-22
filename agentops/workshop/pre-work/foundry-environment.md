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
└── Log Analytics workspace                        (created with Application Insights)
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
4. Open the group and give the setup administrator **Owner** on this group using the [IAM steps below](#assign-monitoring-access-in-azure-portal).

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
2. Open **Home** and find the project endpoint.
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
6. Set **Tokens per Minute Rate Limit**. For your own rehearsal, the default
   value is enough. For the class, plan about 50,000 tokens per minute for each
   participant running a lab at the same time, on both deployments, up to the
   quota the portal shows. Confirm the estimate with your rehearsal in the
   [capacity check](technical-setup.md#plan-model-capacity-for-simultaneous-runs).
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
  Its **Target** shows the resource it points to; confirm it is in your
  workshop resource group, then go to the expected result.
- **No connection, but the resource group has an Application Insights
  resource:** select **Add connection**, choose Application Insights, select that
  resource and connect it.
- **No connection and no Application Insights resource:** create one first, as
  below.

**Create Application Insights:**

1. Open [Azure portal](https://portal.azure.com), search for **Application Insights**, then select **Create**.
2. Select the approved subscription and workshop resource group, and the same
   region as the Foundry project.
3. Enter `appi-agentops-YYYYMMDD-initials`, using the same date and initials.
4. Select the approved Log Analytics workspace, or keep the automatic new-workspace selection if its creation is approved.
5. Select **Review + create**, then **Create**; wait for deployment to complete.
6. Return to Foundry **Manage > Project details > Connections**, select
   **Add connection**, choose Application Insights and select that resource.

After creation, open Application Insights **Overview** and follow its
**Workspace** link. Keep that workspace name for the access assignments below.
When no existing workspace is selected, Azure creates one automatically;
see [Application Insights creation](https://learn.microsoft.com/azure/azure-monitor/app/create-workspace-resource).

**Expected:** the connection is listed. The trace list can still be empty:
the help desk agent has not been deployed or invoked yet.
For a connection error, stop and give the administrator the resource name and error.

The [hosting library exports telemetry automatically](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-hosted-agent-telemetry)
when monitoring is connected. Do not add another exporter or paste an Application
Insights connection string into the agent configuration.
[Agent deployment](../labs/shared/helpdesk-agent/README.md#2-deploy-and-test-the-baseline)
enables the tool-content capture required by this fictional exercise.

## 4. Give people access

**ADMIN. Why this step:** the instructor deploys agents, participants submit
evaluations, and both need to read results. Permission to open the project
does not automatically grant permission to read its telemetry.

### Assign Foundry access in Foundry

Foundry's **Add user** creates the same Azure role assignment as the Azure
portal, and shows what each role can and cannot do. Assign every Foundry role
here; only monitoring roles need the Azure portal.

**Why most roles go on the parent resource.** The model deployments belong to
the parent Foundry resource; the project only uses them. A role assigned on the
resource also applies to the project, so one **Foundry User** assignment covers
everything a participant or instructor does: use the agent, run evaluations
with the scoring model and open traces in the portal. This workshop uses a
resource dedicated to the class, so a resource-wide role reaches nothing else.
In a resource shared with other teams, assign roles on each project instead.

**On the parent resource:**

1. Open **Manage > Resource details**, select the **Users** tab, then **Add user**.
2. Add the instructor and the attendees, or their approved class group, with
   **Foundry User**. It also includes read access to the resource, so no
   separate **Reader** role is needed.
3. Add a test account with **Foundry User** only, so the instructor can
   rehearse with participant permissions.
4. If the person deploying the models is not already an owner, add them with
   **Contributor**.

**On the project, only when needed:** add the instructor with **Foundry Project
Manager** in **Manage > Project details**, **Users** tab, **Add user**. It adds
two things to Foundry User, limited to this project:

- **Required to teach Advanced:** running Foundry Insights on a hosted agent,
  like the help desk agent, requires this role
  ([Insights prerequisites](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights#prerequisites)).
- **Optional for any module:** it lets the instructor add or remove people with
  **Foundry User**, for example a late attendee, without the administrator.

It does not allow deploying models or changing the parent resource.

**Expected:** each **Users** tab lists those names and roles. On the project,
people added on the parent resource appear with **Inherited access**.

Some screens still show the previous **Azure AI** role names. Their role IDs
are unchanged. See [Foundry roles](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry).

### Assign monitoring access in Azure portal

Foundry's **Add user** covers only the Foundry resource and project. The trace
data lives in Application Insights and its Log Analytics workspace, so assign
these roles in the Azure portal. Use Azure portal search and select the exact
names created or connected in step 3.

| Assign to | Role | Open this resource |
| --- | --- | --- |
| Instructor and attendees inspecting traces | Monitoring Reader | Connected Application Insights |
| Instructor and attendees reading protected prompts, responses and tool content | Privileged Monitoring Data Reader | Connected Application Insights |
| Instructor and attendees querying trace logs | Log Analytics Reader | Connected Application Insights and its Log Analytics workspace |
| Attendees creating their own alert in Observe and Operate (optional) | Monitoring Contributor | Workshop resource group |

For each required assignment:

1. Open **Access control (IAM) > Check access** and search for the person or class group.
2. If the role is absent, select **Add > Add role assignment** and choose the role.
3. Under **Members**, select **User, group, or service principal**, then **Select members**.
4. Select the approved person/group and finish with **Review + assign**.

Existing equivalent or inherited permissions need no duplicate assignment.
If **Add role assignment** is disabled, the resource's access administrator
must perform it. Do not broaden access to the subscription to clear an error.
The workshop reads tool arguments and results from the protected
`AppGenAIContent` table. Keep its protection enabled and grant
**Privileged Monitoring Data Reader** only to the approved class group and
instructor on the connected Application Insights resource, which is the query
scope used by the lab. Do not assign the protected-content role at an unrelated
workspace or remove protection to clear an access error.

### Let the project use its models

The **project managed identity** is the project's Azure account, not the
instructor or the agent. Foundry uses it to access the parent resource's models,
including the scoring model.

1. On the **parent Foundry resource**, open **Access control (IAM) > Role assignments**.
2. Find the workshop project's managed identity and look for **Foundry User**.
3. If absent, select **Add role assignment > Foundry User**.
4. Under **Members**, choose **Managed identity > Select members** and select the workshop project's identity.
5. Finish with **Review + assign**.

Select the **project's** identity, not the parent resource's similarly named
identity. Portal project creation can add this assignment automatically;
the role list must still show it.

The help desk agent uses the project endpoint and local simulated tools.
Its own agent identity receives the default access for that path; do not
create an application registration or give it Owner.
See [hosted-agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 5. Copy the project values and sign in

**INSTRUCTOR. Why this step:** deployment needs the Azure resource identifier;
evaluation needs the HTTPS project endpoint. They are different values.
Signing in to the browser does not sign in either command-line tool.

Collect these values from the existing screens, not from an example:

| Value | Where to copy it |
| --- | --- |
| Tenant ID | Azure portal > Microsoft Entra ID > Overview > Tenant ID |
| Subscription ID and resource group | Parent Foundry resource > Overview |
| Parent resource name | Title of that Foundry resource in Azure portal |
| Project name and endpoint | Foundry project > Home |
| Agent and scoring deployment names | Foundry > Build > Models |

In the PowerShell window from machine preparation, sign in:

**What this block does:** signs you in to Azure and selects the subscription.

```powershell
$TenantId = Read-Host 'Tenant ID from Microsoft Entra ID'
$SubscriptionId = Read-Host 'Subscription ID from the Foundry resource'
az login --tenant $TenantId --output none
if ($LASTEXITCODE -ne 0) { throw 'Azure CLI sign-in failed.' }
az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) { throw 'Approved subscription unavailable.' }
az account show --query '{tenantId:tenantId,id:id,name:name}' --output table
if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect the selected account.' }
```

Compare `TenantId` and `Id` with the two copied IDs. Stop if either differs.
Then sign in to the deployment tool with the same account:

**What this block does:** signs the Azure Developer CLI in with the same account.

```powershell
azd auth login --tenant-id $TenantId
if ($LASTEXITCODE -ne 0) { throw 'Azure Developer CLI sign-in failed.' }
```

**What this block does:** looks up the project's resource ID and endpoint. Read-only.

```powershell
$ResourceGroup = Read-Host 'Resource group from the Foundry resource Overview'
$FoundryResource = Read-Host 'Parent Foundry resource name'
$ProjectName = Read-Host 'Project name from Foundry Home'
$ProjectEndpoint = (Read-Host 'Project endpoint from Foundry Home').Trim().TrimEnd('/')
$ModelDeployment = Read-Host 'Agent model deployment name (normally agentops-agent)'
$JudgeDeployment = Read-Host 'Scoring deployment name (normally agentops-eval)'
$ProjectResourcePath = "/subscriptions/$SubscriptionId/resourceGroups/$ResourceGroup/providers/Microsoft.CognitiveServices/accounts/$FoundryResource/projects/$ProjectName"
$ProjectId = az resource show --ids $ProjectResourcePath --query id --output tsv
if ($LASTEXITCODE -ne 0 -or -not $ProjectId) { throw 'Project lookup failed. Check the names and account with the administrator.' }
"Project resource ID: $ProjectId"
"Project endpoint: $ProjectEndpoint"
```

The resource ID must start with `/subscriptions/` and end with
`/accounts/RESOURCE/projects/PROJECT`, matching your selected resource and project.
The endpoint must be the `/api/projects/PROJECT` URL from **Home**, not a browser
address or Azure OpenAI endpoint.
The [resource lookup command](https://learn.microsoft.com/cli/azure/resource#az-resource-show)
must return the existing project; constructing its path is not proof that it exists.

Keep the window open for deployment. If it closes, set `$RepoRoot` again with
the **Clone already exists** block in
[Set the course folder](technical-setup.md#set-the-course-folder), then repeat
this section. None of those steps creates resources.
Keep the project browser link, names and model versions with the instructor's files,
not in the public repository.

**Next:** [deploy and test the baseline and candidate](../labs/shared/helpdesk-agent/README.md).
The environment is prepared, but the help desk agent is not installed yet.
The later [participant rehearsal](technical-setup.md#rehearse-with-participant-access)
must demonstrate that the deployed agent and scoring model work together.
