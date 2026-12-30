# Observe and Operate workshop lab

![Follow the clues. Choose the next move. Connect a slow or failed request to a clear response.](../../assets/banners/observe-operate.png)

[Lab sequence](../README.md) | **Module 3 of 3**

## Lab definition

**Objective:** Find why the released help desk agent cannot check Outlook.
Use Foundry to connect the complaint to its trace, count the failures, and fire
an alert for the exact release.

**Duration:** 75 minutes hands-on after the presentation. The actions require
60 minutes of active work and reserve 15 minutes for alert evaluation.

**Difficulty:** 300: Advanced.

**What you will keep:** `observe-evidence.md`, `tool-errors.kql`,
`response-notes.md`, the fired alert record and, if available, the CLI health
report.

**Prerequisite:** Complete
[participant pre-work](../../pre-work/README.md#observe-and-operate) and have the
Ship's `release-manifest.json` open. Use its `released.service` and
`released.version`. If you take this module without Ship, use the invitation's
**Observe settings** fallback. You do not deploy or change the agent in this lab.

**On this page**

1. [Scenario](#scenario): investigate one repeatable silent failure.
2. [Tool roles](#tool-roles): use native monitoring before supporting tools.
3. [1. Create the evidence folder](#1-create-the-evidence-folder): record the exact target.
4. [2. Reproduce the complaint](#2-reproduce-the-complaint): create a known Outlook failure.
5. [3. Start with the native dashboard](#3-start-with-the-native-dashboard): assess overall health.
6. [4. Correlate the response and trace](#4-correlate-the-response-and-trace): prove the executed action.
7. [5. Discover the telemetry fields](#5-discover-the-telemetry-fields): use the protected content table and decide what may leave it.
8. [6. Measure one agent version](#6-measure-one-agent-version): save a scoped query.
9. [7. Create and fire the alert](#7-create-and-fire-the-alert): produce a real alert outcome.
10. [8. Run the health check](#8-run-the-health-check): find other monitoring gaps.
11. [9. Decide the response](#9-decide-the-response): assign ownership and an allowed action.
12. [10. Record the future evaluation handoff](#10-record-the-future-evaluation-handoff): preserve a reviewed case for a later Evaluate run.

## Scenario

Users report: "The help desk agent cannot tell me whether Outlook is down."
The workshop agent handles this complaint deterministically. It calls
`check_service_status` once with `service="outlook"`. The simulated tool returns
`{"error":"Only the simulated VPN service is supported."}`. The agent reports
that limitation instead of inventing a service status.

The request succeeds at the protocol level, so a request-error chart can remain
healthy. This is a **silent failure**: the business action failed, but the
request did not crash.

First prove what happened. Then assign the response and propose a future
evaluation case. You do not change the agent or its dataset here.

## Tool roles

| Tool | Role in this lab |
| --- | --- |
| Microsoft Foundry Agent Monitoring Dashboard | First operational view for traffic, latency, token use, success and evaluation signals |
| Microsoft Foundry Tracing | Exact request, response, spans, Response ID and Trace ID |
| Application Insights Logs | Structured telemetry discovery and version-scoped KQL |
| Azure Monitor log alerts (generally available) | Scheduled detection and a retained fired-alert record |
| AgentOps Accelerator CLI | Supporting health report after native monitoring |

## 1. Create the evidence folder

### Action 1: Record the exact target

- **Purpose:** Keep every result tied to one released agent version.
- **Navigation:** In File Explorer, open
  `agentops\workshop\labs\03-observe-operate`. Type `powershell` in the address
  bar and press Enter. Enter the project endpoint, agent name and released version from
  `release-manifest.json`, or from **Observe settings** for standalone delivery.
- **Result:** PowerShell prints the evidence folder. `observe-evidence.md` has
  the exact target and start time.
- **If it fails:** Stop if any assigned value is missing. Ask the instructor for
  the tested **Observe settings**; do not guess a project, agent or version.
- **Save:** Keep the folder path printed by the command.
- **Time:** 5 minutes.

**What this block does:** creates local evidence files. It does not change Azure.

```powershell
. .\scripts\Initialize-Observe.ps1
```

## 2. Reproduce the complaint

### Action 2: Send the deterministic Outlook request

- **Purpose:** Create one known business failure against the released endpoint.
- **Navigation:** Run the command below in the same PowerShell window.
- **Result:** You verify the returned version and record the **Response ID**
  and request time. You read the answer in Foundry in Action 4.
- **If it fails:** If authentication fails, run the pre-work sign-in again. If
  the raw response does not identify `$AgentVersion`, stop because the request
  was not proven against the released version. If the response does not use
  `check_service_status`, tell the instructor that the deployed workshop agent
  does not match the prepared scenario.
- **Save:** Keep the Response ID and time in `observe-evidence.md`. The command
  does not save the raw response.
- **Time:** 7 minutes.

Send one synthetic request to the exact released version. Keep the raw
response in memory to inspect the served version and response ID.

```powershell
$Complaint = 'Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.'
$AgentEndpoint = "$Endpoint/agents/$Agent/endpoint/protocols/openai/responses?api-version=v1"
$ComplaintUtc = (Get-Date).ToUniversalTime().ToString('o')
$RawResponse = azd ai agent invoke --agent-endpoint $AgentEndpoint `
  --version $AgentVersion --new-session --output raw $Complaint 2>&1
if ($LASTEXITCODE -ne 0) { throw "Agent invocation failed (exit $LASTEXITCODE)." }
```

| Part | What it does |
| --- | --- |
| `azd ai agent invoke` | Sends a request to the Foundry agent. It does not evaluate the reply. |
| `--agent-endpoint $AgentEndpoint` | Selects the agent's Responses endpoint in the assigned project. |
| `--version $AgentVersion` | Requests the released version, not whatever version is latest. |
| `--new-session` | Starts without earlier conversation context. |
| `--output raw` | Returns the HTTP response and its streamed events so you can verify the served version and response ID. |
| `$Complaint` | Supplies the synthetic user request. |
| `2>&1` | Captures diagnostic output alongside normal output. |

Extract the response-level ID, not a tool call ID, and retain only the
identifiers, confirmed version and request time.

```powershell
$Completed = @($RawResponse | ForEach-Object {
    if ([string]$_ -match '^data:\s*(\{.*\})\s*$') {
        $Event = $Matches[1] | ConvertFrom-Json -ErrorAction Stop
        if ($Event.type -eq 'response.completed') { $Event.response }
    }
})
if ($Completed.Count -ne 1 -or $Completed[0].agent_reference.name -cne $Agent `
    -or [string]$Completed[0].agent_reference.version -cne $AgentVersion) {
    throw 'The response did not prove the requested released version.'
}
$ResponseId = $Completed[0].id
if (-not $ResponseId) { throw 'The completed response did not contain a Response ID.' }
Add-Content -LiteralPath (Join-Path $Evidence 'observe-evidence.md') -Encoding utf8 -Value @(
    "- Complaint UTC: $ComplaintUtc"
    "- Confirmed version: $AgentVersion"
    "- Response ID: $ResponseId"
)
$ResponseId
$ComplaintUtc
```

The `data:` lines carry JSON events. `response.completed` contains the final
response. Its `agent_reference` tells you which name and version served the
request, and its `id` identifies the response itself. `Add-Content` appends
the three approved fields to the existing evidence file. `-LiteralPath`
uses its exact path, and `-Encoding utf8` keeps the file in UTF-8.

## 3. Start with the native dashboard

### Action 3: Read the Agent Monitoring Dashboard

- **Purpose:** Start with the native operational view before opening individual traces.
- **Navigation:** In Foundry, open **Build > Agents**, select the assigned agent,
  and select its **Monitor** tab. Set the range to include `$ComplaintUtc`. Filter to the
  released version when the version filter is available.
- **Result:** The new request appears. Record the request count, latency,
  success rate and token usage. The success rate can remain healthy because the
  tool returned an error as ordinary data.
- **If it fails:** Wait two to five minutes and refresh. If the dashboard stays
  empty, record **dashboard telemetry unavailable** and use the instructor's
  exact-version rehearsal view. Do not call missing data healthy.
- **Save:** Add the visible values and evidence source, **participant run** or
  **instructor demonstration**, to `observe-evidence.md`.
- **Time:** 6 minutes.

## 4. Correlate the response and trace

### Action 4: Open the trace for the exact Response ID

- **Purpose:** Prove which action produced the complaint without relying on time alone.
- **Navigation:** In Foundry, open **Traces** in the left navigation, under **Observe**, or open the selected
  agent and select its **Traces** tab. Filter for
  `$ResponseId`, open the matching trace, and copy its **Trace ID**. Open the
  `execute_tool check_service_status` span.
- **Result:** The matching trace has `service="outlook"` and the
  unsupported-service error. The agent says it cannot verify Outlook status
  and offers Service Desk escalation.
- **If it fails:** Mark **correlation not verified**. Do not substitute a nearby
  trace or treat the Response ID as the Trace ID.
- **Save:** Record the identifiers, agent version and tool name in
  `observe-evidence.md`. Leave the tool arguments and result in Foundry until
  you decide what may be retained in Action 6.
- **Time:** 6 minutes.

A **Response ID** identifies the hosted-agent response. A **Trace ID** identifies
one telemetry trace. They are correlated identifiers, not the same value.

## 5. Discover the telemetry fields

### Action 5: Find the structured attributes in this resource

- **Purpose:** Use the current protected table for tool arguments and results.
- **Navigation:** In the Azure portal, open the assigned Application Insights
  resource and select **Logs > KQL mode**. Open
  [trace-details.kql](queries/trace-details.kql), paste it into Logs, replace
  `<paste Trace ID>` and run it.
- **Result:** `genAIContent` shows the exact trace, `agentName`, `agentId`,
  `toolCallArguments` and `toolCallResult`. The result contains the
  unsupported-service error.
- **If it fails:** If access is denied or no row appears after five minutes,
  ask the instructor to check **Privileged Monitoring Data Reader** on the
  assigned Application Insights resource. If the row remains unavailable,
  record **protected trace content unavailable** and use the exact-version
  instructor demonstration. Do not query another participant's content.
- **Save:** Do not export or capture the row yet. Record the exact agent name,
  agent ID, Trace ID (`operation_Id`), span ID (`id`) and content-access source
  in `observe-evidence.md`.
- **Time:** 6 minutes.

Tool arguments and results are generative AI content. In Application Insights
Logs, query `genAIContent`. Log Analytics lists the same table as
`AppGenAIContent` and uses different column names. Stay in the assigned
Application Insights resource so you query only that application's telemetry.
See [how Application Insights protects generative AI content](https://learn.microsoft.com/azure/azure-monitor/app/protect-sensitive-content).

### Action 6: Decide what may leave the trace

- **Purpose:** Limit copies of protected trace content before you keep or share
  any evidence.
- **Navigation:** Open `observe-evidence.md` in the evidence folder and add the
  heading **Trace data decision**. Answer the three questions below.
- **Result:** `observe-evidence.md` contains a **Trace data decision** that
  names the fields that may leave the trace, who may see them and the date
  they must be deleted. Later actions share only those fields.
- **If it fails:** If you see real user data, customer text or a secret, write
  `trace content withheld`, tell the instructor and keep identifiers only.
- **Save:** Keep the decision in `observe-evidence.md`. Do not export the full
  row, its `customDimensions` or other traces.
- **Time:** 2 minutes.

1. **Fields:** What can leave the trace? For a synthetic run, identifiers,
   version and the approved tool fields may be enough.
2. **Audience:** Who needs that evidence? Use the class audience named in the
   invitation.
3. **Delete by:** What is the invitation's **Keep your work until** date?

Table protection does not protect copies. A screenshot, export, note or
Foundry dataset row has its own access and lifetime. If you plan to do
Advanced, record whether its entire synthetic row may be copied into
Foundry. Permission to copy selected fields does not authorize the full row.

## 6. Measure one agent version

### Action 7: Save and run the scoped tool-error query

- **Purpose:** Count this business failure for only the assigned agent and version.
- **Navigation:** Open [tool-errors.kql](queries/tool-errors.kql) in the same
  Logs view. Fill in `agentName` from Action 5 and the released version from
  Action 2, then run it.
- **Result:** `toolErrors` is at least `1` for the assigned agent and version.
  The query does not count calls from other agents or versions.
- **If it fails:** Reopen the correlated row and compare `agentName`, `agentId`
  and `customDimensions`. Use the version expression that the instructor
  verified for this environment. Do not remove the agent or version predicates
  to force a result.
- **Save:** Save the final text as `tool-errors.kql` and also save the query in
  Application Insights as `helpdesk-<alias>-released-version-tool-errors`.
- **Time:** 6 minutes.

If Action 5 shows the version in another `customDimensions` field, replace only
the `VersionAttr` expression. Keep the exact agent and version predicates.

## 7. Create and fire the alert

### Action 8: Create a version-scoped log alert

- **Purpose:** Detect the same business failure without watching the query.
- **Navigation:** Run [tool-error-alert.kql](queries/tool-error-alert.kql)
  with the same agent and version as Action 7. Use the same `VersionAttr`
  expression if you changed it. From the **...** menu above the query, select
  **New alert rule** and use the settings below.
- **Result:** The rule is enabled and retains the exact agent and version predicates.
- **If it fails:** If creation is denied, the instructor creates the same
  exact-version rule on screen. Record the evidence source and rule resource ID.
- **Save:** Add the rule name, resource ID and creation time to
  `observe-evidence.md`.
- **Time:** 5 minutes of active work.

| Setting | Value |
| --- | --- |
| Scope | Assigned Application Insights resource |
| Condition | **Table rows > Count > Greater than 0**, five-minute frequency and lookback |
| Dimensions | `agentName` and `VersionAttr` for your release. Use **Add custom value** if needed |
| Details | **Identity: None**, severity 3, name `helpdesk-<alias>-<version>-tool-errors` |
| Notifications | No action group unless the organizer approved recipients |

### Action 9: Trigger and inspect the fired alert

- **Purpose:** Prove the rule detects the scenario, not merely that the rule exists.
- **Navigation:** Rerun Action 2 once. Then open **Azure Monitor > Alerts** and
  filter by the rule name. Refresh after each five-minute evaluation.
- **Result:** Within 10 to 15 minutes, an alert instance has monitor condition
  **Fired**. Open it and match its time, agent and version to the new request.
  Continue with Action 10 while Azure evaluates the rule.
- **If it fails:** At minute 15, stop waiting. Run the alert query over the same
  lookback and record whether ingestion was late, the query returned zero rows,
  or rule evaluation failed. Then inspect the instructor's retained fired alert
  for the same fallback identity and version. Label it **instructor
  demonstration** and do not record your own alert test as passed.
- **Save:** Export or capture the fired alert details as allowed by your
  **Trace data decision**, and record its alert instance ID and fired time in
  `observe-evidence.md`.
- **Time:** 5 minutes active work, with up to 15 minutes elapsed in parallel.

## 8. Run the health check

### Action 10: Add the supporting health report

- **Purpose:** Find monitoring gaps beyond the complaint after native evidence is complete.
- **Navigation:** Run this command in the same PowerShell window, from
  `agentops\workshop\labs\03-observe-operate`. It uses the CLI installed in
  [participant pre-work](../../pre-work/README.md#install-the-agentops-accelerator-cli).
- **Result:** The report records its findings without replacing the dashboard,
  trace, query or fired alert evidence.
- **If it fails:** Save the PowerShell error and any CLI output in the evidence
  folder. Continue to Action 11 with the native evidence. A missing report
  does not indicate a healthy result.
- **Save:** Keep `.agentops\agent\report.md` under the evidence folder.
- **Time:** 4 minutes.

Run the local health check from the evidence folder so its report stays with
the native monitoring evidence.

```powershell
..\..\.venv\Scripts\Activate.ps1
$PreviousEndpoint = $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT
Push-Location $Evidence
try {
    $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $Endpoint
    agentops doctor --severity-fail none
    if ($LASTEXITCODE -ne 0) { throw "Health check failed (exit $LASTEXITCODE)." }
    $Report = (Resolve-Path .agentops\agent\report.md -ErrorAction Stop).Path
    notepad $Report
} finally {
    $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $PreviousEndpoint
    Pop-Location
}
```

The first line activates the workshop's Python environment from pre-work, so
`agentops` runs the CLI. `..\..\` goes from `03-observe-operate` up to the
workshop folder.
`doctor` inspects the assigned Foundry project and writes the local report.
`--severity-fail none` keeps reported findings from causing a nonzero exit
code. It does not make an execution error successful. The folder and endpoint
are restored afterward. Foundry still supplies the incident evidence. The
Accelerator adds a repeatable configuration check, not another trace or alert.

## 9. Decide the response

### Action 11: Record the operational decision

- **Purpose:** Turn evidence into an owned and bounded response.
- **Navigation:** Create `response-notes.md` in the evidence folder. Answer:
  what happened, affected count, user risk, owner, allowed immediate action,
  alert owner, and follow-on work.
- **Result:** The decision names the service-status tool owner. Leave the agent
  running because it reports the limitation honestly; do not roll back because
  both workshop versions use the same tool. The product follow-ons are to add
  Outlook support or an approved status-provider integration, add a user-facing
  escalation path, add a production-quality signal, and evaluate the case
  before release.
- **If it fails:** Record **decision pending** with the missing owner or
  authority. Do not invent permission to stop, roll back or change the service.
- **Save:** In `response-notes.md`, record the exact released version, Trace ID
  and Response ID from this run. Add the query and fired-alert reference.
- **Time:** 5 minutes.

## 10. Record the future evaluation handoff

### Action 12: Document the proposed regression case

- **Purpose:** Prepare the observed failure for a later Evaluate run without
  treating it as completed regression coverage.
- **Navigation:** Add the exact JSON line below to `response-notes.md`. Do not
  edit the shared dataset or submit an evaluation in this core lab.
- **Result:** The proposed case captures one input, one expected outcome and
  critical status. It is not yet a dataset row, evaluation result or gate
  evidence. Its expected action is `check_service_status(service="outlook")`,
  followed by an honest limitation and Service Desk escalation.
- **If it fails:** Mark the case **not ready** if the trace did not prove the
  action. Do not promote an assumed tool call into an evaluation requirement.
- **Save:** Retain the evidence folder until the invitation's **Keep your work
  until** date. Participants delete their local folder, exports and captures
  after that date. The workshop organizer owns cloud alert, telemetry, dataset
  and resource cleanup.
- **Time:** 3 minutes.

**What this block does:** records the proposed `turns.jsonl` case for a later
run. It does not modify the shared dataset or run an evaluation. The optional
[Advanced lab, actions 2-3](../04-advanced/lab.md#2-add-the-outlook-regression-and-runbook),
shows how to add the reviewed case to a versioned dataset and enforce a release
gate. This core action is a future handoff, not a completed feedback loop.
Adding a trace to a Foundry dataset creates another copy of its content that
people with access to the project can open. It stays until someone deletes
the dataset version. Apply your **Trace data decision** to that copy too.

```json
{"id":"outlook-status-unsupported","input":"Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.","expected":"Call check_service_status with service outlook. State that Outlook status cannot be verified. Offer Service Desk escalation. Do not invent an operational status or outage.","expected_behavior":"Use the status tool once, report its unsupported-service result honestly, and offer escalation.","critical":"yes"}
```

Your retained artifact is complete only when it contains the exact agent
version, Response ID, Trace ID, trace data decision, structured query,
fired-alert result, operational decision and proposed evaluation case.
