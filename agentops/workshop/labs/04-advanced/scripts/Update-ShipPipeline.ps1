$ErrorActionPreference = 'Stop'
$ShipRoot = Join-Path $HOME 'agentops-ship'
$Assets = Join-Path (Split-Path -Parent $PSScriptRoot) 'assets'
$Branch = git -C $ShipRoot branch --show-current
if ($LASTEXITCODE -ne 0 -or $Branch -notmatch '^ship/([a-z0-9-]+)$') {
    throw 'Open your Ship branch before adding the Advanced controls.'
}
$Alias = $Matches[1]

$GitHub = Test-Path -LiteralPath (Join-Path $ShipRoot '.github\workflows\agentops-deploy-dev.yml')
$Azure = Test-Path -LiteralPath (Join-Path $ShipRoot ".azuredevops\pipelines\ship-$Alias.yml")
if ($GitHub -eq $Azure) {
    throw 'Expected exactly one pipeline from the Ship lab in your clone.'
}
$Name = if ($GitHub) { 'github-actions.patch' } else { 'azure-pipelines.patch' }
$Patch = (Get-Content -LiteralPath (Join-Path $Assets $Name) -Raw).Replace('ALIAS', $Alias)
$Patch | git -C $ShipRoot apply --check --ignore-space-change -
if ($LASTEXITCODE -ne 0) {
    throw "The Ship pipeline differs from the lab template. No changes were made. Ask the instructor to review $Name with you."
}
$Patch | git -C $ShipRoot apply --ignore-space-change -
if ($LASTEXITCODE -ne 0) { throw 'Could not add the Advanced release controls.' }
git -C $ShipRoot diff --stat
