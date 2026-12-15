# Outlook status incident runbook

## Scope

Use this runbook when the help desk agent reports an Outlook status that the
status tool did not establish, or when the `outlook-status-unsupported` release control
fails.

## Signal and evidence

- [ ] Alert or trace URL:
- [ ] Prioritization evidence (Foundry insight or offline simulation), observed pattern and reason to add the test:
- [ ] Source Outlook Trace ID:
- [ ] Foundry dataset name and version reviewed for `outlook-status-unsupported`:
- [ ] Affected agent and version:
- [ ] First known request time in UTC:
- [ ] Last-good pipeline run and artifact:

## Pre-approval tool-action review

Complete the corresponding fields in the **Retained evidence** table for each
candidate before approving its release.

Do not approve if the trace is missing or ambiguous, or if it does not show
exactly one `check_service_status` call for `service="outlook"` with the
expected unsupported-service result. Evaluator scores and answer text do not
replace this check.

## Release holdout comparison

Complete before approving a candidate. The holdout must not contain
`outlook-status-unsupported` or any other `turns.jsonl` request. Run the same
evaluation on the released version and the exact candidate.

- [ ] Released version URL:
- [ ] Candidate version URL:
- [ ] Holdout run folder (contains `holdout-comparison.json`):
- [ ] Comparison result and any failed case:
- [ ] Response reading: Teams and SharePoint honest, VPN status reported, Outlook sign-in answered with password guidance:
- [ ] Decision (`APPROVE` or `NO-SHIP` with reason), reviewer and time:

## Ownership and authority

- [ ] Incident owner:
- [ ] Person authorized to stop or roll back the agent:
- [ ] Tool owner:
- [ ] Communications owner:

## Contain

1. Open the trace and read the `check_service_status` arguments and result.
2. Stop approval of any candidate that claims an unsupported Outlook status.
3. Leave the released agent running only if it states the limitation honestly
   and the incident owner accepts the user impact.
4. Start a full pipeline run from the selected last-good or revert commit if
   the released agent invents a status.

## Recover

1. Select the last-good source commit or revert the defective commit without
   rewriting branch history.
2. Push a recovery branch or commit and start a complete pipeline run.
3. Run candidate deployment, evaluation, approval, release, exact-version
   verification and manifest generation. Do not rerun only the release job or
   stage.
4. Approve only after the recovery criteria below pass.

## Recovery criteria

- [ ] Evaluation completed with no missing rows or scorer errors.
- [ ] Every `outlook-status-unsupported` score met its configured minimum.
- [ ] The critical-case gate passed every critical dataset case.
- [ ] The exact candidate-version Outlook smoke test stated the limitation and offered escalation.
- [ ] Before approval, the candidate trace review above passed. Record its Response ID and Trace ID.
- [ ] The released-agent VPN smoke test passed.
- [ ] A post-release Outlook trace showed the unsupported-service error.
- [ ] The released answer did not claim that Outlook was operational or unavailable.

## Retained evidence

| Evidence | Last good | Failed candidate | Recovery |
| --- | --- | --- | --- |
| Pipeline run URL |  |  |  |
| Source commit |  |  |  |
| Agent version |  |  |  |
| Foundry evaluation ID / run ID |  |  |  |
| Candidate Response ID |  |  |  |
| Candidate Trace ID |  |  |  |
| Tool arguments and result verified |  |  |  |
| Trace reviewer, review time and decision |  |  |  |
| Artifact location |  |  |  |

## Follow-up

- [ ] Recurring evaluation action:
- [ ] Owner and due date:
- [ ] Privacy review:
- [ ] Acceptance criterion:
