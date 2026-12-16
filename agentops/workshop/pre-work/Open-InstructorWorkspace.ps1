$RepoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..') -ErrorAction Stop).Path
$EvaluateRoot = Join-Path $RepoRoot 'agentops\workshop\labs\01-evaluate'
$LocalRoot = Join-Path $EvaluateRoot '.local'

foreach ($File in @(
    'requirements.txt', 'assets\agentops.yaml', 'assets\turns.jsonl',
    '..\shared\helpdesk-agent\main.py', '..\..\pre-work\foundry-environment.md'
)) {
    if (-not (Test-Path -LiteralPath (Join-Path $EvaluateRoot $File) -PathType Leaf -ErrorAction Stop)) {
        throw "Course file missing: $File. Check that you have the complete repository before continuing."
    }
}

New-Item -ItemType Directory -Force -Path $LocalRoot -ErrorAction Stop | Out-Null
Set-Location -LiteralPath $RepoRoot -ErrorAction Stop
"Repository: $RepoRoot"
"Local work: $LocalRoot"
