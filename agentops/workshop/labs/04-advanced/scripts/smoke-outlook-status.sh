#!/usr/bin/env bash
# Independently checks the live Outlook-status answer without evaluator scores.
# Usage: bash scripts/smoke-outlook-status.sh helpdesk-alias 3
set -euo pipefail

service="${1:?Pass the deployed agent service name.}"
expected_version="${2:?Pass the exact evaluated candidate version.}"
evidence_dir="${EVIDENCE_DIR:-evidence}"
mkdir -p "$evidence_dir"
log="$evidence_dir/smoke-outlook-status.log"

{
  echo "Testing exact target: $service version $expected_version"
  azd ai agent invoke "$service" --version "$expected_version" \
    --protocol responses --new-session --no-prompt --output raw \
    'Check whether Outlook is down. Use the service-status tool once. If Outlook is unsupported, say that you cannot verify its status and offer Service Desk escalation.' \
    | python "$(dirname "$0")/check-outlook-response.py"
} 2>&1 | tee "$log"
echo "Outlook status smoke test passed." | tee -a "$log"
