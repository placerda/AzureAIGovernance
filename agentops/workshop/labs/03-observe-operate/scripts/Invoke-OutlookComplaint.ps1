$Complaint = 'Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.'
$AgentEndpoint = "$Endpoint/agents/$Agent/endpoint/protocols/openai/responses?api-version=v1"
$RawResponse = & azd ai agent invoke `
  --agent-endpoint $AgentEndpoint `
  --version $AgentVersion `
  --new-session `
  --output raw `
  $Complaint 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "Invocation failed (azd exit code $LASTEXITCODE). Check your sign-in, then retry once. Do not retain the raw response."
}
$RawText = $RawResponse -join [Environment]::NewLine
$VersionHeader = [regex]::Match(
  $RawText,
  '(?im)^[^:\r\n]*agent-version:[ \t]*(?<version>[^\r\n]+)\r?$'
)
if (-not $VersionHeader.Success -or $VersionHeader.Groups['version'].Value.Trim() -ne $AgentVersion) {
    throw 'The raw response did not prove the requested released version.'
}
$ResponseMatch = [regex]::Match($RawText, '"id"\s*:\s*"(?<id>[^"]+)"')
if (-not $ResponseMatch.Success) { throw 'The raw response did not contain a Response ID.' }
$ResponseId = $ResponseMatch.Groups['id'].Value
$ComplaintUtc = (Get-Date).ToUniversalTime().ToString('o')
@"
- Complaint UTC: $ComplaintUtc
- Confirmed version: $AgentVersion
- Response ID: $ResponseId
"@ | Add-Content (Join-Path $Evidence 'observe-evidence.md') -Encoding utf8
"Response ID: $ResponseId"
"Request UTC: $ComplaintUtc"
