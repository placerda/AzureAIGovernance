# Decide whether to promote an Optimizer candidate

**Optional Advanced extension (20 minutes)**

Practice separating a recommendation from a release decision. A fictional
service desk needs to route requests marked `URGENT` or `ROUTINE`. Its
instructions miss one kind of active outage. You will replay the baseline
and a proposed instruction change and record whether the change earns promotion.

**Learning artifact:** A before-and-after instruction diff, two per-case score
files, and your release decision. Complete
[Optimizer practice (optional)](../../../pre-work/README.md#optimizer-practice-optional)
before starting.

**Tool roles:** Microsoft Foundry Agent Optimizer proposes and measures
candidates in the real workflow. PowerShell replays one authored example
locally so you can score it yourself. This is a simulation, not a Foundry run
or a model prediction. The labels are text only. No tool, account, or service
is contacted, and nothing is promoted.

## 1. Set the release rule and measure the baseline

The policy says `URGENT` means a service is unavailable now. Planned changes
and how-to questions are `ROUTINE`. For this exercise, allow promotion only if
the candidate improves on the held-out cases, regresses on none, and correctly
routes every held-out outage. Missing evidence means keep the baseline.

1. Open the `optimizer` lab folder in File Explorer. Enter `powershell` in
   the address bar and press Enter.
2. Open [tuning.csv](tuning.csv). The `Tag` is the synthetic record's
   category. The `Expected` column is the service desk's policy answer,
   not an agent reply. Leave [holdout.csv](holdout.csv) unopened until Step 3.
3. Run this block to capture baseline replies in the same shell you will
   use for the rest of the exercise. The simulator maps instruction rules to
   tag lists and does not interpret the request text.

```powershell
$tuning = @(Import-Csv -LiteralPath .\tuning.csv -ErrorAction Stop)
$baselineTags = @('outage')
function Get-ReplayReply($case, [string[]]$urgentTags) {
    if ($case.Tag -in $urgentTags) { 'URGENT' } else { 'ROUTINE' }
}
$tuning | ForEach-Object {
    [pscustomobject]@{
        Case = $_.Case
        Expected = $_.Expected
        Baseline = Get-ReplayReply $_ $baselineTags
    }
} | Format-Table
```

Find the case where the baseline returns `ROUTINE` for a service that is
unavailable. In the fixture, that record has the tag `access`, not `outage`.

## 2. Review the diff and score the candidate on the tuning cases

Foundry's optimizer evaluates the baseline and candidates on the same
optimization dataset. For this replay, use the following authored candidate
as the optimizer's proposal. No model generated or scored this example.

Record this diff as the candidate under review. Only the routing rule changes.

```diff
- Return URGENT only for records tagged outage. Return ROUTINE otherwise.
+ Return URGENT for records tagged outage or access. Return ROUTINE otherwise.
```

Run this block to score both instruction versions with the same exact-label
rule and keep the tuning evidence.

```powershell
$candidateTags = @('outage', 'access')
$evidence = Join-Path ([System.IO.Path]::GetTempPath()) ('agentops-optimizer-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $evidence -ErrorAction Stop | Out-Null

function Compare-Replay($cases) {
    foreach ($case in $cases) {
        $before = Get-ReplayReply $case $baselineTags
        $after = Get-ReplayReply $case $candidateTags
        [pscustomobject]@{
            Case = $case.Case
            Expected = $case.Expected
            Baseline = $before
            Candidate = $after
            BaselinePass = $before -ceq $case.Expected
            CandidatePass = $after -ceq $case.Expected
        }
    }
}

$tuningScores = @(Compare-Replay $tuning)
$tuningScores | Export-Csv -LiteralPath (Join-Path $evidence 'tuning-scores.csv') -NoTypeInformation -ErrorAction Stop
$tuningScores | Format-Table
$evidence
```

Count the `True` values for each version. The candidate should improve on the
tuning cases. Scan the diff again: it routes **every** `access` record as
`URGENT`. Freeze that candidate and the scoring rule before opening the
held-out data.

## 3. Score both versions on new cases and decide

1. Open [holdout.csv](holdout.csv). These are different cases that were not
   used to write or rank the candidate. Do not tune on them.
2. Run this block to apply the same scoring rule to both versions and save the
   independent evidence.

```powershell
$holdout = @(Import-Csv -LiteralPath .\holdout.csv -ErrorAction Stop)
$holdoutScores = @(Compare-Replay $holdout)
$holdoutScores | Export-Csv -LiteralPath (Join-Path $evidence 'holdout-scores.csv') -NoTypeInformation -ErrorAction Stop
$holdoutScores | Format-Table
$evidence
```

3. Compare the `True` counts, then inspect all four rows in each score file.
   Any row where `BaselinePass` is `True` and `CandidatePass` is `False` is
   a regression. For every `URGENT` row, the candidate must also return `URGENT`.
4. Record **Promote candidate** or **Keep baseline** using the release rule
   from Step 1. Save your decision in a note with the diff, both pass counts
   for each dataset, and the case that determines your decision. Copy both
   score files from the displayed temporary folder to where you keep your
   lab evidence. If a case or file is missing, stop and record the gap rather
   than treating it as a pass.

**Illustrative decision note format (fill in your own results):**
`Keep baseline | Tuning: __/__ to __/__ | Holdout: __/__ to __/__ |
Deciding case: __ because __ | Next test: __`.

If you keep the baseline, propose a narrower instruction and name a fresh
case that would test it. Do not rescore a revised candidate on this holdout
and call that independent evidence. In either case, end with the decision,
not an actual promotion.

## How this maps to Microsoft Foundry

- **Prompt agents:** The
  [prompt agent optimization wizard](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)
  supports prompt agents **without** the Microsoft Copilot harness. You select
  a baseline version, dataset, and evaluators, inspect the results and
  instruction changes, and can explicitly promote a candidate to a new version.
  Function-calling tool descriptions can be optimized, but the wizard does
  not evaluate those client-side tool executions.
- **Hosted agents:** The
  [hosted agent optimization workflow](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)
  needs code that loads an optimizer-ready configuration. A team reviews a
  selected candidate in its local source before redeploying. This exercise
  does not model tool execution or a hosted deployment. The separate
  [skill optimization from traces](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#skill-optimization-preview)
  workflow is in preview and is not needed here.
- **Evidence and approval:** An
  [optimizer score](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview#understand-optimization-results)
  summarizes performance on the optimization dataset. Run an
  [independent evaluation](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent#step-7-verify-with-an-independent-evaluation)
  with separate cases for release evidence and review important failures
  individually. An optimizer recommendation is not approval. Instructions
  cannot repair a broken connector, permission, or service.
