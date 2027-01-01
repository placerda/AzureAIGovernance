# AgentOps workshop labs

![Build confidence. One agent step at a time. Evaluate, Ship, Observe and Operate with Microsoft Foundry.](../assets/banners/welcome.png)

**Start with [participant pre-work](../pre-work/README.md), then open the lab
selected in your invitation.** Teaching the workshop? Start with the
[instructor guide](../instructor-guide/README.md) instead.

## Follow the workshop sequence

**Continuous improvement, one help desk agent.** Evaluate finds the missing
password article source and misrouted VPN ticket. Ship uses those findings
to retest and approve its own corrected candidate. Observe and Operate
investigates a different problem on that release: Outlook status is not
supported. In Advanced, you turn the Outlook finding into a regression test,
block a false status claim, and verify recovery.

**What passes forward:** `decision.md` gives Ship the findings, not approval.
Ship's `release-manifest.json` identifies the version Observe checks.
Observe's `response-notes.md` proposes a case, and Advanced decides whether
to add it to the pipeline dataset.

| Order | Open this lab | What you will work on |
| --- | --- | --- |
| 1 | [Evaluate](01-evaluate/lab.md) | 60 minutes: compare exact agent versions using responses, tool actions and evaluation results |
| 2 | [Ship](02-ship/lab.md) | 90 minutes with GitHub Actions or 120 minutes with Azure Pipelines: evaluate, approve and promote one exact agent version |
| 3 | [Observe and Operate](03-observe-operate/lab.md) | 75 minutes: investigate a complaint with traces, a scoped query and a fired alert, then decide the response |
| Optional | [Advanced](04-advanced/lab.md) | 185 minutes: prioritize a recurring issue, build a regression case, compare the candidate on a holdout, verify recovery, and interpret recurring evaluation results |
| Optional, without Ship | [Advanced without Ship](04-advanced/optimizer/lab.md) | 120 minutes: triage a Foundry Insights finding, run Agent Optimizer, test the candidate on a holdout and decide whether to promote it |

The folder numbers show the sequence for the full workshop. You can also
attend a single module: complete the common pre-work and that module's section.
Each lab's scenario explains what came before. Advanced continues your Ship
work. Without Ship, take Advanced without Ship instead.

**Optional Advanced without Ship:** [Advanced without Ship: Foundry Insights
and Agent Optimizer](04-advanced/optimizer/lab.md). In 120 minutes, triage a
real Foundry Insights cost finding on your own copy of the agent, let Agent
Optimizer find a cheaper model, test it on a holdout and decide whether to
promote it.
It does not require Ship or the Outlook scenario.

**Choose one Ship pipeline tool:** [GitHub Actions](02-ship/github-actions/README.md)
or [Azure Pipelines](02-ship/azure-pipelines/README.md). They are alternatives
within module 2, not two consecutive labs.

## Where is the agent built?

The instructor/admin prepares or reuses the Foundry environment and deploys
the help desk agent **before the workshop**. Participants do not create a
separate environment. In Ship, each participant's pipeline deploys their own
copy of the agent to the same project.
The [technical setup](../pre-work/technical-setup.md) links to
environment setup and agent deployment.

The unnumbered [`shared`](shared/) folder holds reusable code and files.
Its [help desk agent](shared/helpdesk-agent/README.md) supports the labs;
it is not a preliminary participant lab.

## Find the other workshop materials

The [folder map](../../README.md#folder-map) describes where each type of
material is stored. Use it to find the workshop one-pager, decks,
instructor guidance and implementation guidance.
Preparation stays in pre-work; the numbered labs explain what to do
during the selected activity.
