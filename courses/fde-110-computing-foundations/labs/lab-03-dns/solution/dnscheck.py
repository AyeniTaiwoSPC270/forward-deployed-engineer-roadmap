#!/usr/bin/env python3
"""dnscheck.py — lint a simplified DNS zone file."""

import json
import sys
from pathlib import Path


def fail(message: str, code: int):
    print(message, file=sys.stderr)
    sys.exit(code)


def normalise(name: str, origin: str) -> str:
    name = name.strip().lower()
    if name == "@":
        return origin
    if name.endswith("."):
        return name
    return f"{name}.{origin}"


def parse(path: Path, origin_holder):
    records = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.split(";")[0].split("#")[0].strip()
        if not line:
            continue
        if line.lower().startswith("$origin"):
            parts = line.split()
            if len(parts) >= 2:
                value = parts[1].lower()
                origin_holder[0] = value if value.endswith(".") else value + "."
            continue
        parts = line.split()
        if len(parts) < 5:
            records.append({"line": number, "raw": raw, "broken": True})
            continue
        owner = normalise(parts[0], origin_holder[0])
        rtype = parts[3].upper()
        value = " ".join(parts[4:])
        records.append(
            {"line": number, "owner": owner, "type": rtype, "value": value, "broken": False}
        )
    return records


def is_ipv4(text: str) -> bool:
    parts = text.split(".")
    if len(parts) != 4:
        return False
    return all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)


def target_of(record):
    if record["type"] == "MX":
        return record["value"].split()[-1]
    if record["type"] == "NS":
        return record["value"].split()[-1]
    return None


def main(argv) -> int:
    if len(argv) < 2:
        fail("usage: dnscheck.py <zonefile>", 64)
    path = Path(argv[1])
    if not path.is_file():
        fail(f"no such zone file: {path}", 66)

    origin_holder = [""]
    records = parse(path, origin_holder)
    origin = origin_holder[0]
    issues = []

    def add(line, name, kind, detail):
        issues.append({"line": line, "name": name, "kind": kind, "detail": detail})

    by_owner = {}
    for record in records:
        if record["broken"]:
            add(record["line"], "", "parse_error", "expected: name ttl class type value")
            continue
        by_owner.setdefault(record["owner"], []).append(record)

    seen = set()
    for record in records:
        if record["broken"]:
            continue
        key = (record["owner"], record["type"], record["value"])
        if key in seen:
            add(record["line"], record["owner"], "duplicate", "identical record already defined")
        seen.add(key)

        if record["type"] not in {"A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA"}:
            add(record["line"], record["owner"], "unknown_type", record["type"])
        if record["type"] == "A" and not is_ipv4(record["value"]):
            add(record["line"], record["owner"], "bad_a", record["value"])

    for owner, recs in by_owner.items():
        types = [r["type"] for r in recs]
        if "CNAME" in types:
            first = next(r for r in recs if r["type"] == "CNAME")
            if owner == origin and origin:
                add(first["line"], owner, "cname_at_apex", "CNAME at the zone apex is not allowed")
            others = [r for r in recs if r["type"] != "CNAME"]
            duplicate_cnames = [r for r in recs if r["type"] == "CNAME" and r is not first]
            if others or duplicate_cnames:
                add(
                    first["line"],
                    owner,
                    "cname_conflict",
                    "a CNAME must be the only record at its name",
                )

    # CNAME loops: walk from each owner until a name repeats or the chain ends.
    link = {}
    for owner, recs in by_owner.items():
        cnames = [r for r in recs if r["type"] == "CNAME"]
        if cnames:
            link[owner] = normalise(cnames[0]["value"], origin)

    for owner in sorted(link):
        seen_names = []
        current = owner
        while current in link and current not in seen_names:
            seen_names.append(current)
            current = link[current]
            if current == owner:
                break
        if current in seen_names:
            add(
                by_owner[owner][0]["line"],
                owner,
                "cname_loop",
                " -> ".join(seen_names + [current]),
            )

    for record in records:
        if record["broken"] or record["type"] not in {"MX", "NS"}:
            continue
        target = normalise(target_of(record), origin)
        target_recs = by_owner.get(target, [])
        if not any(r["type"] in {"A", "AAAA", "CNAME"} for r in target_recs):
            add(
                record["line"],
                record["owner"],
                "missing_target",
                f"{record['type']} target {target} has no address record",
            )

    if origin and not any(r.get("type") == "NS" and r["owner"] == origin for r in records):
        add(0, origin, "no_ns", "zone has no NS record at the apex")

    issues.sort(key=lambda i: (i["line"], i["kind"], i["name"]))
    result = {"records": len([r for r in records]), "ok": not issues, "issues": issues}
    print(json.dumps(result))
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
