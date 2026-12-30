# Ship with Azure Pipelines

[Ship lab](../lab.md) | [Pipeline template](ship.yml)

Action 2 installs `.azuredevops\pipelines\ship-<alias>.yml` on your
`ship/<alias>` branch. You do not paste or rename YAML.

[Azure Repos CI batching](https://learn.microsoft.com/azure/devops/pipelines/repos/azure-repos-git#batching-ci-runs)
holds new push runs until the current run finishes, including the wait for
approval and the verification stage. It does not cover manual runs or retries.
Use **Run** only to create the first run. If it gets stuck, cancel it or reject
its approval and wait for it to finish before pushing again.

## Bind the pipeline once

1. Push from [Ship Action 4](../lab.md#4-run-and-reject-the-candidate).
2. Select **Pipelines > New pipeline > Azure Repos Git**. Choose the class
   repository and **Existing Azure Pipelines YAML file**.
3. Select your branch and `/.azuredevops/pipelines/ship-<your alias>.yml`.
4. Select **Run** once and name the pipeline `ship-<your alias>`.

## Review runs

1. On the run **Summary**, open **Related > Published**. Select
   `agentops-dev-results`, select **Download artifacts**, and extract the ZIP.
   Read the report and trace using Ship Action 4.
2. If the run reaches **Approve and promote** with the flawed candidate,
   select **Cancel** at the top of the run. Wait for it to finish before
   pushing the corrected source.
3. For the corrected run, send its link to the instructor, who approves it,
   only when Ship Action 5's evidence matches. After verification, download
   `ship-release-manifest` from **Related > Published**.

If a stage fails, open the first failed task and keep the run. For a failed
release use the [Ship recovery procedure](../lab.md#7-recover-from-a-bad-release).

The template pins the [Foundry extension for Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)
and uses the instructor's [Ship setup](../../../pre-work/README.md#ship).
