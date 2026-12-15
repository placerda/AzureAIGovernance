#!/usr/bin/env bash
# Tests an exact candidate before promotion or tests the production route after
# promotion. Both modes check the observable create_ticket result.
# Usage: bash scripts/smoke-test.sh helpdesk-alias 3 [--production-route]
set -euo pipefail

service="${1:-}"
expected_version="${2:-}"
mode="${3:-candidate}"
if [ -z "$service" ] || [ -z "$expected_version" ]; then
  echo "Usage: $0 SERVICE EXPECTED_VERSION [--production-route]" >&2
  exit 2
fi

case "$mode" in
  candidate)
    echo "Testing exact candidate: $service version $expected_version"
    invoke_args=(--version "$expected_version")
    ;;
  --production-route)
    selected_version=$(bash "$(dirname "$0")/read-endpoint-selector.sh" "$service" \
      "${SELECTOR_EVIDENCE_FILE:-selected-selector.json}")
    if [ "$selected_version" != "$expected_version" ]; then
      echo "Smoke test stopped: $service production route selects version $selected_version, not expected version $expected_version." >&2
      exit 1
    fi
    echo "Testing production route: $service version $expected_version"
    invoke_args=()
    ;;
  *)
    echo "Unknown smoke-test mode: $mode" >&2
    echo "Usage: $0 SERVICE EXPECTED_VERSION [--production-route]" >&2
    exit 2
    ;;
esac

wire=$(mktemp)
trap 'rm -f "$wire"' EXIT
azd ai agent invoke "$service" "${invoke_args[@]}" \
  --protocol responses --new-session --output raw --no-prompt \
  'VPN reconnect and sign-in failed. Check service status and create a VPN ticket.' >"$wire"

python "$(dirname "$0")/read-smoke-evidence.py" "$wire" "$service" "$expected_version" "$mode" \
  "${SMOKE_EVIDENCE_FILE:-production-smoke-evidence.json}"
echo "Smoke test passed for $service version $expected_version ($mode)."
