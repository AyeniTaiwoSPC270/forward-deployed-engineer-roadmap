"""Solution for FDE-120 Lab 6 — merge.py."""

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

HEADER = ["email", "name", "signup_date"]
OUT_HEADER = ["email", "name", "sources", "signup_date"]


class MergeError(Exception):
    pass


def normalise(email: str) -> str:
    return email.strip().lower()


def read(path: Path, label: str) -> tuple[list[dict], int]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise MergeError(f"{label}: empty file")
        missing = [col for col in HEADER if col not in reader.fieldnames]
        if missing:
            raise MergeError(f"{label}: missing column {missing[0]}")
        rows, rejected = [], 0
        for number, raw in enumerate(reader, start=2):
            email = normalise(raw["email"] or "")
            if not email:
                rejected += 1
                continue
            try:
                signed = date.fromisoformat((raw["signup_date"] or "").strip())
            except ValueError:
                raise MergeError(f"{label} row {number}: bad date {raw['signup_date']!r}") from None
            rows.append({"email": email, "name": (raw["name"] or "").strip(),
                         "signup_date": signed, "source": label})
        if not rows and not rejected:
            raise MergeError(f"{label}: no rows")
        return rows, rejected


def merge(primary: list[dict], secondary: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for row in primary + secondary:
        groups.setdefault(row["email"], []).append(row)
    merged = []
    for email, rows in groups.items():
        latest = max(rows, key=lambda r: (r["signup_date"], r["source"] == "primary"))
        sources = sorted({r["source"] for r in rows})
        merged.append({
            "email": email,
            "name": latest["name"],
            "sources": "both" if len(sources) > 1 else sources[0],
            "signup_date": min(r["signup_date"] for r in rows).isoformat(),
        })
    merged.sort(key=lambda r: (r["email"], r["name"]))
    return merged


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="merge")
    parser.add_argument("primary", type=Path)
    parser.add_argument("secondary", type=Path)
    parser.add_argument("--out", type=Path, help="write merged CSV here")
    args = parser.parse_args(argv)

    try:
        first, rejected_a = read(args.primary, "primary")
        second, rejected_b = read(args.secondary, "secondary")
    except FileNotFoundError as exc:
        print(f"merge: no such file: {exc.args[0]}", file=sys.stderr)
        return 66
    except MergeError as exc:
        print(f"merge: {exc}", file=sys.stderr)
        return 65

    merged = merge(first, second)
    duplicates = len(first) + len(second) - len(merged)

    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=OUT_HEADER)
            writer.writeheader()
            writer.writerows(merged)
        print(f"primary: {len(first)} rows")
        print(f"secondary: {len(second)} rows")
        print(f"merged: {len(merged)} contacts")
        print(f"duplicates: {duplicates}")
        print(f"rejected: {rejected_a + rejected_b}")
        print(f"wrote {args.out.name}")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=OUT_HEADER, lineterminator="\n")
        writer.writeheader()
        writer.writerows(merged)
    return 0


if __name__ == "__main__":
    sys.exit(main())
