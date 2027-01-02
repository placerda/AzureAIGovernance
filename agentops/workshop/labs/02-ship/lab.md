# Ship workshop lab

![Check first. Then decide what ships. Review the checks and approvals that keep a release under control.](../../assets/banners/ship.png)

[Lab sequence](../README.md) | **Module 2 of 3**

## Lab definition

**Objective:** reject a flawed help desk agent, then evaluate and release a
corrected version without changing the production route before approval.

**Time:** allow 90 minutes with GitHub Actions or 120 minutes with Azure
Pipelines. Each cloud deployment and evaluation can take 10 to 20 minutes.
Azure Pipelines also requires participants to create and bind a pipeline.
Action 7 is a conditional recovery procedure and is not included in this
standard-path estimate unless a release fails.

**What you keep:** one canceled run, one released run, the evaluation evidence,
the approval record, the exact-version smoke-test log, and
`release-manifest.json`.

**Prerequisite:** complete [participant pre-work](../../pre-work/README.md#ship).
Keep the invitation's class repository URL and pipeline tool available. Your
alias is the part of your sign-in account before `@`.

**On this page**

1. [Understand the release identity contract](#1-understand-the-release-identity-contract)
2. [Clone the class repository](#2-clone-the-class-repository)
3. [Build the four-stage pipeline](#3-build-the-four-stage-pipeline)
4. [Run and reject the candidate](#4-run-and-reject-the-candidate)
5. [Fix and approve the release](#5-fix-and-approve-the-release)
6. [Retain the release evidence](#6-retain-the-release-evidence)
7. [Recover from a bad release](#7-recover-from-a-bad-release)

## 1. Understand the release identity contract

### Action 1: Identify what the pipeline can prove

- **Purpose:** Identify the native single-agent version-promotion contract.
- **Navigation:** Read the release contract below before opening the pipeline.
- **Result:** You can explain how one agent keeps production on the stable version while an exact candidate is tested.
- **If it fails:** Ask the instructor to compare the endpoint selector and service in `azure.yaml`. Do not continue with a second agent identity.
- **Save:** Keep the contract with your release evidence.
- **Time:** 4 minutes.

- `helpdesk-ALIAS` is your only agent identity. The pipeline saves the
  previous selector and keeps 100 percent of production traffic on its stable
  version while it deploys and evaluates the candidate.
- After approval, the smoke test invokes the exact candidate. Only a passing
  test lets the pipeline update the production selector. Then a request
  with no version pin tests the route users actually reach.
- `release-manifest.json` ties the released version to the evaluation, Git
  commit and previous selector for recovery.

Use the two findings from Evaluate: missing password article source and
misrouted VPN ticket. If attending Ship on its own, use those as the expected
defects. Your branch creates and evaluates a new candidate, not the
instructor's Evaluate version.

## 2. Clone the class repository

### Action 2: Create your isolated Ship branch

- **Purpose:** Work without changing another participant's pipeline or agents.
- **Navigation:** In PowerShell, run `cd <repository root>\agentops\workshop\labs\02-ship`, then run the block below. Replace `<repository root>` with the path of your `AzureAIGovernance` folder, for example `$HOME\AzureAIGovernance`.
- **Result:** Your clone is on `ship/<alias>`, its origin matches the invitation, and `azure.yaml` names one agent.
- **If it fails:** Read the first Git error. Ask the instructor to check repository access before you retry.
- **Save:** Keep `$HOME\agentops-ship` and the branch name.
- **Time:** 6 minutes.

Run **one** command for the pipeline tool in your invitation. It clones the
class repository, opens your branch and installs its pipeline template. It
does not deploy.

```powershell
. .\scripts\Initialize-Ship.ps1 GitHubActions
```

For Azure Pipelines, use this command instead.

```powershell
. .\scripts\Initialize-Ship.ps1 AzurePipelines
```

Keep the window open. The output shows `helpdesk-<your alias>` and the YAML
file to inspect next.

## 3. Build the four-stage pipeline

### Action 3: Create and inspect the release pipeline

- **Purpose:** Make every release control visible before the first cloud run.
- **Navigation:** Open the YAML printed in Action 2. Use the
  [GitHub Actions](github-actions/README.md) or
  [Azure Pipelines](azure-pipelines/README.md) guide for the portal steps.
- **Result:** The file contains the four named stages, the pinned extension, the exact-version smoke test and the release manifest.
- **If it fails:** Stop if an alias, stage or artifact is missing. Compare the
  file against the linked template.
- **Save:** Keep the YAML on your branch.
- **Time:** 15 minutes.

Find **Deploy candidate**, **Evaluate candidate**, **Approve and promote**,
and **Verify and record release**. Locate the two smoke tests on either
side of promotion and the manifest step after the second test.

## 4. Run and reject the candidate

### Action 4: Prove that the first candidate must not ship

- **Purpose:** Use evaluation and trace evidence to stop a known VPN regression.
- **Navigation:** Push your branch, then open the run for this commit.
- **Result:** The evaluation identifies `Software Support`, you cancel the run, and no release is created.
- **If it fails:** Stop at the first failed task. Do not approve a run that lacks its report, exact candidate version or trace.
- **Save:** Download and extract `agentops-dev-results` from the run summary.
  Retain the canceled run URL.
- **Time:** 15 minutes active, plus 10 to 20 minutes cloud wait.

Stage and commit only the workshop configuration. Push after the commit succeeds.

```powershell
git add azure.yaml agentops.yaml $Pipeline
git commit -m "Add Ship pipeline for $Alias"
```

This publishes the branch. GitHub Actions starts on push. For Azure Pipelines,
bind the YAML and select **Run** once using its guide.

```powershell
git push -u origin "ship/$Alias"
```

1. Record the stable and candidate versions from **Deploy candidate**.
2. Download `agentops-dev-results` using your pipeline guide. From
   `cloud_evaluation.json`, open `report_url` and find the exact `vpn-ticket`
   trace. Read `queue` on the `execute_tool create_ticket` span.
3. If it says `Software Support`, cancel the run while it waits at
   **Approve and promote**, and record that reason. Only the instructor can
   approve, so canceling is how you reject. If evaluation already failed,
   leave the run blocked and retain its evidence. In either case,
   **Verify and record release** must not start.

## 5. Fix and approve the release

### Action 5: Release the corrected source revision

- **Purpose:** Show that approval follows fresh evidence for the corrected commit.
- **Navigation:** Wait for the first run to finish, then correct the source.
- **Result:** Evaluation passes, approval is recorded, the exact candidate
  smoke test passes before promotion, and an unpinned request through the
  production route returns the expected tool evidence.
- **If it fails:** Do not send the run for approval. Fix the failed control and start a complete new run.
- **Save:** Keep the released run URL, evaluation artifact and smoke-test log.
- **Time:** 15 minutes active, plus 10 to 20 minutes cloud wait.

In `azure.yaml`, change `HELPDESK_VARIANT: candidate` to `HELPDESK_VARIANT: baseline`.
This restores both the password article source and VPN routing. Review the
change and commit only that file.

```powershell
git diff -- azure.yaml
git add azure.yaml
git commit -m "Restore the reviewed help desk behavior"
```

After the commit succeeds, run `git push`. Open the new run, not the canceled one.

1. Read the exact candidate's evaluation report. Check the critical cases and
   confirm `source: KB-PASSWORD-v1` in the `password-basic` trace and
   `queue: Network Support` in the `vpn-ticket` trace.
2. When the corrected commit and evidence match, send the run link to the
   instructor in the class chat. The instructor approves it.
3. In the promote and verify logs, look for `Smoke test passed`. Both tests
   require the structured `create_ticket` result for `SIM-VPN-001` in
   `Network Support`. Answer text alone is not proof. A failed verification
   stops the manifest from being published.

## 6. Retain the release evidence

### Action 6: Validate the release manifest

- **Purpose:** Make the evaluated and released identities, source and approval auditable.
- **Navigation:** Open the successful run summary. Use the exact GitHub Actions
  or Azure Pipelines path in step 1 to download and extract
  `ship-release-manifest`. Then open `release-manifest.json` and perform the
  checks below.
- **Result:** The manifest matches both pipeline versions, the branch commit and the exact-version smoke test.
- **If it fails:** Mark the release evidence incomplete. Keep the run and ask the instructor before using it in Observe and Operate.
- **Save:** Keep the manifest with both run URLs.
- **Time:** 6 minutes.

1. Download `ship-release-manifest` using your pipeline guide. Open
   `release-manifest.json`.
2. Match `evaluated.version` and `released.version` to the candidate from
   stage 1 and the smoke log. Match `promotion.previous_selector` to the
   saved selector and `provenance.git_commit` to the successful run's commit.
3. Keep the canceled and released run URLs with the manifest. In Observe
   you will use `released.service` and `released.version`.

## 7. Recover from a bad release

### Action 7: Restore through the full release chain

- **Purpose:** Recover without bypassing evaluation, approval or exact-version verification.
- **Navigation:** Restrict the affected endpoint when authorized, retain the failed evidence, run the revert block, then repeat all four stages.
- **Result:** A new commit passes evaluation, approval, smoke testing and manifest generation before endpoint access is restored.
- **If it fails:** Keep access restricted and escalate to the instructor or environment owner. Do not rerun only the release stage.
- **Save:** Keep the failed and recovered manifests, runs and commits.
- **Time:** 10 minutes active, plus one complete pipeline run.

If verification fails, stop approval and retain the failed run. Ask the
instructor or environment owner to restrict the endpoint and restore the
previous selector if immediate rollback is authorized.

Use `git revert <bad-commit>` and review the new commit before pushing.
Repeat the full pipeline. Restore endpoint access only after verification
passes and you have the new manifest. Do not rerun only the release stage.

The released agent and its retained evidence are the starting point for
[Observe and Operate](../03-observe-operate/lab.md).
