"""Command-line interface: python -m logreport <file>."""

import argparse
import json
import sys
from pathlib import Path

from .parser import LogError, load
from .report import Report


def render(report: Report, limit: int) -> str:
    lines = [f"Log report for {report.source or '(stdin)'}"]
    lines.append(
        f"lines: {len(report) + report.malformed}  parsed: {len(report)}  malformed: {report.malformed}"
    )
    for level, count in report.counts().items():
        lines.append(f"{level:<6}{count}")
    lines += ["", f"Error count: {len(report.errors())}", "", f"Top messages ({limit}):"]
    top = report.top_messages(limit)
    lines += [f"  {count:>3}  {message}" for message, count in top] or ["  (none)"]
    lines += ["", "Services:"]
    lines += [f"  {name}: {count}" for name, count in report.services()]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="logreport")
    parser.add_argument("log", type=Path)
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    if args.top < 1:
        parser.error("--top must be at least 1")

    try:
        entries, malformed = load(args.log)
    except FileNotFoundError:
        print(f"logreport: no such file: {args.log}", file=sys.stderr)
        return 66
    except LogError as exc:
        print(f"logreport: {exc}", file=sys.stderr)
        return 65

    report = Report(entries, malformed, args.log.name)
    if args.as_json:
        print(json.dumps(report.as_dict(args.top), indent=2, ensure_ascii=False))
    else:
        print(render(report, args.top))
    return 0
