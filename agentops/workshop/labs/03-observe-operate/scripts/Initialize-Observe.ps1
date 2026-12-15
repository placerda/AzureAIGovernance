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
