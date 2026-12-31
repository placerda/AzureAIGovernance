# Ship class repository with Azure Pipelines

[Back to Ship preparation](technical-setup.md#ship)

Use this page only if your class runs Ship on Azure Pipelines instead of GitHub
Actions. It follows the same three steps as the
[GitHub preparation](technical-setup.md#ship) and lists only what changes.
Allow 120 minutes for the lab, because participants also create their pipeline.

## 1. Create the class repository

1. In the class's Azure DevOps project, create an Azure Repos repository.
   Clear **Add a README**, and copy its clone URL.
2. Copy the starting files, save `class.env` and commit, with items a) and b)
   of the GitHub step 1.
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
[workload identity federation](https://learn.microsoft.com/azure/devops/pipelines/release/configure-workload-identity?view=azure-devops).
For **Identity type**, choose **App registration or managed identity (manual)**
and use a user-assigned managed identity, created as in
[GitHub step 2](technical-setup.md#2-let-the-pipelines-sign-in-to-azure).
Azure DevOps shows the **Issuer** and **Subject identifier** to add as its
federated credential. Do not use an App registration: Conditional Access for
workload identities blocks it in tenants such as Microsoft's. Name the
connection `agentops-azure` and select **Grant access permission to all pipelines**.

## 3. Configure the project

**a) Participants.** Add them to the project's **Contributors** group, which
can also create pipelines.

**b) Traces.** The pipeline reads every project setting from `class.env`
and signs in with the service connection. In **Pipelines > Library > +
Variable group**, create a group named `agentops`:

- Add `APPLICATIONINSIGHTS_CONNECTION_STRING` with the **Connection String** on
  the Application Insights resource's **Overview** page, and lock it.
- Under **Pipeline permissions**, select **Open access**.

**c) Approval.** In **Pipelines > Environments**, create `dev` and
`production`. On `production`, open **Approvals and checks > Approvals** and
add yourself. On both, open **Security > Pipeline permissions** and select
**Open access**.

More about [Azure Pipelines environments](https://learn.microsoft.com/azure/devops/pipelines/process/environments?view=azure-devops)
and [approvals](https://learn.microsoft.com/azure/devops/pipelines/process/approvals?view=azure-devops).
