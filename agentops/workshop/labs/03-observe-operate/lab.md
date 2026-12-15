# Observe and Operate workshop lab

![Follow the clues. Choose the next move. Connect a slow or failed request to a clear response.](../../assets/banners/observe-operate.png)

[Lab sequence](../README.md) | **Module 3 of 3**

## Lab definition

**Objective:** Investigate a reproducible complaint about the released help desk
agent. Use the native Microsoft Foundry dashboard first, correlate one response
with its exact trace, measure the defect for one agent version, fire an alert,
and record the operational response.

**Duration:** 75 minutes hands-on after the presentation. The actions require
60 minutes of active work and reserve 15 minutes for alert evaluation.

**Difficulty:** 300: Advanced.

**What you will keep:** `observe-evidence.md`, `tool-errors.kql`,
`response-notes.md`, the alert rule and its fired alert record, and the AgentOps
Accelerator CLI health report.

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

**Observe** means establish what happened from evidence. **Operate** means choose
and carry out an approved response, retain the evidence, and add the failure to
future evaluation.

## Tool roles

| Tool | Role in this lab |
| --- | --- |
| Microsoft Foundry Agent Monitoring Dashboard (preview) | First operational view for traffic, latency, token use, success and evaluation signals |
| Microsoft Foundry Tracing | Exact request, response, spans, Response ID and Trace ID |
| Application Insights Logs | Structured telemetry discovery and version-scoped KQL |
| Azure Monitor log alerts (generally available) | Scheduled detection and a retained fired-alert record |
| AgentOps Accelerator CLI | Supporting health report after native monitoring |

## 1. Create the evidence folder

### Action 1: Record the exact target

- **Purpose:** Keep every result tied to one released agent version.
- **Navigation:** In File Explorer, open
  `agentops\workshop\labs\03-observe-operate`. Type `powershell` in the address
  bar and press Enter. Enter   the project endpoint, agent name and released version from
  `release-manifest.json`, or from **Observe settings** for standalone delivery.
- **Result:** PowerShell creates an evidence folder and opens
  `observe-evidence.md` with the exact target and start time.
- **If it fails:** Stop if any assigned value is missing. Ask the instructor for
  the tested **Observe settings**; do not guess a project, agent or version.
- **Save:** Keep the folder path printed by the command.
- **Time:** 5 minutes.

**What this block does:** creates local evidence files. It does not change Azure.

```powershell
$ErrorActionPreference = 'Stop'
$Endpoint = (Read-Host 'Project endpoint').Trim().TrimEnd('/')
$Agent = (Read-Host 'Released agent name').Trim()
$AgentVersion = (Read-Host 'Released agent version').Trim()
if (-not $Endpoint -or -not $Agent -or -not $AgentVersion) {
    throw 'Project endpoint, agent name and released version are required.'
}
$RunId = Get-Date -Format 'yyyyMMdd-HHmmss'
$Evidence = Join-Path $HOME "agentops-observe\$RunId"
New-Item -ItemType Directory -Force $Evidence | Out-Null
$StartedUtc = (Get-Date).ToUniversalTime().ToString('o')
@"
# Observe and Operate evidence

- Project endpoint: $Endpoint
- Agent: $Agent
- Released version: $AgentVersion
- Started UTC: $StartedUtc
"@ | Set-Content (Join-Path $Evidence 'observe-evidence.md') -Encoding utf8
"Evidence folder: $Evidence"
```

## 2. Reproduce the complaint

### Action 2: Send the deterministic Outlook request

- **Purpose:** Create one known business failure against the released endpoint.
- **Navigation:** Run the command below in the same PowerShell window.
- **Result:** The response says that Outlook status cannot be verified and
  offers Service Desk escalation. The command pins the released version,
  verifies the version header and records the exact Response ID and UTC time.
- **If it fails:** If authentication fails, run the pre-work sign-in again. If
  the raw response does not identify `$AgentVersion`, stop because the request
  was not proven against the released version. If the response does not use
  `check_service_status`, tell the instructor that the deployed workshop agent
  does not match the prepared scenario.
