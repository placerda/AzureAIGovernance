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
- [5. Sign in from PowerShell](#5-copy-the-project-values-and-sign-in)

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
- [AI red teaming](https://learn.microsoft.com/azure/foundry/concepts/evaluation-regions-limits-virtual-network#supported-regions-for-ai-red-teaming), for the safety scan in the Evaluate lab;
- [Agent Optimizer for hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#limitations-and-availability), for the Advanced lab (every hosted-agent region except Norway East);
- `gpt-5.4-mini` and `gpt-5-mini` with the **Global Standard** deployment type ([step 2](#2-deploy-the-two-models)).

**Recommended:** East US 2. Regions that also met all five conditions when
this guide was checked (January 2027): North Central US and Sweden Central.
AI red teaming is the narrowest condition: a region such as West US 3 runs
everything else but not the safety scan.

Regions change: if you pick one not listed here, check it against the five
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
   **Minimum: 100,000 TPM on each deployment, even for a rehearsal with one
   person.** One Evaluate run fits in less, but a Foundry Insights scan and
   an Agent Optimizer job use the scoring model much harder. At 30,000 TPM the
   Insights scan fails with *The analysis model remained rate-limited*. The
   plan assumes 230,000 TPM.
7. Keep the default **Guardrails** unless the owner requires another policy.
   Have the owner approve the model version and capacity, then select **Deploy**.
8. Open **Build > Models** and wait for the deployment to show **Succeeded**.

Do not choose **Batch**. If the model, approved deployment type or quota is
unavailable, send the displayed error to the administrator before continuing.
Do not silently substitute a model; the instructor must rehearse the selected
agent and judge together.

**Reusing deployments?** Open each in **Build > Models**. Confirm its underlying
model, version and successful status. Keep its actual deployment name for the agent deployment;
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
  below. Skip only **Create Application Insights** and continue with
  **Protect the generative AI content**.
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
before the workshop.

1. In the workspace, open **Settings > Properties**. Keep **Access control
   mode** at **Use resource or workspace permissions**, and keep **Data
   authorization mode** at its default, not **Data actions only**.
2. Open **Settings > Tables** and search for `AppGenAIContent`.
   - **The table is listed:** select the ellipsis (**...**) next to it, then
     **Manage table**. Set **Protection level** to **Protected** and select
     **Save**.
   - **The table is not listed:** this is normal in a new workspace. The table
     appears only after the agent sends its first content. Write **table
     protection pending** in your notes and continue. You protect it in
     [agent deployment step 2](../labs/shared/helpdesk-agent/README.md#2-deploy-and-test-the-baseline),
     right after the first fictional request and before any other request or
     participant access.
3. After [step 4](#4-give-people-access), in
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
group, so the instructor and the attendees get the same roles.

> [!NOTE]
> **Class group or individual assignments.** If your organization allows it,
> create one Microsoft Entra group with all of these people and assign each
> role once to the group. The steps below say **class group** for this.
> Many organizations do not create groups for a single course. In that case,
> assign each role to every person individually, wherever the steps say
> **class group**.

> [!IMPORTANT]
> **The instructor always gets every class group role.** This includes a
> rehearsal or dry run with no attendees yet. Assign each role to your own
> account at the same scope shown in the table, not at a narrower scope such
> as a single table. Foundry Insights, for example, checks
> **Privileged Monitoring Data Reader** on the connected Application Insights
> resource. A table-level assignment keeps **Run scan now** disabled.

### Assign Foundry access

| Assign to | Role | Where | Why |
| --- | --- | --- | --- |
| Class group: instructor and attendees | Foundry User | Parent Foundry resource, in Foundry | Use the agent, run evaluations with the scoring model and open traces in Foundry. The models belong to the parent resource, and a role there also applies to the project. |
| Class group, only when the class includes **Advanced** | Foundry Project Manager | Project, in the Azure portal | Foundry Insights on a hosted agent requires it; see [Advanced preparation](technical-setup.md#advanced-optional). Everyone gets it, so the instructor and participants keep the same access. |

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
apply to log queries. Then run the trace check in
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

<a id="5-copy-the-project-values-and-sign-in"></a>

## 5. Sign in from PowerShell

**INSTRUCTOR. Why this step:** signing in to Foundry in the browser does not
sign in the command-line tools. The next page deploys the agent from
PowerShell.

In Foundry, open **Manage > Project details** and copy the **Tenant ID** and
the **Project ID**. The **Subscription ID** is the part of the Project ID
after `/subscriptions/`.

In any PowerShell window, run these three commands.
Replace each value between `< >` with yours, without the `< >`:

```powershell
az login --tenant <Tenant ID>
```

```powershell
az account set --subscription <Subscription ID>
```

```powershell
azd config set auth.useAzCliAuth true
```

- `az login --tenant` opens the browser to sign in to the workshop tenant.
- `az account set --subscription` selects the project's subscription.
- `azd config set auth.useAzCliAuth true` lets the deployment tool (`azd`) use
  the same sign-in, so you do not sign in twice.

**Expected:** no error. The sign-in stays valid in new PowerShell windows, so
you do not repeat this step for each window.

Keep the project browser link, names and model versions with the instructor's files,
not in the public repository.

**Next:** step 3 of the instructor technical setup, [deploy and test the baseline and candidate](../labs/shared/helpdesk-agent/README.md).
The environment is prepared, but the help desk agent is not installed yet.
The later [participant rehearsal](technical-setup.md#rehearse-with-participant-access)
must demonstrate that the deployed agent and scoring model work together.
