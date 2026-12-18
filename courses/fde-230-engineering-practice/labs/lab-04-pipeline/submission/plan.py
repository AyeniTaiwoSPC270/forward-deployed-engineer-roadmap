"""plan.py — validate a CI job graph, order it, and price it in minutes.

Usage: python plan.py pipeline.json
"""

from __future__ import annotations

import json
import sys


class InputError(Exception):
    pass


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def plan(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise InputError("payload must be an object")
    budget = payload.get("budget_minutes")
    if not _is_int(budget) or budget < 0:
        raise InputError("missing budget_minutes")
    raw = payload.get("jobs")
    if not isinstance(raw, list):
        raise InputError("missing jobs list")

    jobs: dict[str, dict] = {}
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise InputError(f"job {index} is not an object")
        name = item.get("name")
        if not isinstance(name, str) or not name:
            raise InputError(f"job {index} missing name")
        if name in jobs:
            raise InputError(f"duplicate job: {name}")
        needs = item.get("needs", [])
        if not isinstance(needs, list) or any(not isinstance(n, str) for n in needs):
            raise InputError(f"job {name} has invalid needs")
        minutes = item.get("minutes")
        if not _is_int(minutes) or minutes < 0:
            raise InputError(f"job {name} has invalid minutes")
        jobs[name] = {"needs": list(needs), "minutes": minutes}

    for name, job in jobs.items():
        for need in job["needs"]:
            if need not in jobs:
                raise InputError(f"unknown dependency: {need} (needed by {name})")
            if need == name:
                raise InputError(f"cycle: {name}")

    # Kahn with deterministic tie-break: alphabetically smallest ready job.
    remaining = {name: set(job["needs"]) for name, job in jobs.items()}
    order: list[str] = []
    stage_of: dict[str, int] = {}
    while remaining:
        ready = sorted(name for name, deps in remaining.items() if not deps)
        if not ready:
            raise InputError("cycle: " + ", ".join(sorted(remaining)))
        for name in ready:
            stage = max((stage_of[dep] for dep in jobs[name]["needs"]), default=-1) + 1
            stage_of[name] = stage
            order.append(name)
            del remaining[name]
        for deps in remaining.values():
            deps.difference_update(ready)

    stages: list[list[str]] = []
    for name in order:
        stage = stage_of[name]
        while len(stages) <= stage:
            stages.append([])
        stages[stage].append(name)
    for stage in stages:
        stage.sort()

    finish: dict[str, int] = {}
    path: dict[str, list[str]] = {}
    for name in order:
        best_dep = None
        for dep in jobs[name]["needs"]:
            if best_dep is None:
                best_dep = dep
                continue
            if finish[dep] > finish[best_dep]:
                best_dep = dep
            elif finish[dep] == finish[best_dep] and path[dep] < path[best_dep]:
                best_dep = dep
        base = finish[best_dep] if best_dep else 0
        finish[name] = base + jobs[name]["minutes"]
        path[name] = (path[best_dep] if best_dep else []) + [name]

    critical = []
    total = 0
    for name in order:
        if finish[name] > total or (finish[name] == total and (not critical or path[name] < critical)):
            total = finish[name]
            critical = path[name]

    return {
        "order": order,
        "stages": stages,
        "critical_path": critical,
        "minutes": total,
        "budget_minutes": budget,
        "within_budget": total <= budget,
        "status": "ok" if total <= budget else "over_budget",
        "exit": 0 if total <= budget else 1,
    }


def main(argv):
    if len(argv) != 2:
        print("usage: plan.py <pipeline.json>", file=sys.stderr)
        print("null")
        return 2
    try:
        payload = json.loads(open(argv[1], encoding="utf-8").read())
    except OSError as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    except json.JSONDecodeError as exc:
        print(f"invalid input: bad json: {exc.msg}", file=sys.stderr)
        print("null")
        return 2
    try:
        report = plan(payload)
    except InputError as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    print(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