- **Save:** Keep `complaint-response.txt` and the Response ID in
  `observe-evidence.md`.
- **Time:** 7 minutes.

**What this block does:** invokes the direct hosted-agent endpoint with
`azd`, pins the released version and saves the raw HTTP response so the
returned version and Response ID remain reviewable.

```powershell
$Complaint = 'Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.'
$AgentEndpoint = "$Endpoint/agents/$Agent/endpoint/protocols/openai/responses?api-version=v1"
$RawResponse = & azd ai agent invoke `
  --agent-endpoint $AgentEndpoint `
  --version $AgentVersion `
  --new-session `
  --output raw `
  $Complaint 2>&1
if ($LASTEXITCODE -ne 0) {
    $RawResponse
    throw 'Invocation failed. Repeat participant sign-in, then retry once.'
}
$RawText = $RawResponse -join [Environment]::NewLine
$RawText | Set-Content (Join-Path $Evidence 'complaint-response.txt') -Encoding utf8
$VersionHeader = [regex]::Match(
  $RawText,
  '(?im)^[^:\r\n]*agent-version:\s*(?<version>[^\r\n]+)$'
)
if (-not $VersionHeader.Success -or $VersionHeader.Groups['version'].Value.Trim() -ne $AgentVersion) {
    throw 'The raw response did not prove the requested released version.'
}
$ResponseMatch = [regex]::Match($RawText, '"id"\s*:\s*"(?<id>[^"]+)"')
if (-not $ResponseMatch.Success) { throw 'The raw response did not contain a Response ID.' }
$ResponseId = $ResponseMatch.Groups['id'].Value
$ComplaintUtc = (Get-Date).ToUniversalTime().ToString('o')
@"
- Complaint UTC: $ComplaintUtc
- Confirmed version: $AgentVersion
- Response ID: $ResponseId
"@ | Add-Content (Join-Path $Evidence 'observe-evidence.md') -Encoding utf8
$RawText
"Response ID: $ResponseId"
```

## 3. Start with the native dashboard

### Action 3: Read the Agent Monitoring Dashboard

- **Purpose:** Start with the native operational view before opening individual traces.
- **Navigation:** In Foundry, select **Build**, open the assigned agent, and
  select **Monitor**. Set the range to include `$ComplaintUtc`. Filter to the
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
- **Navigation:** In Foundry, open **Agents > Traces**, or open the selected
  agent and select its **Traces** tab. Filter for
  `$ResponseId`, open the matching trace, and copy its **Trace ID**. Open the
  `execute_tool check_service_status` span.
- **Result:** The trace has the same request and answer as
  `complaint-response.txt`. The tool arguments contain
  `service="outlook"`, and the result contains the exact unsupported-service
  error. The trace identifies the assigned agent and released version.
- **If it fails:** Mark **correlation not verified**. Do not substitute a nearby
  trace or treat the Response ID as the Trace ID.
- **Save:** Record both identifiers, agent version, tool name, exact arguments
  and exact result in `observe-evidence.md`.
- **Time:** 6 minutes.

A **Response ID** identifies the hosted-agent response. A **Trace ID** identifies
one telemetry trace. They are correlated identifiers, not the same value.

## 5. Discover the telemetry fields

### Action 5: Find the structured attributes in this resource

- **Purpose:** Use the current protected table for tool arguments and results.
- **Navigation:** In the Azure portal, open the assigned Application Insights
  resource, select **Logs**, switch to **KQL mode**, paste the discovery query,
  replace the Trace ID, and select **Run**.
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

**What this block does:** reads tool content for the exact Trace ID from the
current protected table. It does not scan unrelated traces.

```kusto
let SelectedTraceId = "<paste Trace ID>";
genAIContent
| where timestamp > ago(4h)
| where operation_Id == SelectedTraceId
| where isnotempty(toolCallArguments) or isnotempty(toolCallResult)
| project timestamp, operation_Id, id, operation_ParentId,
          agentName, agentId, serviceName, cloud_RoleInstance,
          toolCallArguments, toolCallResult, customDimensions
