"""Decide whether the evidence is good enough to merge."""

from __future__ import annotations

import json
import sys

DEFAULTS = {
    "max_failed_tests": 0,
    "min_changed_coverage": 0.8,
    "min_mutation_score": 0.6,
    "max_flake_rate": 0.02,
}

SECTIONS = {
    "tests": ("passed", "failed"),
    "coverage": ("changed_lines", "covered"),
    "mutation": ("killed", "total"),
    "flake": ("runs", "flaky"),
}


class Invalid(Exception):
    pass


def _count(section: dict, key: str) -> int:
    value = section.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise Invalid(f"{key} must be an integer")
    if value < 0:
        raise Invalid(f"{key} must be >= 0")
    return value


def _ratio(numerator: int, denominator: int):
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def evaluate(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise Invalid("results must be an object")

    policy = dict(DEFAULTS)
    overrides = payload.get("policy", {})
    if not isinstance(overrides, dict):
        raise Invalid("policy must be an object")
    for key, value in overrides.items():
        if key not in DEFAULTS:
            raise Invalid(f"unknown policy key: {key!r}")
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
            raise Invalid(f"invalid policy value: {key!r}")
        policy[key] = value

    counts = {}
    for name, keys in SECTIONS.items():
        section = payload.get(name)
        if not isinstance(section, dict):
            raise Invalid(f"missing section: {name}")
        counts[name] = {key: _count(section, key) for key in keys}

    checks = []

    failed = counts["tests"]["failed"]
    checks.append({
        "name": "tests",
        "value": failed,
        "threshold": policy["max_failed_tests"],
        "ok": failed <= policy["max_failed_tests"],
        "detail": f"{failed} failed test(s), limit {policy['max_failed_tests']}",
    })

    cov = counts["coverage"]
    value = _ratio(cov["covered"], cov["changed_lines"])
    checks.append({
        "name": "coverage",
        "value": value,
        "threshold": policy["min_changed_coverage"],
        "ok": value is not None and value >= policy["min_changed_coverage"],
        "detail": (
            f"{cov['covered']}/{cov['changed_lines']} changed lines covered"
            if value is not None else "no data: no changed lines"
        ),
    })

    mut = counts["mutation"]
    value = _ratio(mut["killed"], mut["total"])
    checks.append({
        "name": "mutation",
        "value": value,
        "threshold": policy["min_mutation_score"],
        "ok": value is not None and value >= policy["min_mutation_score"],
        "detail": (
            f"{mut['killed']}/{mut['total']} mutants killed"
            if value is not None else "no data: no mutants"
        ),
    })

    flake = counts["flake"]
    value = _ratio(flake["flaky"], flake["runs"])
    checks.append({
        "name": "flake",
        "value": value,
        "threshold": policy["max_flake_rate"],
        "ok": value is not None and value <= policy["max_flake_rate"],
        "detail": (
            f"{flake['flaky']} flaky of {flake['runs']} runs"
            if value is not None else "no data: no runs"
        ),
    })

    ok = all(check["ok"] for check in checks)
    return {"checks": checks, "status": "pass" if ok else "fail", "exit": 0 if ok else 1}


def main(argv) -> int:
    if len(argv) != 2:
        print("usage: gate.py <results.json>", file=sys.stderr)
        print("null")
        return 2
    try:
        payload = json.loads(open(argv[1], encoding="utf-8").read())
        report = evaluate(payload)
    except Invalid as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2

    print(json.dumps(report, indent=2, sort_keys=True))
    return report["exit"]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
