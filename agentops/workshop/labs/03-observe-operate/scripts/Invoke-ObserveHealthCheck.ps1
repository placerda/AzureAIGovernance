$AgentOps = Join-Path (Split-Path -Parent (Split-Path -Parent $PWD.Path)) '.venv\Scripts\agentops.exe'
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
