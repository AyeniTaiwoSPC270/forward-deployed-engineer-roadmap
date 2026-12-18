"""Solution for FDE-120 Lab 5 — dig.py."""

import argparse
import json
import sys
from pathlib import Path


class PathError(Exception):
    pass


def parse_path(path: str) -> list[str]:
    parts = [p for p in path.split(".") if p != ""]
    return parts


def lookup(data, parts: list[str]):
    current = data
    for index, part in enumerate(parts):
        here = ".".join(parts[: index + 1])
        if isinstance(current, dict):
            if part not in current:
                raise PathError(f"no such key: {part} (at {here})")
            current = current[part]
        elif isinstance(current, list):
            if not part.isdigit():
                raise PathError(f"expected an index at {here}, got {part!r}")
            position = int(part)
            if position >= len(current):
                raise PathError(f"index out of range: {position} (at {here}, length {len(current)})")
            current = current[position]
        else:
            raise PathError(f"cannot descend into {type(current).__name__} at {here}")
    return current


def load(path: Path):
    if not path.is_file():
        raise FileNotFoundError(path)
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise PathError(f"invalid json: {exc.msg} at line {exc.lineno} column {exc.colno}") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dig")
    parser.add_argument("file", type=Path)
    parser.add_argument("path", nargs="?", default="")
    parser.add_argument("--default", metavar="VALUE")
    parser.add_argument("--list", action="store_true", dest="as_list")
    args = parser.parse_args(argv)

    try:
        data = load(args.file)
        value = lookup(data, parse_path(args.path))
    except FileNotFoundError:
        print(f"dig: no such file: {args.file}", file=sys.stderr)
        return 66
    except PathError as exc:
        if args.default is not None:
            print(args.default)
            return 0
        print(f"dig: {exc}", file=sys.stderr)
        return 65

    if args.as_list:
        if isinstance(value, dict):
            items = list(value.keys())
        elif isinstance(value, list):
            items = value
        else:
            print(f"dig: cannot list a {type(value).__name__}", file=sys.stderr)
            return 65
        for item in items:
            print(item if isinstance(item, str) else json.dumps(item, ensure_ascii=False))
        return 0

    if isinstance(value, str):
        print(value)
    else:
        print(json.dumps(value, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
