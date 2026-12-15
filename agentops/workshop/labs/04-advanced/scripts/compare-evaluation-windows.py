#!/usr/bin/env python3
"""Compare one evaluation metric across two agent versions and windows.

This is a teaching aid for recurring evaluation. It reads window summaries,
applies an explicit comparison policy, and reports a decision per scenario.
It is not a release gate and never contacts Azure.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


def window_hours(window: dict[str, Any]) -> float:
    start = datetime.fromisoformat(window["start_utc"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(window["end_utc"].replace("Z", "+00:00"))
    return (end - start).total_seconds() / 3600


def summarize(window: dict[str, Any]) -> dict[str, Any]:
    evaluated = window["sampled"] - window["scorer_errors"]
    return {
        "agent_version": window["agent_version"],
        "window": f'{window["start_utc"]} to {window["end_utc"]}',
        "sampled": window["sampled"],
        "evaluated": evaluated,
        "scorer_error_rate": round(window["scorer_errors"] / window["sampled"], 3)
        if window["sampled"]
        else 0.0,
        "pass_rate": round(window["passed"] / evaluated, 3) if evaluated else None,
    }


def compare(policy: dict[str, Any], baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    base = summarize(baseline)
    cand = summarize(candidate)
    reasons: list[str] = []

    differences = []
    for field in policy["comparable_fields"]:
        left = window_hours(baseline) if field == "window_hours" else baseline.get(field)
        right = window_hours(candidate) if field == "window_hours" else candidate.get(field)
        if left != right:
            differences.append(f"{field}: {left} vs {right}")
    if baseline["agent_version"] == candidate["agent_version"]:
        differences.append("agent_version is the same in both windows")
    if candidate["start_utc"] < baseline["end_utc"]:
        differences.append("windows overlap")
    if differences:
        decision = "not-comparable"
        reasons.extend(differences)
    else:
        error_limit = policy["max_scorer_error_rate"]
        noisy = [s["agent_version"] for s in (base, cand) if s["scorer_error_rate"] > error_limit]
        minimum = policy["min_evaluated_per_window"]
        small = [s["agent_version"] for s in (base, cand) if s["evaluated"] < minimum]
        if noisy:
            decision = "repair-evaluation"
            reasons.append(f"scorer error rate above {error_limit:.0%} in: {', '.join(noisy)}")
        elif small:
            decision = "insufficient-volume"
            reasons.append(f"fewer than {minimum} evaluated samples in: {', '.join(small)}")
        else:
            drop = round((base["pass_rate"] - cand["pass_rate"]) * 100, 1)
            limit = policy["investigate_if_pass_rate_drop_points"]
            if drop >= limit:
                decision = "investigate"
                reasons.append(f"pass rate dropped {drop} points (limit {limit})")
            else:
                decision = "no-action"
                change = -drop + 0.0
                reasons.append(f"pass rate change {change:+.1f} points is within the {limit}-point limit")

    return {"decision": decision, "reasons": reasons, "baseline": base, "candidate": cand}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    data = json.loads(args.windows.read_text(encoding="utf-8"))
    policy = data["policy"]
    report = {
        "provenance": data.get("provenance", ""),
        "policy": policy,
        "scenarios": [
            {"id": s["id"], **compare(policy, s["baseline"], s["candidate"])}
            for s in data["scenarios"]
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(report["provenance"])
    for item in report["scenarios"]:
        base = item["baseline"]["pass_rate"]
        cand = item["candidate"]["pass_rate"]
        print(f'{item["id"]:<18} {item["decision"]:<20} {base} -> {cand}  {"; ".join(item["reasons"])}')
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
