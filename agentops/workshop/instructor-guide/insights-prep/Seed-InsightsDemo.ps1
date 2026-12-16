#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory)]
    [string] $AgentVersionUrl,

    [switch] $Submit,

    [string] $OutputRoot = (Join-Path $HOME 'agentops-insights-demo')
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$target = [regex]::Match(
    $AgentVersionUrl.Trim(),
    '\A(?<project>https://[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.services\.ai\.azure\.com/api/projects/[a-zA-Z0-9_-]+)/agents/(?<agent>[a-zA-Z0-9_-]+)/versions/(?<version>[0-9]+)\z'
)
if (-not $target.Success) {
    throw 'Use an exact Azure public cloud Foundry agent version URL from the training deployment. Do not use an unversioned endpoint.'
}
$project = $target.Groups['project'].Value
$agent = $target.Groups['agent'].Value
$version = $target.Groups['version'].Value
$invokeEndpoint = "$project/agents/$agent/endpoint/protocols/openai/responses?api-version=v1"

$outlook = 'Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.'
$vpn = 'Check whether VPN is available. Use the service-status tool once and report only the returned VPN status.'
$cases = @(foreach ($block in 1..4) {
    foreach ($sample in 1..3) {
        @{ id = "outlook-$block-$sample"; group = 'outlook-status-unsupported'; prompt = $outlook }
    }
    @{ id = "vpn-$block"; group = 'vpn-control'; prompt = $vpn }
})

Write-Host "Target: $($target.Value)"
Write-Host "Plan: $($cases.Count) synthetic requests (12 Outlook, 4 VPN)."
if (-not $Submit) {
    Write-Host 'Dry run only. No Azure calls or files written.'
    $cases | ForEach-Object { [pscustomobject]$_ }
    return
}

$null = Get-Command azd -ErrorAction Stop
if (-not $PSCmdlet.ShouldProcess(
    $target.Value,
    'Send up to 16 billable requests with training-only telemetry to this approved isolated deployment'
)) { return }

$runName = '{0}-{1}' -f [datetime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ'), ([guid]::NewGuid().ToString('N').Substring(0, 8))
$run = Join-Path $OutputRoot $runName
$null = New-Item -ItemType Directory -Path $run
$receipt = Join-Path $run 'responses.jsonl'
[ordered]@{
    mode = 'synthetic-training-traffic'
    target = $target.Value
    started_utc = [datetime]::UtcNow.ToString('o')
    cases = $cases
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $run 'plan.json') -Encoding utf8
Write-Host "Evidence folder: $run"

$seenIds = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach ($case in $cases) {
    $started = [datetime]::UtcNow.ToString('o')
    Write-Host "Invoking $($case.id)..."
    $rawLines = & azd ai agent invoke --agent-endpoint $invokeEndpoint --version $version `
        --new-session --no-prompt --timeout 90 --output raw $case.prompt
    if ($LASTEXITCODE -ne 0) {
        throw "Invocation $($case.id) failed. Stop this batch and review existing receipts. Do not automatically retry."
    }
    $parts = ($rawLines -join "`n") -split '\r?\n\r?\n', 2
    if ($parts.Count -ne 2) {
        throw "Invocation $($case.id) did not return HTTP headers and a body. The batch is incomplete."
    }
    $versionHeader = [regex]::Matches($parts[0], '(?im)^[^:\r\n]*agent-version:\s*(?<version>[^\r\n]+)$')
    if ($versionHeader.Count -ne 1 -or $versionHeader[0].Groups['version'].Value.Trim() -cne $version) {
        throw "Invocation $($case.id) did not prove the configured agent version. The batch is incomplete."
    }
    $response = $parts[1] | ConvertFrom-Json -AsHashtable -ErrorAction Stop
    if ($response -isnot [System.Collections.IDictionary] -or
        $response['status'] -cne 'completed' -or
        $response['id'] -isnot [string] -or [string]::IsNullOrWhiteSpace($response['id'])) {
        throw "Invocation $($case.id) did not return a completed response with a top-level ID. The batch is incomplete."
    }
    $responseId = $response['id']
    if (-not $seenIds.Add($responseId)) {
        throw "Invocation $($case.id) returned a duplicate Response ID. The batch is incomplete."
    }
    [ordered]@{
        case_id = $case.id
        group = $case.group
        started_utc = $started
        agent_version = $version
        response_id = $responseId
    } | ConvertTo-Json -Compress | Add-Content -LiteralPath $receipt -Encoding utf8
}

Write-Host "Recorded $($seenIds.Count) completed responses: $receipt"
Write-Host 'Next: verify the correlated tool spans in Foundry before running an Insights scan.'
