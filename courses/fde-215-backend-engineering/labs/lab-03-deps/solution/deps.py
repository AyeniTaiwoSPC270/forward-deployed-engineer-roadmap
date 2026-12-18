#!/usr/bin/env python3
"""Resolve a provider graph once per request.

Usage:  python deps.py <input.json>
Input:  {"providers": [{"name": "db", "deps": [], "value": "conn"}], "target": "repo",
         "overrides": {"db": "fake"}}
Output: {"order": [...], "values": {...}, "calls": n, "hits": n}
        {"error": "cycle", "path": [...]}   exit 70

Exit codes: 0 resolved, 64 usage, 65 bad input, 70 cycle.
"""

from __future__ import annotations

import json
import sys

EXIT_USAGE = 64
EXIT_INPUT = 65
EXIT_CYCLE = 70


def die(code: int, message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


class Resolver:
    def __init__(self, providers: dict, overrides: dict):
        self.providers = providers
        self.overrides = overrides
        self.values: dict = {}
        self.order: list[str] = []
        self.calls = 0
        self.hits = 0

    def get(self, name: str, stack: list[str]):
        if name in self.values:
            self.hits += 1
            return self.values[name]

        if name in stack:
            start = stack.index(name)
            print(json.dumps({"error": "cycle", "path": [*stack[start:], name]},
                             sort_keys=True))
            raise SystemExit(EXIT_CYCLE)

        if name in self.overrides:
            value = self.overrides[name]
            self.values[name] = value
            return value

        provider = self.providers[name]
        stack.append(name)
        # Post-order: every dependency is fully built before its dependent.
        for dep in provider.get("deps", []):
            self.get(dep, stack)
        stack.pop()

        value = provider.get("value")
        self.calls += 1
        self.order.append(name)
        self.values[name] = value
        return value


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        die(EXIT_USAGE, "usage: python deps.py <input.json>")
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        die(EXIT_INPUT, f"cannot read input: {exc}")
    except json.JSONDecodeError as exc:
        die(EXIT_INPUT, f"invalid JSON: {exc}")

    if not isinstance(data, dict) or "providers" not in data or "target" not in data:
        die(EXIT_INPUT, "need 'providers' and 'target'")
    providers_raw = data["providers"]
    if not isinstance(providers_raw, list):
        die(EXIT_INPUT, "'providers' must be a list")
    overrides = data.get("overrides", {})
    if not isinstance(overrides, dict):
        die(EXIT_INPUT, "'overrides' must be an object")

    providers: dict = {}
    for entry in providers_raw:
        if not isinstance(entry, dict):
            die(EXIT_INPUT, "each provider must be an object")
        name = entry.get("name")
        deps = entry.get("deps", [])
        if not isinstance(name, str) or not name:
            die(EXIT_INPUT, "provider needs a non-empty string name")
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            die(EXIT_INPUT, f"'deps' of {name} must be a list of strings")
        if name in providers:
            die(EXIT_INPUT, f"duplicate provider {name!r}")
        providers[name] = entry

    target = data["target"]
    if not isinstance(target, str) or target not in providers:
        die(EXIT_INPUT, f"unknown target {target!r}")
    for name, entry in providers.items():
        for dep in entry.get("deps", []):
            if dep not in providers:
                die(EXIT_INPUT, f"{name} depends on unknown provider {dep!r}")
    for name in overrides:
        if name not in providers:
            die(EXIT_INPUT, f"override for unknown provider {name!r}")

    resolver = Resolver(providers, overrides)
    resolver.get(target, [])
    print(json.dumps(
        {"order": resolver.order, "values": resolver.values,
         "calls": resolver.calls, "hits": resolver.hits},
        sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
