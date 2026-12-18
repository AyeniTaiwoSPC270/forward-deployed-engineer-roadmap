"""review.py — a risk scanner for unified diffs.

Usage: python review.py change.diff

Prints a JSON report to stdout. Exit 0 when nothing blocks, 1 when a
blocking finding exists, 2 when the input is not a usable diff.
"""

from __future__ import annotations

import json
import re
import sys

SECRET = re.compile(r"(?i)\b(password|secret|token|api_key)\s*=\s*[\"'][^\"']{8,}[\"']")
AWS_KEY = re.compile(r"AKIA[0-9A-Z]{16}")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
DEBUG = re.compile(r"(\bprint\(|\bconsole\.log\(|\bpdb\.set_trace\(|\bbreakpoint\()")
MARKER = re.compile(r"\b(TODO|FIXME|XXX)\b")
BROAD_EXCEPT = re.compile(r"^\s*except(\s+Exception)?\s*:\s*$")

LARGE = 400


def _is_test(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return (
        "/tests/" in path
        or path.startswith("tests/")
        or name.startswith("test_")
        or name.endswith("_test.py")
        or name == "conftest.py"
    )


def _finding(code: str, severity: str, file: str, line: int, message: str) -> dict:
    return {
        "code": code,
        "severity": severity,
        "file": file,
        "line": line,
        "message": message,
    }


def _classify(path: str, line: int, text: str) -> list[dict]:
    out: list[dict] = []
    if SECRET.search(text) or AWS_KEY.search(text) or PRIVATE_KEY.search(text):
        out.append(_finding("secret", "blocking", path, line, "possible secret in added line"))
    if DEBUG.search(text):
        out.append(_finding("debug_output", "blocking", path, line, "debug output left in added line"))
    if BROAD_EXCEPT.match(text):
        out.append(_finding("broad_except", "warning", path, line, "broad exception handler swallows errors"))
    if MARKER.search(text):
        out.append(_finding("todo", "nit", path, line, "unresolved marker in added line"))
    return out


def review(diff: str) -> dict:
    if "diff --git " not in diff:
        raise ValueError("no file headers")

    findings: list[dict] = []
    files: set[str] = set()
    added = 0
    removed = 0
    source_changed = False
    tests_changed = False

    path = None
    new_line = 0
    old_left = 0
    new_left = 0
    in_hunk = False

    for raw in diff.splitlines():
        if raw.startswith("diff --git "):
            in_hunk = False
            continue
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            if target.startswith("b/"):
                target = target[2:]
            path = target
            files.add(path)
            if path.endswith(".py") and not _is_test(path):
                source_changed = True
            if _is_test(path):
                tests_changed = True
            continue
        if raw.startswith("--- "):
            continue
        if raw.startswith("@@"):
            match = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", raw)
            if not match:
                raise ValueError("bad hunk header")
            new_line = int(match.group(1))
            new_left = int(match.group(2) or "1")
            old_left = 1
            in_hunk = True
            continue
        if not in_hunk or path is None:
            continue
        if raw.startswith("\\"):
            continue
        if raw.startswith("-"):
            removed += 1
            continue
        if raw.startswith("+"):
            added += 1
            if new_left > 0:
                findings.extend(_classify(path, new_line, raw[1:]))
                new_line += 1
                new_left -= 1
            continue
        # context line (leading space) or an empty separator
        if new_left > 0:
            new_line += 1
            new_left -= 1

    if source_changed and not tests_changed:
        changed = sorted(p for p in files if p.endswith(".py") and not _is_test(p))
        findings.append(
            _finding(
                "missing_tests",
                "warning",
                "-",
                0,
                f"source changed without test changes ({len(changed)} files)",
            )
        )

    if added + removed > LARGE:
        findings.append(
            _finding(
                "large_change",
                "warning",
                "-",
                0,
                f"diff is large ({added + removed} changed lines)",
            )
        )

    findings.sort(key=lambda f: (f["file"], f["line"], f["code"]))
    blocking = sum(1 for f in findings if f["severity"] == "blocking")

    return {
        "summary": {
            "files": len(files),
            "added": added,
            "removed": removed,
            "blocking": blocking,
        },
        "findings": findings,
        "status": "blocked" if blocking else "clean",
        "exit": 1 if blocking else 0,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: review.py <diff>", file=sys.stderr)
        return 2
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    try:
        report = review(text)
    except ValueError as exc:
        print(f"invalid diff: {exc}", file=sys.stderr)
        print("null")
        return 2
    print(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
