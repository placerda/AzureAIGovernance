$ErrorActionPreference = 'Stop'
$AdvancedRoot = Split-Path -Parent $PSScriptRoot
$ShipRoot = Join-Path $HOME 'agentops-ship'
if (-not (Test-Path (Join-Path $ShipRoot '.git'))) { throw "Ship clone not found at $ShipRoot" }
Set-Location $ShipRoot
if ((git branch --show-current) -notlike 'ship/*') { throw 'Open your ship/<alias> branch before continuing.' }
git pull --ff-only
if ($LASTEXITCODE -ne 0) { throw 'Cannot refresh the Ship branch.' }
New-Item -ItemType Directory -Force scripts, tests, runbooks, evidence | Out-Null
Copy-Item "$AdvancedRoot\assets\outlook-status.jsonl" evidence\outlook-status.jsonl
Copy-Item "$AdvancedRoot\assets\outlook-status-runbook.md" runbooks\outlook-status-incident.md
Copy-Item "$AdvancedRoot\scripts\critical-case-gate.py" scripts\critical-case-gate.py
Copy-Item "$AdvancedRoot\scripts\evidence-manifest.py" scripts\evidence-manifest.py
Copy-Item "$AdvancedRoot\scripts\smoke-outlook-status.sh" scripts\smoke-outlook-status.sh
Copy-Item "$AdvancedRoot\scripts\check-outlook-response.py" scripts\check-outlook-response.py
Copy-Item "$AdvancedRoot\scripts\run-release-controls.sh" scripts\run-release-controls.sh
Copy-Item "$AdvancedRoot\tests\test_advanced_controls.py" tests\test_advanced_controls.py
py -3.11 tests\test_advanced_controls.py -v
if ($LASTEXITCODE -ne 0) { throw 'Local release-control tests failed.' }
