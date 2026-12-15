param([Parameter(Mandatory)][ValidateSet('GitHubActions', 'AzurePipelines')][string]$PipelineTool)

$ErrorActionPreference = 'Stop'
$ShipLabRoot = Split-Path -Parent $PSScriptRoot
$ClassRepo = (Read-Host 'Class repository URL').Trim()
if (-not $ClassRepo) { throw 'Enter the class repository URL from the invitation.' }
$Alias = ((Read-Host 'Your alias').Trim().ToLower() -replace '[^a-z0-9]+', '-').Trim('-')
if (-not $Alias) { throw 'Enter the part of your sign-in account before @.' }
$Clone = Join-Path $HOME 'agentops-ship'
if (-not (Test-Path $Clone)) {
    git clone $ClassRepo $Clone
    if ($LASTEXITCODE -ne 0) { throw 'Clone failed. Ask the instructor to check your repository access.' }
}
Set-Location $Clone
$ExpectedRemote = ($ClassRepo.TrimEnd('/') -replace '\.git$','')
$ActualRemote = [string](git remote get-url origin)
$ActualRemote = ($ActualRemote.Trim().TrimEnd('/') -replace '\.git$','')
if ($LASTEXITCODE -ne 0 -or $ActualRemote -ne $ExpectedRemote) {
  throw "Existing clone origin '$ActualRemote' does not match '$ExpectedRemote'. Move or remove $Clone, then clone again."
}
$Branch = "ship/$Alias"
if ((git branch --list $Branch) -or (git branch -r --list "origin/$Branch")) { git switch $Branch }
else { git switch -c $Branch }
if ($LASTEXITCODE -ne 0) { throw 'Branch creation failed. Read the Git error before you retry.' }
'azure.yaml','agentops.yaml' | ForEach-Object {
  $Config = Get-Content -LiteralPath $_ -Raw
  if ($Config.Contains('ALIAS')) {
    $Config.Replace('ALIAS', $Alias) | Set-Content -LiteralPath $_ -Encoding ascii -NoNewline
  }
}
Select-String -Path azure.yaml -Pattern 'name: helpdesk'

if ($PipelineTool -eq 'GitHubActions') {
    $Template = Join-Path $ShipLabRoot 'github-actions\ship.yml'
    $Pipeline = '.github\workflows\agentops-deploy-dev.yml'
} else {
    $Template = Join-Path $ShipLabRoot 'azure-pipelines\ship.yml'
    $Pipeline = ".azuredevops\pipelines\ship-$Alias.yml"
}
if (-not (Test-Path -LiteralPath $Pipeline)) {
    New-Item -ItemType Directory -Force (Split-Path -Parent $Pipeline) | Out-Null
    $Yaml = (Get-Content -LiteralPath $Template -Raw).Replace('ALIAS', $Alias)
    $Yaml.Replace("`r`n", "`n") | Set-Content -LiteralPath $Pipeline -Encoding ascii -NoNewline
} else {
    Write-Host "Keeping the existing $Pipeline. Review it before pushing."
}
Write-Host "Pipeline: $Pipeline"
