$ErrorActionPreference = 'Stop'
$AdvancedRoot = Split-Path -Parent $PSScriptRoot
$EvaluateRoot = Join-Path (Split-Path -Parent $AdvancedRoot) '01-evaluate'
$WorkshopRoot = Split-Path -Parent (Split-Path -Parent $AdvancedRoot)
$AgentOps = Join-Path $WorkshopRoot '.venv\Scripts\agentops.exe'
$Python = Join-Path $WorkshopRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $AgentOps) -or -not (Test-Path -LiteralPath $Python)) {
    throw 'Complete the CLI setup in participant pre-work before running the holdout.'
}
Remove-Item Env:AGENTOPS_AGENT -ErrorAction SilentlyContinue
$ShipRoot = Join-Path $HOME 'agentops-ship'
Set-Location $ShipRoot
$PipelineResult = (Read-Host 'Path to results.json from the evaluation artifact').Trim().Trim('"')
$ManifestPath = (Read-Host 'Path to your Ship release-manifest.json').Trim().Trim('"')
$Released = (Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json).released
$ReleasedVersion = [string]$Released.version
$CandidateAgent = [string](Get-Content -LiteralPath $PipelineResult -Raw | ConvertFrom-Json).target.raw
if ($CandidateAgent -notmatch '^(?<project>https://[^/]+/api/projects/[^/]+)/agents/(?<service>[^/]+)/versions/[0-9]+$') {
    throw 'The pipeline result does not name an exact candidate version.'
}
if ($Released.service -ne $Matches.service -or $ReleasedVersion -notmatch '^[0-9]+$') {
    throw 'The Ship manifest must identify a released version of the same agent.'
}
$env:AZURE_AI_FOUNDRY_PROJECT_ENDPOINT = $Matches.project
$env:AZURE_OPENAI_DEPLOYMENT = (Read-Host 'Scoring-model deployment').Trim()
if (-not $env:AZURE_OPENAI_DEPLOYMENT) { throw 'Enter the scoring-model deployment from the invitation.' }
$CurrentAgent = $CandidateAgent -replace '/versions/[^/]+$', "/versions/$ReleasedVersion"
if ($CurrentAgent -eq $CandidateAgent) { throw 'Released and candidate versions are the same. Check released.version in the Ship manifest.' }
$Run = Join-Path $ShipRoot ('.agentops\results\holdout-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $Run | Out-Null
Write-Host "Holdout run folder: $Run"
Copy-Item "$AdvancedRoot\assets\release-holdout.jsonl" "$Run\release-holdout.jsonl"
(Get-Content agentops.yaml) -replace '^dataset: .*', 'dataset: release-holdout.jsonl' | Set-Content "$Run\agentops.yaml"
Push-Location $Run
try {
    & $AgentOps eval run --config agentops.yaml --agent $CurrentAgent --output "$Run\current"
    if ($LASTEXITCODE -notin @(0,2)) { throw 'Released-version evaluation failed. Do not resubmit. Use the failure rule below.' }
    & $AgentOps eval run --config agentops.yaml --agent $CandidateAgent --output "$Run\candidate" --baseline "$Run\current\results.json"
    if ($LASTEXITCODE -notin @(0,2)) { throw 'Candidate evaluation failed. Do not resubmit. Use the failure rule below.' }
    & $Python "$AdvancedRoot\scripts\holdout-compare.py" --holdout release-holdout.jsonl `
      --regression-dataset "$ShipRoot\turns.jsonl" --current current\results.json `
      --candidate candidate\results.json --current-agent $CurrentAgent `
      --candidate-agent $CandidateAgent --output holdout-comparison.json
    $ComparisonExit = $LASTEXITCODE
} finally {
    Pop-Location
}
if ($ComparisonExit -ne 0) { throw 'Holdout comparison failed. Read the failure rules below before making a release decision.' }
