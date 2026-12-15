$ErrorActionPreference = 'Stop'
$Case = Get-Content evidence\outlook-status.jsonl -Raw | ConvertFrom-Json
$Request = Read-Host 'Paste the Outlook user request from the Foundry dataset row'
if ($Request -cne $Case.input) { throw 'Request does not match the reviewed Outlook case. Check the source trace and dataset row.' }
$Case.input = $Request
$Existing = Get-Content turns.jsonl | ForEach-Object { $_ | ConvertFrom-Json }
if ($Existing.id -contains $Case.id) { throw "Case '$($Case.id)' already exists." }
Add-Content -Path turns.jsonl -Value ($Case | ConvertTo-Json -Compress)
Get-Content turns.jsonl -Tail 1
notepad runbooks\outlook-status-incident.md
