# Foundry Insights instructor demo

[Back to Teaching Observe and Operate](../observe-operate.md)

**Learning outcome:** use a generated insight to prioritize a recurring failure,
verify representative tool actions, and decide what to do next.

**Format:** optional four-minute demonstration after the workshop's single-trace
walkthrough. Do setup and scanning before class, not on screen.

## 1. Prepare an isolated training target

- Use the workshop's deployed **synthetic help desk agent** in an approved
  Foundry training project with no real or unrelated traffic in the scan scope.
  Get the exact `.../agents/<name>/versions/<number>` reference from
  [the help desk deployment's version record](../../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references).
  Do not use a production agent.
- Follow [Foundry Insights prerequisites](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights#prerequisites).
  Check region, connected Application Insights, approved judge deployment,
  permissions for the correct identity, and capture of the training agent's tool
  arguments and results. Do not change permissions or capture settings to
  get around denied access. Keep scheduled analysis off for this demo.
- Use PowerShell 7 and complete [Instructor technical setup](../../pre-work/technical-setup.md)
  for the Azure Developer CLI, Foundry agents extension and workshop sign-in.

## 2. Seed a repeatable batch

In your workshop clone, open PowerShell in
`agentops\workshop\instructor-guide\insights-demo`, beside
[`Seed-InsightsDemo.ps1`](Seed-InsightsDemo.ps1).

Preview the fixed batch for the exact training version without sending requests:

```powershell
$TrainingVersion = Read-Host 'Exact Foundry agent version URL from the workshop version record'
pwsh -NoProfile -File .\Seed-InsightsDemo.ps1 -AgentVersionUrl $TrainingVersion
```

The preview shows the fixed batch: 12 copies of the lab's Outlook case and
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

## 3. Rehearse the native demo

1. In Foundry, open **Build > Agents**, select the seeded agent, then open
   **Traces**. Use the recorded Response IDs to verify at least two separate
   Outlook traces and one VPN control. Confirm the version and inspect the
   executed `check_service_status` span. The Outlook traces should show
   `service="outlook"` and the message `Only the simulated VPN service is supported.`
   The VPN control should show `service="vpn"` and a supported result.
   A completed response alone does not prove that the correct tool ran.
2. After those traces are visible, open **Insights**. In the approved training
   monitor, use the configured judge and include **Tool call failures** as a
   priority. If needed, use this fixed guidance: “Look for repeated service
   status lookups that prevent the user from verifying the status. Distinguish
   unsupported services from an outage or an incorrect answer.” Keep
   scheduling off and select **Run now** once.
3. Use **History** to check the scan outcome. Review the insight and highlighted
   traces against the seeded batch. Save the version, scan time, insight link
   and two verified Response ID / Trace ID pairs in the instructor's private
   evidence folder. Retain them only for the approved workshop period.

The seed is repeatable, but ingestion and AI grouping are not deterministic.
The first analysis can look back seven days. Previous rehearsals can appear,
and the linked trace count need not match the batch. If no matching insight
with reviewable evidence appears, use a previously verified training insight or
open the [offline simulation](agentops-insights-demo.html) from your workshop
clone in a local browser. Its counts are illustrative, not evidence from this
batch. Do not run repeated scans or increase traffic during class to force a
result.

## 4. Present in four minutes

| Time | Show | Ask |
| --- | --- | --- |
| 1:00 | Open the prepared insight. Identify the affected version, repeated behavior and why it matters. | What does this tell us that a single trace could not? |
| 1:45 | Open two Outlook traces and one healthy VPN control. Compare actual arguments and tool results. | Did the agent make up a status, or could the tool not verify it? |
| 1:15 | Route the coverage gap to the tool owner. Keep the honest fallback as a proposed regression case. | What should we require before releasing a change? |

End on the distinction: **Observe** records the case as a proposal. The
optional **Advanced** lab adds it to the versioned dataset and exercises the
release gate. This demo does not run an evaluation or promote a release.