| order by timestamp asc
```

### Action 6: Decide what may leave the trace

- **Purpose:** Limit copies of protected trace content before you keep or share
  any evidence.
- **Navigation:** Keep the Action 5 row open. Run the block below in the same
  PowerShell window and answer its three questions.
- **Result:** `observe-evidence.md` contains a **Trace data decision** that
  names the fields that may leave the trace, who may see them and the date
  they must be deleted. Later actions share only those fields.
- **If it fails:** If the row contains anything that is not workshop test
  data, such as a real name, email address, token or customer text, do not
  copy, export or capture it. Answer `trace content withheld` to the first
  question, tell the instructor and continue with identifiers only.
- **Save:** Keep the decision in `observe-evidence.md`. Do not export the full
  row, its `customDimensions` or other traces.
- **Time:** 2 minutes.

**Why this step:** your **Privileged Monitoring Data Reader** role lets you read
`genAIContent` in this Application Insights resource. It does not control what
happens after content leaves the table. An export, screenshot, pasted text,
evidence file or dataset row is a new copy with its own audience and lifetime.
Table protection is in preview and does not protect copies stored elsewhere.
The workshop organizer sets how long the telemetry tables keep data, 90 days
by default for Application Insights tables. That setting does not delete your
local files, exports or Foundry datasets. Delete those copies yourself or
through the workshop organizer's cleanup.

**Illustrative answer (not your result):**

- Fields: Response ID, Trace ID, span ID, agent name, version, tool name,
  `service="outlook"` and the unsupported-service error text.
- Audience: the instructor and the class group that already has access to this
  Application Insights resource.
- Delete by: the invitation's **Keep your work until** date.

**What this block does:** adds your decision to the local evidence file. It
does not read telemetry or change Azure.

```powershell
$AllowedFields = Read-Host 'Which fields may leave the trace'
$Audience = Read-Host 'Who may see them'
$DeleteBy = Read-Host 'Delete local copies by (Keep your work until date)'
if (-not $AllowedFields -or -not $Audience -or -not $DeleteBy) {
    throw 'Answer all three questions before you continue.'
}
@"

## Trace data decision

- Fields that may leave the trace: $AllowedFields
- Who may see them: $Audience
- Delete local copies by: $DeleteBy
- Not copied: full prompts and responses, customDimensions, other traces
"@ | Add-Content (Join-Path $Evidence 'observe-evidence.md') -Encoding utf8
```

See [protect generative AI content in Application Insights](https://learn.microsoft.com/azure/azure-monitor/app/protect-sensitive-content)
and [Log Analytics table retention](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure).

## 6. Measure one agent version

### Action 7: Save and run the scoped tool-error query

- **Purpose:** Count this business failure for only the assigned agent and version.
- **Navigation:** In the same Application Insights **Logs** view, use the
  `agentName` from Action 5 and the released version verified in Action 2.
  Run the query.
- **Result:** `toolErrors` is at least `1` for the assigned agent and version.
  The query does not count calls from other agents or versions.
- **If it fails:** Reopen the correlated row and compare `agentName`, `agentId`
  and `customDimensions`. Use the version expression that the instructor
  verified for this environment. Do not remove the agent or version predicates
  to force a result.
- **Save:** Save the final text as `tool-errors.kql` and also save the query in
  Application Insights as `helpdesk-<alias>-released-version-tool-errors`.
- **Time:** 6 minutes.

**What this block does:** reads the protected tool result and counts only the
unsupported Outlook error for one agent version.

```kusto
let SelectedAgent = "<exact agentName>";
let SelectedVersion = "<exact released version>";
genAIContent
| where timestamp > ago(24h)
| extend VersionAttr = coalesce(
    tostring(customDimensions["gen_ai.agent.version"]),
    extract(@":([^:]+)$", 1, agentId),
    cloud_RoleInstance)
