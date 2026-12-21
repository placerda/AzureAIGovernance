<#
.SYNOPSIS
Opens the AgentOps workshop course folder for the instructor.

.DESCRIPTION
Run this script with a leading dot (dot-sourcing) so that the variables it sets
stay available in your PowerShell window:

    . "$RepoRoot\agentops\workshop\pre-work\Open-InstructorWorkspace.ps1"

The script:
  1. Finds the root of the course clone from its own location.
  2. Checks that the files the setup steps need are present, and stops with a
     clear message if the clone is incomplete.
  3. Creates the local work folder (labs\01-evaluate\.local), where you save the
     agent version references. Git ignores this folder.
  4. Moves PowerShell to the repository root and prints both paths.

It does not install anything, sign in to Azure or create Azure resources.

Variables it sets in your window:
  $RepoRoot      Root of the course clone.
  $EvaluateRoot  Evaluate lab folder, used to install the AgentOps CLI.
  $LocalRoot     Local work folder for files you create during setup.

.OUTPUTS
A short summary, for example:
    Workspace ready. All course files were found.
      Repository: C:\courses\agentops
      Local work: C:\courses\agentops\agentops\workshop\labs\01-evaluate\.local
    Variables set in this window: $RepoRoot, $EvaluateRoot, $LocalRoot
    Keep this window open. Next: B. Install the deployment tools.
#>

# The script lives in agentops\workshop\pre-work, three levels below the clone root.
$RepoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..') -ErrorAction Stop).Path
$EvaluateRoot = Join-Path $RepoRoot 'agentops\workshop\labs\01-evaluate'
$LocalRoot = Join-Path $EvaluateRoot '.local'

# Files used by the next setup steps, relative to the Evaluate lab folder:
# the CLI packages, the evaluation config and requests, the agent code and the
# Foundry environment guide.
foreach ($File in @(
    'requirements.txt', 'assets\agentops.yaml', 'assets\turns.jsonl',
    '..\shared\helpdesk-agent\main.py', '..\..\pre-work\foundry-environment.md'
)) {
    if (-not (Test-Path -LiteralPath (Join-Path $EvaluateRoot $File) -PathType Leaf -ErrorAction Stop)) {
        throw "Course file missing: $File. Check that you have the complete repository before continuing."
    }
}

# Safe to run again: -Force keeps an existing folder and its contents.
New-Item -ItemType Directory -Force -Path $LocalRoot -ErrorAction Stop | Out-Null
Set-Location -LiteralPath $RepoRoot -ErrorAction Stop
Write-Host ''
Write-Host 'Workspace ready. All course files were found.' -ForegroundColor Green
Write-Host "  Repository: $RepoRoot"
Write-Host "  Local work: $LocalRoot"
Write-Host 'Variables set in this window: $RepoRoot, $EvaluateRoot, $LocalRoot'
Write-Host 'Keep this window open. Next: B. Install the deployment tools.' -ForegroundColor Cyan