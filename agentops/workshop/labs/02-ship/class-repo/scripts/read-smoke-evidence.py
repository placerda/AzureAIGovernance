"""Verify the hosted Responses stream from a single smoke invocation."""

import json
from pathlib import Path
import re
import sys


def ticket_evidence(wire):
    headers, separator, body = wire.partition("\n\n")
    if not separator or not re.match(r"HTTP/\S+ 200(?: |$)", headers):
        raise ValueError("expected a successful raw HTTP response")
    if not re.search(r"^Content-Type:\s*text/event-stream(?:;.*)?$", headers, re.I | re.M):
        raise ValueError("expected a Responses event stream")

    completed = []
    for block in body.split("\n\n")[:-1]:
        data = "\n".join(line[5:].lstrip(" ") for line in block.splitlines() if line.startswith("data:"))
        if not data or data == "[DONE]":
            continue
        event = json.loads(data)
        if event["type"] in {"response.failed", "response.incomplete", "error"}:
            raise ValueError("the response stream reported a failure")
        if event["type"] == "response.completed":
            completed.append(event["response"])
    if len(completed) != 1 or completed[0]["status"] != "completed":
        raise ValueError("expected one completed response")

    response = completed[0]
    output = response["output"]
    calls = [item for item in output if item["type"] == "function_call" and item["name"] == "create_ticket"]
    if len(calls) != 1 or json.loads(calls[0]["arguments"]) != {"category": "vpn"}:
        raise ValueError("expected exactly one create_ticket call for VPN")
    call_id = calls[0]["call_id"]
    if not isinstance(call_id, str) or not call_id or sum(
        item["type"] == "function_call" and item["call_id"] == call_id for item in output
    ) != 1:
        raise ValueError("the tool call ID is missing or ambiguous")
    results = [item for item in output if item["type"] == "function_call_output" and item["call_id"] == call_id]
    if len(results) != 1:
        raise ValueError("missing or ambiguous result for the create_ticket call")
    ticket = json.loads(results[0]["output"])
    if "error" in ticket or ticket["queue"] != "Network Support" or ticket["reference"] != "SIM-VPN-001":
        raise ValueError("the create_ticket result must route SIM-VPN-001 to Network Support")
    response_id = response["id"]
    if not isinstance(response_id, str) or not response_id:
        raise ValueError("the completed response has no ID")
    return {
        "tool": "create_ticket",
        "response_id": response_id,
        "call_id": call_id,
        "queue": ticket["queue"],
        "ticket_reference": ticket["reference"],
    }


if __name__ == "__main__":
    source, service, version, mode, evidence_file = sys.argv[1:]
    try:
        evidence = ticket_evidence(Path(source).read_text(encoding="utf-8"))
    except (ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Smoke test failed: no valid structured create_ticket evidence ({exc}).")
    print(json.dumps(evidence))
    if mode == "--production-route":
        record = {"service": service, "version": version, "tool_evidence": evidence}
        Path(evidence_file).write_text(json.dumps(record) + "\n", encoding="utf-8")
