# Ship class repository with Azure Pipelines

[Back to Ship preparation](technical-setup.md#ship)

Use this page only if your class runs Ship on Azure Pipelines instead of GitHub
Actions. It follows the same three steps as the
[GitHub preparation](technical-setup.md#ship) and lists only what changes.
Allow 120 minutes for the lab, because participants also create their pipeline.

## 1. Create the class repository

1. In the class's Azure DevOps project, create an Azure Repos repository.
   Clear **Add a README**, and copy its clone URL.
2. Copy and commit the starting files with items a) and b) of the GitHub step 1.
3. Instead of `gh repo create`, push to the new repository. Replace
   `<class repository URL>` with the clone URL:

   ```powershell
   git remote add origin <class repository URL>
   ```

   ```powershell
   git push -u origin main
   ```

   `git remote add origin` links the local folder to the repository, and
   `git push -u origin main` sends the commit.

## 2. Let the pipelines sign in to Azure

**AZURE ADMINISTRATOR.** In **Project settings > Service connections**, create
an **Azure Resource Manager** connection with
[workload identity federation](https://learn.microsoft.com/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops),
scoped to the workshop resource group. Name it `agentops-azure` and select
**Grant access permission to all pipelines**. Then give it the same roles as
the GitHub app registration.

## 3. Configure the project

**a) Participants.** Add them to the project's **Contributors** group, which
can also create pipelines.

**b) Settings the pipeline reads.** Collect the same values as the GitHub
table. In **Pipelines > Library > + Variable group**, create a group named
`agentops`:

- Add every row of the table except `AZURE_CLIENT_ID`. Add every name, because
  Azure Pipelines turns a missing name into literal text.
- Lock `APPLICATIONINSIGHTS_CONNECTION_STRING`.
- Add `AZURE_SERVICE_CONNECTION` with the value `agentops-azure`.
- Under **Pipeline permissions**, select **Open access**.

**c) Approval.** In **Pipelines > Environments**, create `dev` and
`production`. On `production`, open **Approvals and checks > Approvals** and
add yourself. On both, open **Security > Pipeline permissions** and select
**Open access**.

More about [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments?view=azure-devops)
and [approvals](https://learn.microsoft.com/azure/devops/pipelines/process/approvals?view=azure-devops).
