# Prepare Foundry Insights evidence for Advanced

[Back to Advanced instructor setup](../../pre-work/technical-setup.md#advanced-optional)

Action 2 of the **Advanced** lab shows participants a Foundry Insights finding
about Outlook. Prepare it before class: send traffic, run one scan, share the links.

## 1. Check the target

- Use the help desk agent's **baseline** version, not the candidate. The
  candidate has deliberate defects. You need its full URL: the **Project
  endpoint**, then `/agents/agentops-helpdesk/versions/` and the baseline
  version number. For example:
  `https://<resource>.services.ai.azure.com/api/projects/<project>/agents/agentops-helpdesk/versions/7`.
  It is the **Baseline** reference you saved when you
  [deployed the agent](../../labs/shared/helpdesk-agent/README.md#4-save-the-two-version-references).
  If you lost it, open **Build > Agents > agentops-helpdesk** in Foundry and
  use the latest version deployed with `HELPDESK_VARIANT=baseline`.
- Use a training project with no real traffic.
- Check the [Insights prerequisites](https://learn.microsoft.com/azure/foundry/observability/how-to/agent-insights#prerequisites).
  If you followed the [Foundry environment setup](../../pre-work/foundry-environment.md),
  they are already in place:

  | Check | Where |
  | --- | --- |
  | Supported region, for example `westus3` | Foundry resource **Overview** |
  | A GPT-5 or newer deployment for the judge | **Models + endpoints** |
  | Application Insights connected to the project | **Operate > Admin > Connected resources** |
  | You have **Foundry Project Manager** on the project | [Step 4](../../pre-work/foundry-environment.md#4-give-people-access) |
  | The project managed identity has **Foundry User**, **Reader** and **Privileged Monitoring Data Reader** | [Step 4](../../pre-work/foundry-environment.md#4-give-people-access) |

## 2. Send the traffic

Go to the script folder. `$RepoRoot` is your workshop clone, set in
[Instructor technical setup](../../pre-work/technical-setup.md). If you opened
a new PowerShell window, set it again first.

```powershell
Set-Location "$RepoRoot\agentops\workshop\instructor-guide\insights-prep"
```

Save the baseline URL from step 1. Replace `<baseline version URL>` before
you run it:

```powershell
$TrainingVersion = '<baseline version URL>'
```

Check the plan. The script only prints the 12 Outlook requests and 4 VPN
requests, and the target version. It sends nothing:

```powershell
pwsh -NoProfile -File .\Seed-InsightsDemo.ps1 -AgentVersionUrl $TrainingVersion
```

Send the requests. The script asks for confirmation, then sends the 16
requests one by one. It saves each Response ID in `responses.jsonl`, in a new
folder under `$HOME\agentops-insights-demo` named with the date and time:

```powershell
pwsh -NoProfile -File .\Seed-InsightsDemo.ps1 -AgentVersionUrl $TrainingVersion -Submit
```

- `-AgentVersionUrl` is the agent version that receives the requests.
- `-Submit` sends them. Without it, the script only prints the plan.

## 3. Run the scan

1. In Foundry, open **Build > Agents**, select the agent and open **Traces**.
   Open one Outlook trace and one VPN trace, and check two things:
   - **Version.** The **Agent** column and the spans show the baseline number.
     If the list shows another number, the endpoint is not pointed at the
     baseline. Do [agent deployment step 4](../../labs/shared/helpdesk-agent/README.md#4-point-the-endpoint-to-the-baseline)
     and send the traffic again.
   - **Tool call.** In `execute_tool check_service_status`, the Outlook trace
     has `{"service": "Outlook"}` and `Only the simulated VPN service is supported.`
     The VPN trace has `{"service": "VPN"}` and `"status": "operational"`.
2. Still in **agentops-helpdesk**, open the **Insights** tab, then
   **Settings > Monitor settings > Insights**. Check three things and select
   **Save**:
   - **Judge model** is `agentops-eval`, the workshop's scoring model
     (`gpt-5-mini`). Insights needs a GPT-5 or newer judge. The portal may
     preselect `agentops-agent`, the model the agent itself uses. Change it.
   - **Priorities** include **Tool call failures**. It is there by default.
   - **Scheduled analysis** stays paused.

   Close the settings and select **Run now** once.
3. When the scan finishes (**History** icon), save the insight link and the
   three trace links.

Results vary between scans. Do not run extra scans during class.

## 4. Share it with participants

In the class invitation, under **Advanced settings > Insights evidence**, paste
the insight link, the agent version and the three trace links.

If the insight does not show the Outlook problem, or participants cannot open
it, write `Offline simulation` instead. Participants then use the
[offline simulation](agentops-insights-exercise.html).