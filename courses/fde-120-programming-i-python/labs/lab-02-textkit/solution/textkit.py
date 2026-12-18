"""Solution for FDE-120 Lab 2 — textkit.py."""

import argparse
import json
import re
import sys
import textwrap
import unicodedata
from pathlib import Path

NON_ALNUM = re.compile(r"[^a-z0-9]+")


def fold(text: str) -> str:
    """Fold accents to ASCII where Unicode can decompose them."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def slug(text: str) -> str:
    return NON_ALNUM.sub("-", fold(text).lower()).strip("-")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def stats(text: str) -> dict:
    words = text.split()
    unique = {w.lower().strip(".,!?;:\"'()") for w in words}
    longest = max(words, key=len) if words else ""
    letters = sum(len(w) for w in words)
    return {
        "chars": len(text),
        "lines": len(text.splitlines()),
        "words": len(words),
        "unique_words": len(unique - {""}),
        "longest_word": longest,
        "mean_word_length": round(letters / len(words), 2) if words else 0.0,
        "replacement_chars": text.count("\ufffd"),
    }


def cmd_slug(args) -> int:
    print(slug(args.text))
    return 0


def cmd_fold(args) -> int:
    path = Path(args.path)
    if not path.is_file():
        print(f"textkit: no such file: {path}", file=sys.stderr)
        return 66
    rows = []
    for number, line in enumerate(read(path).splitlines(), start=1):
        if not line.strip():
            continue
        rows.append({"line": number, "original": line, "folded": fold(line)})
    print(json.dumps({"count": len(rows), "lines": rows}, indent=2, ensure_ascii=False))
    return 0


def cmd_stats(args) -> int:
    path = Path(args.path)
    if not path.is_file():
        print(f"textkit: no such file: {path}", file=sys.stderr)
        return 66
    print(json.dumps(stats(read(path)), indent=2, sort_keys=True, ensure_ascii=False))
    return 0


def cmd_wrap(args) -> int:
    if args.width < 10:
        print("textkit: width must be at least 10", file=sys.stderr)
        return 64
    path = Path(args.path)
    if not path.is_file():
        print(f"textkit: no such file: {path}", file=sys.stderr)
        return 66
    text = " ".join(read(path).split())
    if not text:
        return 0
    print(textwrap.fill(text, width=args.width))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="textkit")
    sub = parser.add_subparsers(dest="command", required=True)

    p_slug = sub.add_parser("slug", help="print an ASCII slug for a string")
    p_slug.add_argument("text")
    p_slug.set_defaults(func=cmd_slug)

    p_fold = sub.add_parser("fold", help="fold accents in a file, one JSON row per line")
    p_fold.add_argument("path")
    p_fold.set_defaults(func=cmd_fold)

    p_stats = sub.add_parser("stats", help="word and line statistics as JSON")
    p_stats.add_argument("path")
    p_stats.set_defaults(func=cmd_stats)

    p_wrap = sub.add_parser("wrap", help="reflow a file to a width")
    p_wrap.add_argument("width", type=int)
    p_wrap.add_argument("path")
    p_wrap.set_defaults(func=cmd_wrap)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
