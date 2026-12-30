# Ship class repository with Azure Pipelines

[Back to Ship preparation](technical-setup.md#ship)

Use this page only if your class runs Ship on Azure Pipelines instead of GitHub
Actions. Follow the [Ship preparation](technical-setup.md#ship) steps in order,
and replace each GitHub instruction with the one below. Allow 120 minutes for
the lab, because participants also create their pipeline.

## 1. Create the empty class repository

Create an Azure Repos repository in the class's Azure DevOps project. Clear
**Add a README**. Give the participants the project's **Contributors** group,
which can also create pipelines.

## 2. Push the starting files

Same as GitHub. Use the Azure Repos clone URL as `<class repository URL>`.

## 3. Let the pipelines sign in to Azure

**AZURE ADMINISTRATOR.** In **Project settings > Service connections**, create
an **Azure Resource Manager** connection with
[workload identity federation](https://learn.microsoft.com/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops),
scoped to the workshop resource group. Name it `agentops-azure` and select
**Grant access permission to all pipelines**. Then give it the same roles as
the GitHub identity.

## 4. Add the class settings

Collect the same values. In **Pipelines > Library > + Variable group**, create
a group named `agentops`:

- Add every row of the table except `AZURE_CLIENT_ID`. Add every name, because
  Azure Pipelines turns a missing name into literal text.
- Lock `APPLICATIONINSIGHTS_CONNECTION_STRING`.
- Add `AZURE_SERVICE_CONNECTION` with the value `agentops-azure`.
- Under **Pipeline permissions**, select **Open access**.

## 5. Create the approval environments

In **Pipelines > Environments**, create `dev` and `production`. On
`production`, open **Approvals and checks > Approvals** and add yourself. On
both, open **Security > Pipeline permissions** and select **Open access**.

More about [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments?view=azure-devops)
and [approvals](https://learn.microsoft.com/azure/devops/pipelines/process/approvals?view=azure-devops).
