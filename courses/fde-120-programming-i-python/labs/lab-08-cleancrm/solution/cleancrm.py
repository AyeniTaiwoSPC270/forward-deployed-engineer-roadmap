"""Solution for FDE-120 Lab 8 — cleancrm.py."""

import argparse
import csv
import re
import sys
from pathlib import Path

HEADER = ["name", "email", "phone", "company"]
OUT_HEADER = ["email", "name", "phone", "company"]
REJECT_HEADER = ["row", "reason", "name", "email", "phone", "company"]

EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$")
DIGITS_RE = re.compile(r"\D+")


class CrmError(Exception):
    pass


def clean_name(raw: str) -> str:
    return " ".join((raw or "").split())


def clean_email(raw: str) -> str:
    value = (raw or "").strip().lower()
    if not EMAIL_RE.match(value):
        raise ValueError("invalid email")
    return value


def clean_phone(raw: str) -> str:
    value = (raw or "").strip()
    plus = value.startswith("+")
    digits = DIGITS_RE.sub("", value)
    if plus:
        if not 8 <= len(digits) <= 15:
            raise ValueError("invalid phone")
        return "+" + digits
    if len(digits) == 10:
        return "+1" + digits
    if len(digits) == 11 and digits.startswith("1"):
        return "+" + digits
    raise ValueError("invalid phone")


def clean_company(raw: str) -> str:
    return " ".join((raw or "").split())


def clean_row(row: dict) -> dict:
    name = clean_name(row.get("name"))
    if len(name) < 2:
        raise ValueError("missing name")
    return {
        "email": clean_email(row.get("email")),
        "name": name,
        "phone": clean_phone(row.get("phone")),
        "company": clean_company(row.get("company")),
    }


def process(path: Path) -> tuple[list[dict], list[dict], int]:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise CrmError("empty file")
        missing = [col for col in HEADER if col not in reader.fieldnames]
        if missing:
            raise CrmError(f"missing column {missing[0]}")
        accepted: list[dict] = []
        rejected: list[dict] = []
        seen: set[str] = set()
        duplicates = 0
        for number, row in enumerate(reader, start=2):
            try:
                contact = clean_row(row)
            except ValueError as exc:
                rejected.append({"row": number, "reason": str(exc),
                                 "name": row.get("name", ""), "email": row.get("email", ""),
                                 "phone": row.get("phone", ""), "company": row.get("company", "")})
                continue
            if contact["email"] in seen:
                duplicates += 1
                rejected.append({"row": number, "reason": "duplicate", **{
                    "name": row.get("name", ""), "email": contact["email"],
                    "phone": row.get("phone", ""), "company": row.get("company", "")}})
                continue
            seen.add(contact["email"])
            accepted.append(contact)
    if not accepted and not rejected:
        raise CrmError("no rows")
    return accepted, rejected, duplicates


def write_csv(path: Path, header: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cleancrm")
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("."))
    args = parser.parse_args(argv)

    try:
        accepted, rejected, duplicates = process(args.csv)
    except FileNotFoundError:
        print(f"cleancrm: no such file: {args.csv}", file=sys.stderr)
        return 66
    except CrmError as exc:
        print(f"cleancrm: {exc}", file=sys.stderr)
        return 65

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "contacts.csv", OUT_HEADER, accepted)
    write_csv(args.out_dir / "rejects.csv", REJECT_HEADER, rejected)

    print(f"rows: {len(accepted) + len(rejected)}")
    print(f"accepted: {len(accepted)}")
    print(f"rejected: {len(rejected)}")
    print(f"duplicates: {duplicates}")
    print(f"wrote contacts.csv, rejects.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
