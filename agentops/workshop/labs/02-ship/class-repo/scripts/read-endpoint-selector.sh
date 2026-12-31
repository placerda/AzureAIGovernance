#!/usr/bin/env bash
# Saves the current endpoint version selector and prints its selected version.
# The workshop contract requires one FixedRatio rule at 100 percent.
set -euo pipefail

service="${1:-}"
output="${2:-previous-selector.json}"
mode="${3:-}"
if [ -z "$service" ] || [[ -n "$mode" && "$mode" != "--allow-missing-agent" ]]; then
  echo "Usage: $0 SERVICE [OUTPUT] [--allow-missing-agent]" >&2
  exit 2
fi

errors=$(mktemp)
trap 'rm -f "$errors"' EXIT
if ! endpoint_json=$(azd ai agent endpoint show "$service" --output json --no-prompt 2>"$errors"); then
  cat "$errors" >&2
  # With --output json, azd wraps the error text in a consoleMessage object.
  python - "$errors" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
lines = []
for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
    try:
        event = json.loads(line)
        lines.append(event["data"]["message"])
    except (ValueError, KeyError, TypeError):
        lines.append(line)
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
PY
  # Match the pinned extension's agent GET error, not a generic 404.
  if [ "$mode" = "--allow-missing-agent" ] &&
    grep -Fq "failed to get agent \"$service\":" "$errors" &&
    [[ "$(grep '^RESPONSE ' "$errors" | tr -d '\r' || true)" =~ ^RESPONSE\ 404:\ (404\ )?Not\ Found$ ]] &&
    [[ "$(grep '^ERROR CODE:' "$errors" | tr -d '\r' || true)" =~ ^ERROR\ CODE:\ (AgentNotFound|not_found)$ ]]; then
    exit 3
  fi
  echo "Could not read the endpoint for $service." >&2
  exit 1
fi
cat "$errors" >&2

export endpoint_json
python - "$service" "$output" <<'PY'
import json
import os
import re
import sys
from pathlib import Path

service, output = sys.argv[1:]
try:
    data = json.loads(os.environ["endpoint_json"])
    if data["name"] != service or data["kind"] != "hosted":
        raise ValueError("the response does not identify the expected hosted agent")
    rules = data["agent_endpoint"]["version_selector"]["version_selection_rules"]
    if not isinstance(rules, list) or len(rules) != 1:
        raise ValueError("expected exactly one production rule")
    rule = rules[0]
    version = rule["agent_version"]
    if (
        rule["type"] != "FixedRatio"
        or not isinstance(version, str)
        or not re.fullmatch(r"[1-9][0-9]*", version)
        or type(rule["traffic_percentage"]) is not int
        or rule["traffic_percentage"] != 100
    ):
        raise ValueError("expected 100 percent traffic to one numeric version with a FixedRatio rule")
except (ValueError, KeyError, TypeError) as exc:
    raise SystemExit(f"Invalid production selector for {service}: {exc}")

selector = {
    "versionSelectionRules": [{
        "type": "FixedRatio",
        "agentVersion": version,
        "trafficPercentage": 100,
    }]
}
Path(output).write_text(json.dumps(selector, indent=2) + "\n", encoding="utf-8")
print(version)
PY
