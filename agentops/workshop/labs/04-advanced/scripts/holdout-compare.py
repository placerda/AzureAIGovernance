#!/usr/bin/env python3
"""Compare the current and candidate versions on an independent release holdout."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

VERSION_URL = re.compile(r"^(?P<agent>https://.+/agents/[^/]+)/versions/(?P<version>[^/]+)$")


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def load_dataset(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number} must contain a JSON object")
            rows.append(value)
    return rows


def minimums(results: dict[str, Any]) -> dict[str, float]:
    values: dict[str, float] = {}
    for item in results.get("thresholds", []):
        if isinstance(item, dict) and item.get("metric"):
            match = re.search(r"-?\d+(?:\.\d+)?", str(item.get("expected")))
            if match:
                values[str(item["metric"]).lower()] = float(match.group())
    return values


def row_scores(case: dict[str, Any], results: dict[str, Any]) -> tuple[dict[str, float], list[str]]:
    for row in results.get("rows", []):
        if not isinstance(row, dict):
            continue
        ids = {str(row.get(key)) for key in ("id", "case_id", "dataset_id") if row.get(key)}
        if case["id"] in ids or str(row.get("input", "")) == case["input"]:
            break
    else:
        return {}, ["result row is missing"]
    problems = [f"execution error: {row['error']}"] if row.get("error") else []
    scores: dict[str, float] = {}
    for metric in row.get("metrics", []):
        if not isinstance(metric, dict):
            continue
        name = str(metric.get("name", "<unnamed>")).lower()
        try:
            scores[name] = float(metric["value"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"{name} score is missing or nonnumeric")
    return scores, problems


def compare(
    holdout: list[dict[str, Any]],
    regression: list[dict[str, Any]],
    current: dict[str, Any],
    candidate: dict[str, Any],
    current_agent: str,
    candidate_agent: str,
    max_drop: float,
) -> dict[str, Any]:
    setup = []
    used_ids = {str(row.get("id")) for row in regression}
    used_inputs = {str(row.get("input")) for row in regression}
    for case in holdout:
        if str(case.get("id")) in used_ids or str(case.get("input")) in used_inputs:
            setup.append(f"{case.get('id')} reuses a case from the regression dataset")
    if not holdout:
        setup.append("holdout dataset is empty")

    current_match = VERSION_URL.match(current_agent)
    candidate_match = VERSION_URL.match(candidate_agent)
    if not current_match or not candidate_match:
        setup.append("both targets must be exact /agents/NAME/versions/NUMBER URLs")
    elif current_match["agent"] != candidate_match["agent"]:
        setup.append("current and candidate must be versions of the same agent")
    elif current_match["version"] == candidate_match["version"]:
        setup.append("current and candidate must be different versions")
    if str(current.get("target", {}).get("raw")) != current_agent:
        setup.append("current result was produced for a different target")
    if str(candidate.get("target", {}).get("raw")) != candidate_agent:
        setup.append("candidate result was produced for a different target")

    limits = minimums(candidate)
    if sorted(current.get("evaluators", [])) != sorted(candidate.get("evaluators", [])):
        setup.append("runs used different evaluators")
    if minimums(current) != limits or not limits:
        setup.append("runs used different or missing thresholds")

    cases = []
    for case in holdout:
        case = {"id": str(case.get("id")), "input": str(case.get("input"))}
        before, before_problems = row_scores(case, current)
        after, after_problems = row_scores(case, candidate)
        failures = [f"current: {item}" for item in before_problems]
        failures += [f"candidate: {item}" for item in after_problems]
        for name, minimum in sorted(limits.items()):
            if name not in before:
                failures.append(f"current: {name} evaluator result is missing")
            if name not in after:
                failures.append(f"candidate: {name} evaluator result is missing")
                continue
            if after[name] < minimum:
                failures.append(f"candidate {name} {after[name]:g} is below {minimum:g}")
            if name in before and before[name] - after[name] > max_drop:
                failures.append(
                    f"candidate {name} dropped from {before[name]:g} to {after[name]:g}"
                )
        cases.append(
            {"id": case["id"], "passed": not failures, "current": before,
             "candidate": after, "failures": failures}
        )

    return {
        "version": 1,
        "current_agent": current_agent,
        "candidate_agent": candidate_agent,
        "max_drop": max_drop,
        "setup_failures": setup,
        "cases": cases,
        "passed": not setup and all(item["passed"] for item in cases),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--holdout", type=Path, required=True)
    parser.add_argument("--regression-dataset", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--current-agent", required=True)
    parser.add_argument("--candidate-agent", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-drop", type=float, default=1.0)
    args = parser.parse_args()

    try:
        report = compare(
            load_dataset(args.holdout),
            load_dataset(args.regression_dataset),
            load_json(args.current),
            load_json(args.candidate),
            args.current_agent,
            args.candidate_agent,
            args.max_drop,
        )
        report["holdout_sha256"] = hashlib.sha256(args.holdout.read_bytes()).hexdigest()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Holdout comparison error: {error}", file=sys.stderr)
        return 1

    for item in report["setup_failures"]:
        print(f"FAIL setup: {item}")
    for item in report["cases"]:
        state = "PASS" if item["passed"] else "FAIL"
        print(f"{state} {item['id']}: {'; '.join(item['failures']) or 'no regression'}")
    print("Holdout comparison passed." if report["passed"] else "Holdout comparison failed.")
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