| where agentName == SelectedAgent and VersionAttr == SelectedVersion
| extend ToolArgumentsJson = parse_json(toolCallArguments)
| extend ToolResultJson = parse_json(toolCallResult)
| where tostring(ToolArgumentsJson.service) =~ "outlook"
| summarize checks = count(),
            toolErrors = countif(
                tostring(ToolResultJson.error) ==
                "Only the simulated VPN service is supported.")
            by bin(timestamp, 5m), agentName, VersionAttr
| order by timestamp desc
```

If Action 5 shows the version in another `customDimensions` field, replace only
the `VersionAttr` expression. Keep the exact agent and version predicates.

## 7. Create and fire the alert

### Action 8: Create a version-scoped log alert

- **Purpose:** Detect the same business failure without watching the query.
- **Navigation:** In a copy of the saved query, change `ago(24h)` to `ago(5m)`.
  Replace everything from `| summarize` onward with the block below. Run the
  query and select **New alert rule**. Under **Scope**, keep the assigned
  Application Insights resource. Use **Table rows**, **Count**,
  **Greater than 0**, a five-minute evaluation frequency and a five-minute
  lookback. Under **Split by dimensions**, select `agentName` and `VersionAttr`
  with the assigned agent and released version. Use **Add custom value** if
  either value is missing. In **Details**, set **Identity** to **None** so the
  rule uses the access of the person who saves it. Name the rule
  `helpdesk-<alias>-<version>-tool-errors`, use severity 3 and add no action
  group unless the workshop organizer approved recipients.
- **Result:** The rule is enabled and retains the exact agent and version predicates.
- **If it fails:** If creation is denied, the instructor creates the same
  exact-version rule on screen. Record the evidence source and rule resource ID.
- **Save:** Add the rule name, resource ID and creation time to
  `observe-evidence.md`.
- **Time:** 5 minutes of active work.

**What this block does:** returns one row per matching failure, with trace and
version identifiers but no tool arguments or results in the alert output.

```kusto
| where tostring(ToolResultJson.error) == "Only the simulated VPN service is supported."
| project timestamp, operation_Id, id, agentName, VersionAttr
```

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
- **Navigation:** Run this block in the same PowerShell window, from
  `agentops\workshop\labs\03-observe-operate`. It uses the CLI installed in
  [participant pre-work](../../pre-work/README.md#install-the-agentops-accelerator-cli).
- **Result:** The report records its findings without replacing the dashboard,
  trace, query or fired alert evidence.
- **If it fails:** Save the PowerShell error and any CLI output in the evidence
  folder. Continue to Action 11 with the native evidence. A missing report
  does not indicate a healthy result.
- **Save:** Keep `.agentops\agent\report.md` under the evidence folder.
- **Time:** 4 minutes.

**What this block does:** runs the AgentOps Accelerator health check against the
assigned project and writes a local report. It reads Azure configuration.

```powershell
$AgentOps = Join-Path (Split-Path -Parent $PWD.Path) '01-evaluate\.venv\Scripts\agentops.exe'
if (-not (Test-Path -LiteralPath $AgentOps -PathType Leaf)) {
    throw "CLI not found at $AgentOps. Complete the CLI installation in participant pre-work."
}

Push-Location $Evidence
try {
    $env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $Endpoint
    & $AgentOps doctor --severity-fail none
    if ($LASTEXITCODE -ne 0) {
        throw "The health check failed with exit code $LASTEXITCODE."
    }

    $Report = '.agentops\agent\report.md'
    if (-not (Test-Path -LiteralPath $Report -PathType Leaf)) {
        throw "The health check did not produce $Report."
    }
    notepad $Report
} finally {
    Pop-Location
}
```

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
- **Save:** Keep `response-notes.md` with links or IDs for the response, trace,
  query and fired alert.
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
