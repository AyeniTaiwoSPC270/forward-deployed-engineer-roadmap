"""doccheck.py — check a repository's documentation for the failures that matter.

Usage: python doccheck.py <repo>
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
ADR_NAME = re.compile(r"^\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
HEADING = re.compile(r"^#{1,6}\s+(.*)$")

REQUIRED = ["quick start", "tests", "deploy", "configuration"]
ADR_REQUIRED = ["context", "decision", "consequences"]


def _finding(code, severity, file, line, message):
    return {"code": code, "severity": severity, "file": file, "line": line, "message": message}


def _headings(lines):
    """Return [(lineno, text)] for headings outside fenced code blocks."""
    out = []
    fenced = False
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = HEADING.match(line)
        if match:
            out.append((number, match.group(1).strip().lower()))
    return out


def _links(lines, base):
    out = []
    fenced = False
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        for target in LINK.findall(line):
            out.append((number, target))
    return out


def _relative(target: str) -> bool:
    return not (
        target.startswith(("http://", "https://", "mailto:", "#", "/"))
    )


def check(root: Path) -> dict:
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")

    findings = []
    files = sorted(p for p in root.rglob("*.md") if p.is_file())
    readme = root / "README.md"
    checked_links = 0

    if not readme.exists():
        findings.append(_finding("missing_readme", "blocking", "README.md", 0, "no README.md at repository root"))
    else:
        text = readme.read_text(encoding="utf-8")
        lines = text.splitlines()
        found = {h for _, h in _headings(lines)}
        for section in REQUIRED:
            if not any(section in heading for heading in found):
                findings.append(
                    _finding(
                        "missing_section",
                        "warning",
                        "README.md",
                        0,
                        f"README has no '{section.title()}' section",
                    )
                )

    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        relative = path.relative_to(root).as_posix()

        for number, target in _links(lines, path.parent):
            if not _relative(target):
                continue
            checked_links += 1
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            resolved = (path.parent / clean).resolve()
            if not resolved.exists():
                findings.append(
                    _finding("broken_link", "blocking", relative, number, f"link target does not exist: {clean}")
                )

    adr_dir = root / "docs" / "adr"
    if adr_dir.is_dir():
        for path in sorted(adr_dir.glob("*.md")):
            relative = path.relative_to(root).as_posix()
            if not ADR_NAME.match(path.name):
                findings.append(
                    _finding(
                        "bad_adr_name",
                        "warning",
                        relative,
                        0,
                        "ADR names must look like 0007-short-title.md",
                    )
                )
                continue
            found = {h for _, h in _headings(path.read_text(encoding="utf-8").splitlines())}
            for heading in ADR_REQUIRED:
                if not any(heading in h for h in found):
                    findings.append(
                        _finding(
                            "adr_missing_heading",
                            "warning",
                            relative,
                            0,
                            f"ADR has no '{heading.title()}' section",
                        )
                    )

    findings.sort(key=lambda f: (f["file"], f["line"], f["code"]))
    blocking = sum(1 for f in findings if f["severity"] == "blocking")

    return {
        "summary": {"files": len(files), "checked_links": checked_links, "blocking": blocking},
        "findings": findings,
        "status": "blocked" if blocking else "clean",
        "exit": 1 if blocking else 0,
    }


def main(argv):
    if len(argv) != 2:
        print("usage: doccheck.py <repo>", file=sys.stderr)
        print("null")
        return 2
    try:
        report = check(Path(argv[1]))
    except (OSError, ValueError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        print("null")
        return 2
    print(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
