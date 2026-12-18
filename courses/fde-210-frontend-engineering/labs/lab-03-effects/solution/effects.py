#!/usr/bin/env python3
"""Schedule an effect across a sequence of renders.

Usage:  python effects.py <input.json>

Input:
  {"deps": ["items", "status"] | [] | null,
   "reads": ["items", "status"],
   "renders": [{"values": {"items": 1, "status": "open"}}, ...],
   "strictMode": false}

  deps null  -> no dependency array: run after every render
  deps []    -> run after the first render only
  deps [...] -> run when any listed value changes (deep equality)

Output:
  {"ops": [{"op": "run"|"cleanup", "render": int}],
   "runs": int, "cleanups": int,
   "warnings": [{"code": "missing-dependency", "dep": str, "render": int}]}

Exit codes: 0 ok, 64 usage, 65 bad input.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65


def fail(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def same(a, b) -> bool:
    return canonical(a) == canonical(b)


def validate(data) -> None:
    if not isinstance(data, dict):
        fail(EXIT_INPUT, "input must be an object")
    if "deps" not in data:
        fail(EXIT_INPUT, 'input needs "deps" (a list, [] or null)')

    deps = data["deps"]
    if deps is not None:
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            fail(EXIT_INPUT, '"deps" must be a list of names or null')
        if len(set(deps)) != len(deps):
            fail(EXIT_INPUT, '"deps" contains a duplicate name')

    reads = data.get("reads", [])
    if not isinstance(reads, list) or not all(isinstance(r, str) for r in reads):
        fail(EXIT_INPUT, '"reads" must be a list of names')

    if not isinstance(data.get("strictMode", False), bool):
        fail(EXIT_INPUT, '"strictMode" must be a boolean')

    renders = data.get("renders")
    if not isinstance(renders, list) or not renders:
        fail(EXIT_INPUT, '"renders" must be a non-empty list')
    for i, frame in enumerate(renders):
        if not isinstance(frame, dict):
            fail(EXIT_INPUT, f"renders[{i}] must be an object")
        values = frame.get("values", {})
        if not isinstance(values, dict):
            fail(EXIT_INPUT, f"renders[{i}].values must be an object")
        for name in deps or []:
            if name not in values:
                fail(EXIT_INPUT, f"renders[{i}] has no value for {name!r}")


def missing_dependency(deps, reads: list[str], render: int) -> list[dict]:
    if deps is None:
        return []                    # no array: runs every render, nothing goes stale
    return [
        {"code": "missing-dependency", "dep": name, "render": render}
        for name in reads
        if name not in deps
    ]


def depends_changed(deps, previous: dict, current: dict, first: bool) -> bool:
    if first:
        return True
    if deps is None:
        return True
    if len(deps) == 0:
        return False
    return any(not same(previous.get(d), current.get(d)) for d in deps)


def schedule(data: dict) -> dict:
    deps = data["deps"]
    reads = data.get("reads", [])
    strict = data.get("strictMode", False)
    frames = data["renders"]

    ops: list = []
    warnings: list = []
    runs = 0
    cleanups = 0
    active = False
    previous: dict = {}

    for index, frame in enumerate(frames):
        values = frame.get("values", {})
        warnings.extend(missing_dependency(deps, reads, index))

        if depends_changed(deps, previous, values, index == 0):
            if active:
                ops.append({"op": "cleanup", "render": index})
                cleanups += 1
                active = False
            ops.append({"op": "run", "render": index})
            runs += 1
            active = True

            if index == 0 and strict:
                ops.append({"op": "cleanup", "render": index})
                cleanups += 1
                ops.append({"op": "run", "render": index})
                runs += 1
                active = True

        previous = values

    if active:
        ops.append({"op": "cleanup", "render": len(frames) - 1})
        cleanups += 1

    return {"ops": ops, "runs": runs, "cleanups": cleanups, "warnings": warnings}


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python effects.py <input.json>", file=sys.stderr)
        return EXIT_USAGE
    try:
        with open(argv[0], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        fail(EXIT_INPUT, f"cannot read {argv[0]}: {exc}")
    except json.JSONDecodeError as exc:
        fail(EXIT_INPUT, f"invalid json: {exc}")

    validate(data)
    print(json.dumps(schedule(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
