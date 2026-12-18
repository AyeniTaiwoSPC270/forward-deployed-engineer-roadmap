# Lab 3 — Addresses, subnets and routes

**4 hours · 27 hidden tests · pass 70**

Build `netcalc.py`: the arithmetic behind `ip addr`, `ip route` and a VPC design — masks, network and broadcast addresses, containment, overlap, and the route a packet would take.

## Interface

```python
def ip_to_int(ip) -> int
def int_to_ip(value) -> str
def valid_ipv4(ip) -> bool
def prefix_to_mask(prefix) -> str
def mask_to_prefix(mask) -> int
def network_address(ip, prefix) -> str
def broadcast_address(ip, prefix) -> str
def usable_hosts(prefix) -> int
def parse_cidr(cidr) -> tuple[str, int]
def in_subnet(ip, cidr) -> bool
def overlaps(left, right) -> bool
def longest_prefix_route(ip, routes) -> str | None
def next_free_address(cidr, used) -> str
```

## Rules

- Prefixes are integers `0..32`; anything else raises `ValueError`.
- `parse_cidr` rejects a CIDR with host bits set (`10.42.7.19/24`) and returns the network form.
- `usable_hosts` follows the host convention: `/24` is 254, `/31` is 2 (point-to-point), `/32` is 1.
- `longest_prefix_route` returns the most specific matching route, or `None`.
- `next_free_address` skips the network and broadcast addresses for prefixes `/30` and shorter, and raises when the subnet is full.
- IPv4 only. No `ipaddress` module and no third-party libraries.

## Why this lab exists

The four failures in chapter 9 — a missing route, a wrong mask, an overlapping CIDR, a subnet that is too small — are all arithmetic. If you can compute them, you can read a route table without guessing.

## Tests check

Mask and prefix conversion both ways, non-contiguous masks, octet range errors, network and broadcast arithmetic, usable hosts at `/24`, `/31`, `/32`, host bits in a CIDR, containment in both directions, overlap, longest-prefix selection including the default route and the no-route case, and first-free allocation with exhaustion.

:::checklist
- I can convert a mask to a prefix in my head for `/24`, `/16` and `/20`.
- I know why a peering between overlapping CIDRs is refused.
- I can say which route a packet takes, before running anything.
:::
