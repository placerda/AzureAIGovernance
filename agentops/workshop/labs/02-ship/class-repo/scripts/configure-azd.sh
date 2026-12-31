#!/usr/bin/env bash
# Recreates, on the pipeline machine, the azd environment the instructor saved
# in class.env. It selects the existing class Foundry project, creates no Azure
# resources and assigns no roles.
set -euo pipefail

: "${AZURE_ENV_NAME:=dev}"
script_dir=$(cd "$(dirname "$0")" && pwd)

settings=$(bash "$script_dir/load-class-env.sh")
while IFS='=' read -r name value; do
  printf -v "$name" '%s' "$value"
  export "${name?}"
done <<< "$settings"

azd env select "$AZURE_ENV_NAME" || azd env new "$AZURE_ENV_NAME" --no-prompt \
  --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION"
azd env set AZURE_TENANT_ID "$AZURE_TENANT_ID"
azd env set AZURE_SUBSCRIPTION_ID "$AZURE_SUBSCRIPTION_ID"
azd env set AZURE_LOCATION "$AZURE_LOCATION"
azd env set AZURE_RESOURCE_GROUP "$AZURE_RESOURCE_GROUP"
azd env set AZURE_AI_PROJECT_ID "$AZURE_AI_PROJECT_ID"
azd env set AZURE_AI_ACCOUNT_NAME "$AZURE_AI_ACCOUNT_NAME"
azd env set AZURE_AI_PROJECT_NAME "$AZURE_AI_PROJECT_NAME"
azd env set AZURE_AI_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd env set AZURE_AI_MODEL_DEPLOYMENT_NAME "$AZURE_AI_MODEL_DEPLOYMENT_NAME"
