param([Parameter(Mandatory)][ValidateSet('baseline', 'candidate')][string]$RunVersion)

if (-not $AgentOps -or -not $Workspace) {
    throw 'Run Initialize-Evaluate.ps1 in this PowerShell window first.'
}

if ($RunVersion -eq 'baseline') {
    $RunsRoot = Join-Path $LocalRoot ('runs\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    $BaselineRun = Join-Path $RunsRoot 'baseline'
    $CandidateRun = Join-Path $RunsRoot 'candidate'
    New-Item -ItemType Directory -Path $RunsRoot | Out-Null
    Copy-Item (Join-Path $Workspace 'targets.txt') $RunsRoot
    Copy-Item (Join-Path $EvaluateRoot 'assets\decision-record.md') (Join-Path $RunsRoot 'decision.md')
    Set-Location $Workspace
    Start-Transcript -Path (Join-Path $RunsRoot 'baseline-terminal.txt') | Out-Null
    try {
        & $AgentOps eval run --config agentops.yaml --agent $BaselineAgent --output $BaselineRun
        $baselineExit = $LASTEXITCODE
    } finally {
        Stop-Transcript | Out-Null
    }
    if ($baselineExit -notin @(0,2)) { throw 'Baseline execution failed. Use the recovery rule; do not resubmit.' }
    $BaselineRun
} else {
    if (-not $BaselineRun -or -not (Test-Path -LiteralPath (Join-Path $BaselineRun 'results.json'))) {
        throw 'Baseline results are missing. Complete the baseline or use the recovery rule before submitting the candidate.'
    }
    $BaselineResultPath = Join-Path $BaselineRun 'results.json'
    $BaselineResult = Get-Content -LiteralPath $BaselineResultPath -Raw | ConvertFrom-Json
    if ($BaselineResult.target.raw -ne $BaselineAgent) { throw 'Baseline result target does not match the saved baseline.' }
    Set-Location $Workspace
    Start-Transcript -Path (Join-Path $RunsRoot 'candidate-terminal.txt') | Out-Null
    try {
        & $AgentOps eval run --config agentops.yaml --agent $CandidateAgent --output $CandidateRun `
          --baseline $BaselineResultPath
        $candidateExit = $LASTEXITCODE
    } finally {
        Stop-Transcript | Out-Null
    }
    if ($candidateExit -notin @(0,2)) { throw 'Candidate execution failed. Use the recovery rule; do not resubmit.' }
    $CandidateRun

    $CandidateResult = Get-Content (Join-Path $CandidateRun 'results.json') -Raw | ConvertFrom-Json
    $TargetProof = @(
        "baseline_expected=$BaselineAgent",
        "baseline_actual=$($BaselineResult.target.raw)",
        "candidate_expected=$CandidateAgent",
        "candidate_actual=$($CandidateResult.target.raw)"
    )
    $TargetProof | Set-Content (Join-Path $RunsRoot 'target-proof.txt')
    $TargetProof
    Write-Host "Run evidence folder: $RunsRoot"
    if ($CandidateResult.target.raw -ne $CandidateAgent) { throw 'Candidate result target does not match the saved candidate.' }
}
