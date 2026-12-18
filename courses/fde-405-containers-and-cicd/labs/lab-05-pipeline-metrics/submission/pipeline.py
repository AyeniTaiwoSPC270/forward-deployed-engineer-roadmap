"""pipeline.py — read CI run records and decide whether a release may proceed."""

from __future__ import annotations

_CAUSES = (
    ("code", ("assertion", "test failed", "type error", "lint")),
    ("flake", ("timeout on retry", "flaky", "intermittent")),
    ("infra", ("runner", "registry", "network", "oom", "disk")),
    ("drift", ("dependency", "base image", "api changed", "version")),
    ("config", ("secret", "variable", "permission denied", "missing env")),
)


def parse_runs(text: str) -> list[dict]:
    """Parse 'id,duration_s,status,cause' lines into run dicts."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    runs = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = [field.strip() for field in line.split(",")]
        if len(fields) != 4:
            raise ValueError(f"expected 4 fields: {line!r}")
        run_id, duration, status, cause = fields
        try:
            seconds = float(duration)
        except ValueError:
            raise ValueError(f"bad duration in {line!r}")
        if seconds < 0:
            raise ValueError("duration cannot be negative")
        if status not in ("success", "failed", "cancelled"):
            raise ValueError(f"unknown status {status!r}")
        runs.append({"id": run_id, "duration": seconds, "status": status, "cause": cause})
    return runs


def percentile(values: list[float], point: int) -> float:
    """Nearest-rank percentile; point is an integer 1..100."""
    if not values:
        raise ValueError("values must not be empty")
    if not isinstance(point, int) or isinstance(point, bool) or not 1 <= point <= 100:
        raise ValueError("point must be 1..100")
    ordered = sorted(values)
    rank = max(1, int(round(point / 100 * len(ordered) + 0.5 - 1e-9)))
    return ordered[min(rank, len(ordered)) - 1]


def median(values: list[float]) -> float:
    """The middle value, or the mean of the two middle values."""
    if not values:
        raise ValueError("values must not be empty")
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def classify(cause: str) -> str:
    """Name the failure category from the cause text."""
    if not isinstance(cause, str) or not cause.strip():
        raise ValueError("cause must be a non-empty string")
    lowered = cause.lower()
    for name, markers in _CAUSES:
        if any(marker in lowered for marker in markers):
            return name
    return "unknown"


def cost(minutes: float, price_per_minute: float) -> float:
    """Monthly CI cost, rounded to cents."""
    for value in (minutes, price_per_minute):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
            raise ValueError("inputs must be non-negative numbers")
    return round(minutes * price_per_minute, 2)


def failure_rate(runs: list[dict], cause_name: str | None = None) -> float:
    """Fraction of runs that failed, optionally only those of one category."""
    if not runs:
        raise ValueError("runs must not be empty")
    if cause_name is None:
        failed = [run for run in runs if run["status"] == "failed"]
    else:
        failed = [run for run in runs if run["status"] == "failed" and classify(run["cause"]) == cause_name]
    return len(failed) / len(runs)


def promotion_ok(staging: dict, production: dict, verified: bool, commit: str) -> tuple[bool, str]:
    """May this digest be promoted? Returns (ok, reason)."""
    if not staging.get("digest"):
        return False, "staging has no digest: the artefact is not pinned"
    if not verified:
        return False, "staging verification did not pass"
    if not staging.get("commit") or staging["commit"] != commit:
        return False, "staging commit does not match the release commit"
    if production.get("digest") and production["digest"] == staging["digest"]:
        return False, "the digest is already deployed"
    return True, "promote"


def required_checks_status(checks: dict[str, str], required: list[str]) -> tuple[bool, list[str]]:
    """May a change merge? Returns (ok, list of check names that are not successful)."""
    if not isinstance(checks, dict) or not isinstance(required, list):
        raise ValueError("checks must be a dict and required a list")
    blocking = [name for name in required if checks.get(name, "missing") != "success"]
    return (not blocking, blocking)


def summary(runs: list[dict]) -> dict:
    """The four numbers a weekly review asks for."""
    durations = [run["duration"] for run in runs]
    return {
        "runs": len(runs),
        "median": median(durations),
        "p95": percentile(durations, 95),
        "failures": sum(1 for run in runs if run["status"] == "failed"),
        "flake_share": round(failure_rate(runs, "flake"), 3),
    }
