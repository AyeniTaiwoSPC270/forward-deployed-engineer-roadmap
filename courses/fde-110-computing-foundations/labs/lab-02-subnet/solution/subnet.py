#!/usr/bin/env python3
"""subnet.py — IPv4 prefix arithmetic without the ipaddress module."""

import json
import sys

FULL = 0xFFFFFFFF


def fail(message: str) -> "NoReturn":  # noqa: F821 - annotation only
    print(message, file=sys.stderr)
    sys.exit(65)


def parse_ip(text: str) -> int:
    if ":" in text:
        fail(f"not an IPv4 address: {text}")
    parts = text.split(".")
    if len(parts) != 4:
        fail(f"not an IPv4 address: {text}")
    value = 0
    for part in parts:
        if not part.isdigit() or (len(part) > 1 and part[0] == "0" and part != "0"):
            # leading zeros are ambiguous (octal on some systems); reject
            fail(f"not an IPv4 address: {text}")
        octet = int(part)
        if octet > 255:
            fail(f"octet out of range: {text}")
        value = (value << 8) | octet
    return value


def to_ip(value: int) -> str:
    return ".".join(str((value >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def parse_cidr(text: str):
    if text.count("/") != 1:
        fail(f"not a CIDR: {text}")
    addr_text, prefix_text = text.split("/")
    addr = parse_ip(addr_text)
    if not prefix_text.isdigit():
        fail(f"bad prefix: {text}")
    prefix = int(prefix_text)
    if prefix > 32:
        fail(f"prefix out of range: {text}")
    return addr, prefix


def main(argv) -> int:
    if len(argv) < 2:
        fail("usage: subnet.py <cidr> [ip ...]")

    raw = argv[1]
    addr, prefix = parse_cidr(raw)

    extra = []
    for item in argv[2:]:
        extra.append((item, parse_ip(item)))

    mask = (FULL << (32 - prefix)) & FULL
    network = addr & mask
    broadcast = (network | (~mask & FULL)) & FULL

    total = 1 << (32 - prefix)
    if prefix == 32:
        usable = 1
        first = last = network
        broadcast = network
    elif prefix == 31:
        usable = 2
        first = network
        last = broadcast
    else:
        usable = total - 2
        first = network + 1
        last = broadcast - 1

    result = {
        "cidr": raw,
        "prefix": prefix,
        "network": to_ip(network),
        "broadcast": to_ip(broadcast),
        "netmask": to_ip(mask),
        "total_addresses": total,
        "usable_hosts": usable,
        "first_host": to_ip(first),
        "last_host": to_ip(last),
    }

    if extra:
        result["contains"] = {
            text: (parse_ip(text) & mask) == network for text, _ in sorted(extra)
        }

    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
