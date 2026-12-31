# Prepare Foundry Insights evidence for Advanced

[Back to Advanced instructor setup](../../pre-work/technical-setup.md#advanced-optional)

Prepare one evidence set for Action 2 of the **Advanced AgentOps workshop
lab**. Participants use it to identify a recurring problem before they turn
their own Outlook trace into a regression case. Seed and scan before class.

## 1. Prepare an isolated training target

- Use the workshop's deployed **synthetic help desk agent** in an approved
  Foundry training project with no real or unrelated traffic in the scan scope.
  Use the **baseline** version, not the candidate. The baseline is the released
  agent that the lab scenario describes: it reports the Outlook limitation
  honestly and handles the VPN controls correctly. The candidate has deliberate
  defects, so its VPN controls would not be a clean comparison. Get the exact
  baseline `.../agents/<name>/versions/<number>` reference from
  [the help desk deployment's version record](../../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references).
  Do not use a production agent.
- Follow [Foundry Insights prerequisites](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights#prerequisites).
  Check region, connected Application Insights, approved judge deployment,
  permissions for the correct identity, and capture of the training agent's tool
  arguments and results. Running Insights on a hosted agent, like the help desk
  agent, also requires **Foundry Project Manager** on the project. It is given
  to the whole class group, so the instructor and participants keep the same
  access, as in
  [Foundry environment step 4](../../pre-work/foundry-environment.md#4-give-people-access). Do not add permissions beyond step 4
  or expand content capture to make the exercise work. Keep scheduled analysis off.
- Use PowerShell 7 and complete [Instructor technical setup](../../pre-work/technical-setup.md)
  for the Azure Developer CLI, Foundry agents extension and workshop sign-in.

## 2. Seed a repeatable batch

In your workshop clone, open PowerShell in
`agentops\workshop\instructor-guide\insights-prep`, beside
[`Seed-InsightsDemo.ps1`](Seed-InsightsDemo.ps1).

Do a dry run of the fixed batch for the exact training version without sending requests:

```powershell
$TrainingVersion = Read-Host 'Exact baseline version URL from the workshop version record'
pwsh -NoProfile -File .\Seed-InsightsDemo.ps1 -AgentVersionUrl $TrainingVersion
```

The dry run shows the fixed batch: 12 copies of the lab's Outlook case and
4 supported VPN controls, interleaved in the same order each time. It does not
call Azure or write evidence. Confirm the printed target before sending:

```powershell
pwsh -NoProfile -File .\Seed-InsightsDemo.ps1 -AgentVersionUrl $TrainingVersion -Submit
```

Approve the PowerShell confirmation only for the isolated training target.
The script sends one request per new session and verifies the returned agent
version. Under `$HOME\agentops-insights-demo`, it saves the plan and an
incremental `responses.jsonl` of case IDs, UTC times, versions and Response IDs.
It does not fabricate spans, save raw HTTP headers or start a scan. The hosted
agent emits the traces. If the script stops early, keep the partial receipts
and resolve the problem before planning another batch. Do not blindly retry.

## 3. Prepare the evidence

1. In Foundry, open **Build > Agents**, select the seeded agent, then open
   **Traces**. Use the recorded Response IDs to verify at least two separate
   Outlook traces and one VPN control. Confirm the version and inspect the
   executed `check_service_status` span. The Outlook traces should show
   `service="outlook"` and the message `Only the simulated VPN service is supported.`
   The VPN control should show `service="vpn"` and a supported result.
   A completed response alone does not prove that the correct tool ran.
2. After those traces are visible, select the agent's **Insights** tab. Under
   **Settings > Monitor settings > Insights**, use the configured judge and include **Tool call failures** as a
   priority. If needed, use this fixed guidance: “Look for repeated service
   status lookups that prevent the user from verifying the status. Distinguish
   unsupported services from an outage or an incorrect answer.” Keep
   scheduling off and select **Run now** once.
3. Use the **History** icon next to **Run now** to check the scan outcome. Review the insight and highlighted
   traces against the seeded batch. Save the version, scan time, insight link
   and three verified Response ID / Trace ID pairs (two Outlook and one VPN)
   in the instructor's private evidence folder. Retain them only for the
   approved workshop period.

The seed is repeatable, but ingestion and AI grouping are not deterministic.
The first analysis can look back seven days. Previous rehearsals can appear,
and the linked trace count need not match the batch. Do not run repeated
scans or increase traffic during class to force a result.

## 4. Set the participant evidence route

1. Try the prepared insight, two Outlook traces and the VPN control. The
   control is outside the Outlook group. Use native evidence only if you can
   open all three traces and the insight.
2. Fill in **Insights evidence** under **Advanced settings** in the class
   invitation with the insight link, the training agent and version, and
   links to the two Outlook examples and the VPN control. If you have only
   Trace IDs, include the training agent's **Traces** page link as well.
3. If the insight does not match the case or participant access is blocked,
   set **Insights evidence** to `Offline simulation`. Open the
   [offline simulation](agentops-insights-exercise.html) from the workshop
   clone in a local browser. Its counts are illustrative. Rehearse the
   same review and decision before continuing to a live trace-to-dataset
   step with the participant's own synthetic Outlook trace.
