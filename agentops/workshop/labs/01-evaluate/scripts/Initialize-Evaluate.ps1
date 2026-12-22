$ErrorActionPreference = 'Stop'
$EvaluateRoot = (Get-Location).Path
$LocalRoot = Join-Path $EvaluateRoot '.local'
$Workspace = Join-Path $LocalRoot 'workspace'
$WorkshopRoot = Split-Path -Parent (Split-Path -Parent $EvaluateRoot)
$AgentOps = Join-Path $WorkshopRoot '.venv\Scripts\agentops.exe'
$Python = Join-Path $WorkshopRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $AgentOps) -or -not (Test-Path -LiteralPath $Python)) {
    throw 'Complete the CLI setup in participant pre-work before continuing.'
}
$ProjectEndpoint = (Read-Host 'Project endpoint').Trim()
$BaselineAgent = (Read-Host 'Baseline agent').Trim()
$CandidateAgent = (Read-Host 'Candidate agent').Trim()
$ScoringModel = (Read-Host 'Scoring-model deployment').Trim()
'AGENTOPS_AGENT','AZURE_AI_FOUNDRY_PROJECT_ENDPOINT','AZURE_OPENAI_DEPLOYMENT','AZURE_AI_MODEL_DEPLOYMENT_NAME' |
    ForEach-Object { Remove-Item "Env:$_" -ErrorAction SilentlyContinue }
& $Python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Evaluation dependencies conflict. Stop and ask the instructor to repair the prepared environment.' }
$CliVersion = & $AgentOps --version
if ($LASTEXITCODE -ne 0 -or $CliVersion -ne 'agentops 0.15.0') {
    throw "Expected AgentOps Accelerator 0.15.0, found '$CliVersion'. Ask the instructor to repair the prepared environment."
}
$CliVersion

$VersionPattern = '^(?<project>https://[^/]+/api/projects/[^/]+)/agents/(?<agent>[^/]+)/versions/[0-9]+$'
$baselineMatch = [regex]::Match($BaselineAgent, $VersionPattern)
$candidateMatch = [regex]::Match($CandidateAgent, $VersionPattern)
if (-not $baselineMatch.Success) { throw 'Baseline agent is not an exact /agents/NAME/versions/NUMBER URL.' }
if (-not $candidateMatch.Success) { throw 'Candidate agent is not an exact /agents/NAME/versions/NUMBER URL.' }
if ($baselineMatch.Groups['project'].Value -ne $ProjectEndpoint) { throw 'Baseline agent is outside the assigned project.' }
if ($candidateMatch.Groups['project'].Value -ne $ProjectEndpoint) { throw 'Candidate agent is outside the assigned project.' }
if ($baselineMatch.Groups['agent'].Value -ne $candidateMatch.Groups['agent'].Value) { throw 'Baseline and candidate must be versions of the same agent.' }
if ($BaselineAgent -eq $CandidateAgent) { throw 'Baseline and candidate must be different version URLs.' }
if (-not $ScoringModel) { throw 'Enter the scoring-model deployment from the invitation.' }

if (-not (Test-Path $Workspace)) {
    New-Item -ItemType Directory -Force $Workspace | Out-Null
    Copy-Item (Join-Path $EvaluateRoot 'assets\turns.jsonl') $Workspace
    & $AgentOps init --dir $Workspace --no-prompt `
      --project-endpoint $ProjectEndpoint --agent $CandidateAgent --dataset turns.jsonl
    if ($LASTEXITCODE -ne 0) { throw 'Workspace creation failed. Check the invitation values, then ask the instructor.' }
    (Get-Content (Join-Path $EvaluateRoot 'assets\agentops.yaml')) -replace '^agent: .*', "agent: $CandidateAgent" |
        Set-Content (Join-Path $Workspace 'agentops.yaml')
    New-Item -ItemType Directory -Force (Join-Path $Workspace '.agentops') | Out-Null
    Set-Content (Join-Path $Workspace '.agentops\.env') @(
        "AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=$ProjectEndpoint",
        "AZURE_OPENAI_DEPLOYMENT=$ScoringModel"
    )
}
Set-Location $Workspace
& $AgentOps init show
if ($LASTEXITCODE -ne 0) { throw 'Cannot read the workspace settings. Ask the instructor.' }
Select-String -Path '.agentops\.env' -Pattern '^AZURE_OPENAI_DEPLOYMENT='

$ConfiguredCandidate = ((Select-String -Path 'agentops.yaml' -Pattern '^agent: ').Line -replace '^agent: ', '').Trim()
$SavedProject = ((Select-String -Path '.agentops\.env' -Pattern '^AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=').Line -split '=', 2)[1].Trim()
$SavedScoringModel = ((Select-String -Path '.agentops\.env' -Pattern '^AZURE_OPENAI_DEPLOYMENT=').Line -split '=', 2)[1].Trim()
if ($ConfiguredCandidate -ne $CandidateAgent) { throw 'Workspace candidate differs from the invitation. Delete the workspace and recreate it.' }
if ($SavedProject -ne $ProjectEndpoint) { throw 'Workspace project differs from the invitation. Delete the workspace and recreate it.' }
if ($SavedScoringModel -ne $ScoringModel) { throw 'Workspace scoring model differs from the invitation. Delete the workspace and recreate it.' }
$TargetRecord = Join-Path $Workspace 'targets.txt'
Set-Content $TargetRecord @(
    "project=$ProjectEndpoint",
    "baseline=$BaselineAgent",
    "candidate=$CandidateAgent",
    "scoring_model=$ScoringModel"
)
& $AgentOps eval analyze --dir . --format json
if ($LASTEXITCODE -ne 0) { throw 'Local configuration analysis failed. Stop before submitting an evaluation.' }
Get-Content $TargetRecord
