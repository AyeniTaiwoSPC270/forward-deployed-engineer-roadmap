"""shutdown.py — read a container stop timeline and say whether work was lost."""

from __future__ import annotations

_SIGNALS = {"SIGHUP": 1, "SIGINT": 2, "SIGKILL": 9, "SIGTERM": 15}
_ORDER = ["SIGTERM", "not-ready", "drain", "exit"]


def parse_events(text: str) -> list[tuple[float, str]]:
    """Parse '0.5 SIGTERM' lines into (seconds, event) pairs, sorted by time."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    events = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(f"expected '<seconds> <event>': {line!r}")
        try:
            when = float(parts[0])
        except ValueError:
            raise ValueError(f"bad timestamp in {line!r}")
        if when < 0:
            raise ValueError("timestamps cannot be negative")
        events.append((when, parts[1]))
    events.sort(key=lambda pair: pair[0])
    return events


def exit_code(signal: str) -> int:
    """The shell exit code for a fatal signal: 128 plus the signal number."""
    if not isinstance(signal, str) or signal not in _SIGNALS:
        raise ValueError(f"unknown signal {signal!r}")
    return 128 + _SIGNALS[signal]


def drain_seconds(events: list[tuple[float, str]]) -> float | None:
    """Time from SIGTERM to exit, or None when the process never exited."""
    start = next((when for when, name in events if name == "SIGTERM"), None)
    if start is None:
        return None
    end = next((when for when, name in events if name == "exit"), None)
    return None if end is None else round(end - start, 3)


def verdict(events: list[tuple[float, str]], grace: float) -> str:
    """One of: no-signal, ignored, drained, late, killed."""
    if not isinstance(grace, (int, float)) or isinstance(grace, bool) or grace <= 0:
        raise ValueError("grace must be a positive number")
    names = [name for _, name in events]
    if "SIGTERM" not in names:
        return "no-signal"
    start = next(when for when, name in events if name == "SIGTERM")
    handled = any(name in ("handle", "not-ready", "drain") for name in names)
    exit_at = next((when for when, name in events if name == "exit"), None)
    killed_at = next((when for when, name in events if name == "SIGKILL"), None)
    if killed_at is not None and (exit_at is None or killed_at <= exit_at):
        return "ignored" if not handled else "killed"
    if exit_at is None:
        return "no-signal"
    if not handled:
        return "ignored"
    return "drained" if exit_at - start <= grace else "late"


def lost_requests(inflight: int, completed: int) -> int:
    """Requests that were in flight and did not finish."""
    for value in (inflight, completed):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError("counts must be non-negative integers")
    return max(0, inflight - completed)


def sequence_problems(steps: list[str]) -> list[str]:
    """Order problems in a shutdown sequence, in the order they cost you requests."""
    problems = []
    known = [step for step in steps if step in _ORDER]
    for step in steps:
        if step not in _ORDER + ["listener-close", "handle"]:
            raise ValueError(f"unknown step {step!r}")
    if "SIGTERM" not in known:
        problems.append("no SIGTERM: the platform could not ask you to stop")
    positions = {step: index for index, step in enumerate(known)}
    if "listener-close" in steps and "drain" in positions:
        if steps.index("listener-close") < steps.index("drain"):
            problems.append("listener closed before in-flight requests finished")
    if "drain" not in positions and "exit" in positions:
        problems.append("exited without draining")
    if "not-ready" in positions and "SIGTERM" in positions:
        if positions["not-ready"] < positions["SIGTERM"]:
            problems.append("not-ready before SIGTERM: traffic stopped too early")
    if "exit" in positions and "drain" in positions and positions["exit"] < positions["drain"]:
        problems.append("exit before drain")
    return problems


def report(events: list[tuple[float, str]], grace: float, inflight: int, completed: int) -> dict:
    """The four numbers and the verdict an operations review asks for."""
    return {
        "verdict": verdict(events, grace),
        "drain_seconds": drain_seconds(events),
        "lost": lost_requests(inflight, completed),
        "grace_seconds": float(grace),
        "exit_code": exit_code("SIGKILL") if verdict(events, grace) == "killed" else 0,
    }
