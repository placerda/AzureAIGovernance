# Ship with GitHub Actions

[Ship lab](../lab.md) | [Pipeline template](ship.yml)

Action 2 installs the template as `.github\workflows\agentops-deploy-dev.yml`
on your `ship/<alias>` branch. You do not paste or rename YAML.

1. Push from [Ship Action 4](../lab.md#4-run-and-reject-the-candidate).
   Open **Actions > Ship \<your alias>** and select the run for your commit.
2. On the run summary, scroll to **Artifacts** and download
   `agentops-dev-results`. In Downloads, open the ZIP and select **Extract all**.
   Read the report and trace using Ship Action 4.
3. If the run reaches **Review deployments** with the flawed candidate,
   select **Cancel workflow** at the top of the run. For the corrected run,
   send its link to the instructor, who approves it, only when Ship Action 5's
   evidence matches.
4. After **Verify and record release** passes, download and extract
   `ship-release-manifest` from the same run summary.

If a job fails, open the first failed step. Keep the run and fix the issue in
the branch before starting a new run. For a failed release use the
[Ship recovery procedure](../lab.md#7-recover-from-a-bad-release).

The template pins the [Foundry extension for Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)
and uses the instructor's [Ship setup](../../../pre-work/README.md#ship).
