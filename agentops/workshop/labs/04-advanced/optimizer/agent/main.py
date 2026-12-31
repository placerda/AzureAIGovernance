"""Optimizer-ready copy of the course help desk agent.

Same tools and baseline instructions as labs/shared/helpdesk-agent. The
instructions, tool descriptions and model come from .agent_configs, so
Agent Optimizer can test candidates without code changes.
"""

import logging
import os

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient, ResponsesHostServer
from azure.ai.agentserver.optimization import load_config
from azure.identity import DefaultAzureCredential

from tools import check_service_status, create_ticket, lookup_article

logger = logging.getLogger("helpdesk-opt")


def main():
    config = load_config()
    if config is None:
        raise RuntimeError("No .agent_configs/baseline found next to main.py.")
    model = config.model or os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]
    instructions = config.compose_instructions()
    tools = [tool(approval_mode="never_require")(function) for function in
             (lookup_article, check_service_status, create_ticket)]
    config.apply_tool_descriptions(tools)
    logger.warning("Config source=%s | model=%s | prompt_len=%d",
                   config.source, model, len(instructions))

    client = FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=model,
        credential=DefaultAzureCredential(),
    )
    agent = Agent(
        client=client,
        instructions=instructions,
        tools=tools,
        default_options={"store": False},
    )
    ResponsesHostServer(agent).run()


if __name__ == "__main__":
    main()
