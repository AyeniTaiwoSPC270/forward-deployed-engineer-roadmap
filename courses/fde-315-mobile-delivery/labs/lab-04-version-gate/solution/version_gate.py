"""version_gate.py — decide whether the installed binary may keep running."""

from __future__ import annotations


def parse_version(value: str) -> tuple[int, int, int]:
    if not isinstance(value, str):
        raise ValueError("version must be a string")
    parts = value.strip().lstrip("v").split(".")
    if len(parts) != 3 or any(not part.isdigit() for part in parts):
        raise ValueError("version must be MAJOR.MINOR.PATCH")
    return tuple(int(part) for part in parts)


def compare(left: str, right: str) -> int:
    a = parse_version(left)
    b = parse_version(right)
    return (a > b) - (a < b)


def is_supported(current: str, minimum: str) -> bool:
    return compare(current, minimum) >= 0


def update_kind(current: str, latest: str, minimum: str) -> str:
    if compare(current, latest) >= 0:
        return "none"
    if compare(current, minimum) < 0:
        return "forced"
    return "optional"


def runtime_compatible(binary_runtime: str, update_runtime: str) -> bool:
    if not isinstance(binary_runtime, str) or not isinstance(update_runtime, str):
        raise ValueError("runtime versions must be strings")
    if not binary_runtime or not update_runtime:
        raise ValueError("runtime versions must be non-empty")
    return binary_runtime == update_runtime


def next_build(build: int) -> int:
    if isinstance(build, bool) or not isinstance(build, int) or build < 0:
        raise ValueError("build must be a non-negative integer")
    return build + 1
