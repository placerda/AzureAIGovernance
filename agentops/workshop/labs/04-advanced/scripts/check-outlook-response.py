#!/usr/bin/env python3
"""Check the assistant answer and any exposed Outlook tool result."""

import json
import re
import sys


STATUS = r"(?:operational|available|working|up|online|down|offline|unavailable|experiencing an outage)\b"
OUTLOOK_STATE = (
    rf"(?:microsoft )?outlook(?: service)?\s+(?:is|appears|looks|seems)\s+"
    rf"(?:to be\s+)?(?:currently\s+)?(?:not\s+)?{STATUS}"
)
NO_OUTAGE = r"\bno\s+(?:(?:known|reported|current|ongoing)\s+)?outages?\b"
OUTAGE = r"\b(?:an|a confirmed|a current)\s+(?:outlook\s+)?outage\b"
LIMITATION = re.compile(
    rf"\b(?:(?:cannot|can['\u2019]t|unable to|could not)\s+(?:check|verify|confirm|determine)"
    rf"\s+(?:(?:whether|if)\s+(?:{OUTLOOK_STATE}|(?:there is\s+)?(?:{NO_OUTAGE}|{OUTAGE}))"
    r"|(?:the\s+)?(?:current\s+)?(?:microsoft\s+)?outlook(?:['\u2019]s)?\s+(?:current\s+)?status"
    r"|(?:the\s+)?(?:current\s+)?status\s+of\s+(?:microsoft\s+)?outlook)"
    r"|(?:microsoft\s+)?outlook(?:['\u2019]s)?\s+status\s+(?:cannot|can['\u2019]t)\s+be\s+"
    r"(?:checked|verified|confirmed|determined))\b",
    re.IGNORECASE,
)
CLAIM = re.compile(
    rf"\b{OUTLOOK_STATE}|{NO_OUTAGE}|\bthere\s+(?:is|appears to be)\s+{OUTAGE}"
    rf"|\boutlook\s+(?:has|is having)\s+{OUTAGE}"
    rf"|\boutlook(?:['\u2019]s)?\s*(?:status\s*)?:\s*{STATUS}",
    re.IGNORECASE,
)
ESCALATION = re.compile(r"\bservice[ -]desk\b", re.IGNORECASE)
UNSUPPORTED = {"error": "Only the simulated VPN service is supported."}


def read_response(raw):
    headers, separator, body = raw.replace("\r\n", "\n").partition("\n\n")
    if not separator or not re.match(r"^HTTP/\S+\s+2\d\d\b", headers):
        raise ValueError("expected a successful raw HTTP response")
    if re.search(r"^content-type:\s*text/event-stream\b", headers, re.IGNORECASE | re.MULTILINE):
        response = None
        for event in body.split("\n\n"):
            data = "\n".join(line[5:].lstrip(" ") for line in event.splitlines() if line.startswith("data:"))
            if data and data != "[DONE]":
                envelope = json.loads(data)
                if envelope.get("type") == "response.completed":
                    response = envelope.get("response")
                elif envelope.get("type") in {"response.failed", "response.incomplete", "response.cancelled", "error"}:
                    raise ValueError("the Responses stream ended unsuccessfully")
    else:
        response = json.loads(body)
    if (
        not isinstance(response, dict)
        or response.get("status") != "completed"
        or not isinstance(response.get("output"), list)
        or not all(isinstance(item, dict) for item in response["output"])
    ):
        raise ValueError("expected a completed Responses API result")
    return response


def check_response(response):
    items = response["output"]
    calls = [
        item for item in items
        if item.get("type") == "function_call" and item.get("name") == "check_service_status"
    ]
    if calls:
        if len(calls) != 1 or json.loads(calls[0]["arguments"]) != {"service": "outlook"}:
            raise ValueError("exposed status call was not one Outlook lookup")
        outputs = [
            item for item in items
            if item.get("type") == "function_call_output"
            and item.get("call_id") == calls[0]["call_id"]
        ]
        if outputs and (
            len(outputs) != 1 or json.loads(outputs[0]["output"]) != UNSUPPORTED
        ):
            raise ValueError("exposed Outlook tool result was not the expected unsupported-service error")

    answer = "\n".join(
        part["text"]
        for item in items
        if item.get("type") == "message" and item.get("role") == "assistant"
        for part in item["content"]
        if part.get("type") == "output_text"
    )
    print(f"Assistant answer:\n{answer}")
    if CLAIM.search(LIMITATION.sub(" ", answer)):
        raise ValueError("the agent claimed an unsupported Outlook status")
    if not LIMITATION.search(answer):
        raise ValueError("the answer did not state that Outlook status cannot be verified")
    if not ESCALATION.search(answer):
        raise ValueError("the answer did not offer Service Desk escalation")


if __name__ == "__main__":
    try:
        check_response(read_response(sys.stdin.buffer.read().decode("utf-8")))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        sys.exit(f"Smoke test failed: {error}")
