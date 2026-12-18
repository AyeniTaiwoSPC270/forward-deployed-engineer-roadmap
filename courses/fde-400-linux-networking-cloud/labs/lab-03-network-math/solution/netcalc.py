"""netcalc.py — the arithmetic behind an address, a subnet and a route."""

from __future__ import annotations


def _check_prefix(prefix: int) -> int:
    if isinstance(prefix, bool) or not isinstance(prefix, int):
        raise ValueError("prefix must be an integer")
    if not 0 <= prefix <= 32:
        raise ValueError("prefix must be between 0 and 32")
    return prefix


def ip_to_int(ip: str) -> int:
    if not isinstance(ip, str):
        raise ValueError("ip must be a string")
    parts = ip.split(".")
    if len(parts) != 4:
        raise ValueError(f"not an IPv4 address: {ip!r}")
    value = 0
    for part in parts:
        if not part.isdigit():
            raise ValueError(f"not an IPv4 address: {ip!r}")
        number = int(part)
        if not 0 <= number <= 255:
            raise ValueError(f"octet out of range in {ip!r}")
        value = (value << 8) | number
    return value


def int_to_ip(value: int) -> str:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 0xFFFFFFFF:
        raise ValueError("value must be an integer between 0 and 2**32-1")
    return ".".join(str((value >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def valid_ipv4(ip: str) -> bool:
    try:
        ip_to_int(ip)
    except ValueError:
        return False
    return True


def prefix_to_mask(prefix: int) -> str:
    _check_prefix(prefix)
    bits = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF if prefix else 0
    return int_to_ip(bits)


def mask_to_prefix(mask: str) -> int:
    value = ip_to_int(mask)
    bits = f"{value:032b}"
    if "01" in bits:
        raise ValueError(f"mask is not contiguous: {mask!r}")
    return bits.count("1")


def network_address(ip: str, prefix: int) -> str:
    _check_prefix(prefix)
    bits = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF if prefix else 0
    return int_to_ip(ip_to_int(ip) & bits)


def broadcast_address(ip: str, prefix: int) -> str:
    _check_prefix(prefix)
    host_bits = 32 - prefix
    network = ip_to_int(network_address(ip, prefix))
    return int_to_ip(network | ((1 << host_bits) - 1))


def usable_hosts(prefix: int) -> int:
    _check_prefix(prefix)
    if prefix == 32:
        return 1
    if prefix == 31:
        return 2
    return (1 << (32 - prefix)) - 2


def parse_cidr(cidr: str) -> tuple[str, int]:
    if not isinstance(cidr, str) or "/" not in cidr:
        raise ValueError(f"not a CIDR: {cidr!r}")
    address, _, size = cidr.partition("/")
    if not size.isdigit():
        raise ValueError(f"not a CIDR: {cidr!r}")
    prefix = _check_prefix(int(size))
    network = network_address(address, prefix)
    if network != address:
        raise ValueError(f"host bits are set in {cidr!r}")
    return network, prefix


def in_subnet(ip: str, cidr: str) -> bool:
    network, prefix = parse_cidr(cidr)
    bits = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF if prefix else 0
    return (ip_to_int(ip) & bits) == (ip_to_int(network) & bits)


def overlaps(left: str, right: str) -> bool:
    _, left_prefix = parse_cidr(left)
    _, right_prefix = parse_cidr(right)
    prefix = min(left_prefix, right_prefix)
    return network_address(left.split("/")[0], prefix) == network_address(right.split("/")[0], prefix)


def longest_prefix_route(ip: str, routes) -> str | None:
    if not isinstance(routes, (list, tuple)):
        raise ValueError("routes must be a list of CIDRs")
    best: str | None = None
    best_prefix = -1
    for route in routes:
        network, prefix = parse_cidr(route)
        if in_subnet(ip, route) and prefix > best_prefix:
            best = route
            best_prefix = prefix
    return best


def next_free_address(cidr: str, used) -> str:
    network, prefix = parse_cidr(cidr)
    first = ip_to_int(network) + (1 if prefix <= 30 else 0)
    last = ip_to_int(broadcast_address(network, prefix)) - (1 if prefix <= 30 else 0)
    taken = {ip_to_int(ip) for ip in used}
    for value in range(first, last + 1):
        if value not in taken:
            return int_to_ip(value)
    raise ValueError(f"no free address in {cidr}")
