"""Assertions whose failure message is already a diagnosis."""

from __future__ import annotations

MISSING = "<missing>"


class ExpectationError(AssertionError):
    def __init__(self, path: str, message: str):
        super().__init__(message)
        self.path = path


class _Raw(str):
    """A message fragment that is printed as-is rather than repr'd."""


def _fmt(value) -> str:
    if value is MISSING:
        return MISSING
    if isinstance(value, _Raw):
        return str(value)
    return repr(value)


def _diff(actual, expected, path: str):
    """Return (path, expected, actual) for the first difference, or None."""
    if isinstance(actual, bool) != isinstance(expected, bool):
        return (path, expected, actual)
    if type(actual) is not type(expected):
        return (path, expected, actual)

    if isinstance(expected, dict):
        for key in sorted(set(expected) | set(actual), key=str):
            child = f"{path}.{key}" if path else str(key)
            if key not in actual:
                return (child, expected[key], MISSING)
            if key not in expected:
                return (child, MISSING, actual[key])
            found = _diff(actual[key], expected[key], child)
            if found:
                return found
        return None

    if isinstance(expected, (list, tuple)):
        if len(actual) != len(expected):
            return (
                path,
                _Raw(f"{len(expected)} items: {expected!r}"),
                _Raw(f"{len(actual)} items: {actual!r}"),
            )
        for index, (a, e) in enumerate(zip(actual, expected)):
            found = _diff(a, e, f"{path}[{index}]")
            if found:
                return found
        return None

    return None if actual == expected else (path, expected, actual)


def equal(actual, expected, path: str = "value") -> None:
    found = _diff(actual, expected, path)
    if found is None:
        return
    where, want, got = found
    raise ExpectationError(
        where,
        f"{where}\n  expected: {_fmt(want)}\n  actual:   {_fmt(got)}",
    )


def raises(exc_type, fn, match: str | None = None):
    try:
        fn()
    except BaseException as exc:  # noqa: BLE001 - deliberate: we must inspect it
        if not isinstance(exc, exc_type):
            raise ExpectationError(
                "raises",
                f"raises\nexpected: {exc_type.__name__}\n"
                f"actual:   {type(exc).__name__}: {exc}",
            ) from exc
        if match is not None and match not in str(exc):
            raise ExpectationError(
                "raises",
                f"raises\n  expected message containing: {match!r}\n"
                f"  actual:                      {str(exc)!r}",
            ) from exc
        return exc
    raise ExpectationError(
        "raises",
        f"raises\nexpected: {exc_type.__name__} to be raised\nactual:   nothing was raised",
    )


def contains(haystack, needle, path: str = "value") -> None:
    if isinstance(haystack, dict):
        ok = needle in haystack
    elif isinstance(haystack, str):
        ok = needle in haystack
    else:
        ok = needle in haystack
    if ok:
        return
    raise ExpectationError(
        path,
        f"{path}\n  expected: {needle!r} to be contained in {haystack!r}\n"
        f"  actual:   not found",
    )
