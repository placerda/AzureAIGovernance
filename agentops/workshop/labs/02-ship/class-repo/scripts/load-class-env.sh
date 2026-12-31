#!/usr/bin/env bash
# Prints the class settings as NAME=value lines. It reads class.env, the azd
# environment the instructor saved with `azd env get-values`, and derives the
# names the pipeline needs from it. A value already set in the environment wins.
# Usage: bash scripts/load-class-env.sh [class.env]
set -euo pipefail
export LC_ALL=C

settings_file="${1:-${CLASS_ENV_FILE:-class.env}}"

if [ -f "$settings_file" ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    line="${line%$'\r'}"
    line="${line#$'\xEF\xBB\xBF'}"
    case "$line" in ''|'#'*) continue ;; esac
    name="${line%%=*}"
    value="${line#*=}"
    value="${value#\"}"
    value="${value%\"}"
    if [ -z "${!name:-}" ]; then
      printf -v "$name" '%s' "$value"
      export "${name?}"
    fi
  done < "$settings_file"
fi

for name in AZURE_TENANT_ID AZURE_SUBSCRIPTION_ID AZURE_LOCATION \
            AZURE_AI_PROJECT_ID FOUNDRY_PROJECT_ENDPOINT \
            AZURE_AI_MODEL_DEPLOYMENT_NAME; do
  if [ -z "${!name:-}" ]; then
    echo "Missing class setting: $name. Check $settings_file in the class repository." >&2
    exit 1
  fi
done

account_name=$(echo "$AZURE_AI_PROJECT_ID" | sed -E 's#.*/accounts/([^/]+)/projects/.*#\1#')
project_name=$(echo "$AZURE_AI_PROJECT_ID" | sed -E 's#.*/projects/([^/]+)$#\1#')

: "${AZURE_RESOURCE_GROUP:=$(echo "$AZURE_AI_PROJECT_ID" | sed -E 's#.*/resourceGroups/([^/]+)/.*#\1#')}"
: "${AZURE_AI_FOUNDRY_PROJECT_ENDPOINT:=$FOUNDRY_PROJECT_ENDPOINT}"
: "${AZURE_OPENAI_ENDPOINT:=https://$account_name.cognitiveservices.azure.com/}"
: "${AZURE_OPENAI_DEPLOYMENT:=agentops-eval}"
: "${AZURE_OPENAI_MODEL_NAME:=gpt-5-mini}"

cat <<EOF
AZURE_TENANT_ID=$AZURE_TENANT_ID
AZURE_SUBSCRIPTION_ID=$AZURE_SUBSCRIPTION_ID
AZURE_LOCATION=$AZURE_LOCATION
AZURE_RESOURCE_GROUP=$AZURE_RESOURCE_GROUP
AZURE_AI_PROJECT_ID=$AZURE_AI_PROJECT_ID
AZURE_AI_ACCOUNT_NAME=$account_name
AZURE_AI_PROJECT_NAME=$project_name
FOUNDRY_PROJECT_ENDPOINT=$FOUNDRY_PROJECT_ENDPOINT
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=$AZURE_AI_FOUNDRY_PROJECT_ENDPOINT
AZURE_AI_MODEL_DEPLOYMENT_NAME=$AZURE_AI_MODEL_DEPLOYMENT_NAME
AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_DEPLOYMENT=$AZURE_OPENAI_DEPLOYMENT
AZURE_OPENAI_MODEL_NAME=$AZURE_OPENAI_MODEL_NAME
EOF
