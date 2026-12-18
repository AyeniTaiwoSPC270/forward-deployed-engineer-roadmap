"""notes.py — turn conventional commits into a version bump and a changelog.

Usage: python notes.py commits.json
"""

from __future__ import annotations

import json
import re
import sys

HEADER = re.compile(r"^([a-z]+)(?:\(([^)]+)\))?(!)?: (.+)$")
BREAKING_BODY = re.compile(r"^BREAKING[ -]CHANGE:", re.MULTILINE)
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")

TYPES = {
    "feat": "Features",
    "fix": "Bug fixes",
    "perf": "Performance",
    "refactor": "Refactoring",
    "docs": "Documentation",
    "test": "Tests",
    "build": "Build",
    "ci": "CI",
    "chore": "Chores",
    "revert": "Reverts",
}
ORDER = ["breaking"] + list(TYPES)


class InputError(Exception):
    pass


def _bump(previous: str, commits: list[dict]) -> tuple[str, str]:
    match = SEMVER.match(previous)
    if not match:
        raise InputError(f"bad previous_version: {previous}")
    major, minor, patch = (int(g) for g in match.groups())

    breaking = any(c["breaking"] for c in commits)
    feature = any(c["type"] == "feat" for c in commits)

    if breaking:
        return f"{major + 1}.0.0", "major"
    if feature:
        return f"{major}.{minor + 1}.0", "minor"
    return f"{major}.{minor}.{patch + 1}", "patch"


def build(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise InputError("payload must be an object")
    previous = payload.get("previous_version")
    if not isinstance(previous, str):
        raise InputError("missing previous_version")
    raw = payload.get("commits")
    if not isinstance(raw, list):
        raise InputError("missing commits list")

    parsed: list[dict] = []
    skipped: list[dict] = []

    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise InputError(f"commit {index} is not an object")
        commit_hash = item.get("hash")
        subject = item.get("subject")
        if not isinstance(commit_hash, str) or not commit_hash:
            raise InputError(f"commit {index} missing hash")
        if not isinstance(subject, str):
            raise InputError(f"commit {index} missing subject")
        body = item.get("body") or ""
        if not isinstance(body, str):
            raise InputError(f"commit {index} has a non-string body")

        header = HEADER.match(subject)
        if not header:
            skipped.append({"hash": commit_hash, "subject": subject, "reason": "not a conventional commit"})
            continue
        kind, scope, bang, description = header.groups()
        if kind not in TYPES:
            skipped.append({"hash": commit_hash, "subject": subject, "reason": f"unknown type: {kind}"})
            continue
        breaking = bool(bang) or bool(BREAKING_BODY.search(body))
        parsed.append(
            {
                "hash": commit_hash,
                "type": kind,
                "scope": scope,
                "description": description.strip(),
                "breaking": breaking,
            }
        )

    next_version, bump = _bump(previous, parsed)

    sections: dict[str, list[dict]] = {key: [] for key in ORDER}
    for commit in parsed:
        key = "breaking" if commit["breaking"] else commit["type"]
        sections[key].append(
            {
                "hash": commit["hash"],
                "scope": commit["scope"],
                "description": commit["description"],
                "breaking": commit["breaking"],
            }
        )

    lines = [f"## {next_version}", ""]
    titles = {"breaking": "Breaking", **TYPES}
    for key in ORDER:
        entries = sections[key]
        if not entries:
            continue
        lines.extend([f"### {titles[key]}", ""])
        for entry in entries:
            prefix = f"**{entry['scope']}**: " if entry["scope"] else ""
            lines.append(f"- {prefix}{entry['description']} (`{entry['hash']}`)")
        lines.append("")
    changelog = "\n".join(lines).rstrip() + "\n"

    return {
        "version": {"previous": previous, "next": next_version, "bump": bump},
        "sections": sections,
        "changelog": changelog,
        "skipped": skipped,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: notes.py <commits.json>", file=sys.stderr)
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
        report = build(payload)
    except InputError as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
