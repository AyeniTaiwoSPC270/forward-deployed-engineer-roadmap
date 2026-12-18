"""Solution for FDE-120 Lab 4 — parselog.py."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"]
LINE_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s+"
    r"(?P<level>DEBUG|INFO|WARN|ERROR)\s+"
    r"(?P<service>[A-Za-z0-9_.-]+):\s+"
    r"(?P<message>.+)$"
)


class LogError(Exception):
    pass


def parse_line(line: str) -> dict | None:
    match = LINE_RE.match(line.strip())
    if not match:
        return None
    return match.groupdict()


def read(path: Path) -> tuple[list[dict], int]:
    if not path.is_file():
        raise FileNotFoundError(path)
    text = path.read_text(encoding="utf-8", errors="replace")
    entries = []
    malformed = 0
    for raw in text.splitlines():
        if not raw.strip():
            continue
        entry = parse_line(raw)
        if entry is None:
            malformed += 1
        else:
            entries.append(entry)
    if not entries and malformed == 0:
        raise LogError("no log lines")
    return entries, malformed


def top_messages(entries: list[dict], limit: int) -> list[tuple[str, int]]:
    counts = Counter(e["message"].strip() for e in entries if e["level"] in ("WARN", "ERROR"))
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:limit]


def render(path: Path, entries: list[dict], malformed: int, limit: int) -> list[str]:
    levels = Counter(e["level"] for e in entries)
    lines = [
        f"Log report for {path.name}",
        f"lines: {len(entries) + malformed}  parsed: {len(entries)}  malformed: {malformed}",
    ]
    for level in LEVELS:
        lines.append(f"{level:<6}{levels.get(level, 0)}")
    errors = [e for e in entries if e["level"] == "ERROR"]
    lines += ["", f"Error count: {len(errors)}", "", f"Top messages ({limit}):"]
    top = top_messages(entries, limit)
    if not top:
        lines.append("  (none)")
    for message, count in top:
        lines.append(f"  {count:>3}  {message}")
    services = Counter(e["service"] for e in entries)
    lines += ["", "Services:"]
    for service, count in sorted(services.items(), key=lambda p: (-p[1], p[0])):
        lines.append(f"  {service}: {count}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="parselog")
    parser.add_argument("log", type=Path)
    parser.add_argument("--top", type=int, default=3, metavar="N")
    parser.add_argument("--strict", action="store_true", help="fail on malformed lines")
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be at least 1")

    try:
        entries, malformed = read(args.log)
    except FileNotFoundError:
        print(f"parselog: no such file: {args.log}", file=sys.stderr)
        return 66
    except LogError as exc:
        print(f"parselog: {exc}", file=sys.stderr)
        return 65

    if args.strict and malformed:
        print(f"parselog: {malformed} malformed line(s)", file=sys.stderr)
        return 65

    print("\n".join(render(args.log, entries, malformed, args.top)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
