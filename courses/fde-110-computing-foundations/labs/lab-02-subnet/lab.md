# Lab 2 — Address arithmetic

**Time:** 4 hours · **Weight:** 20% of the lab mark · **Due:** Saturday of week 5

## Goal

Write `subnet.py`, a tool that answers the question every deployment starts with: *which
addresses are in this network, and is this address one of them?*

You may not use Python's `ipaddress` module. The point is to do the arithmetic yourself once —
shift, mask, count — so that the next time a subnet is wrong, you can see which bit is wrong.

## Required interface

```bash
python subnet.py <cidr> [ip ...]
```

`cidr` is dotted-quad IPv4 with a prefix length, e.g. `10.20.30.45/26`. Any additional `ip`
arguments are addresses to test for membership. Output is **one JSON object on stdout**.

```json
{
  "cidr": "10.20.30.45/26",
  "prefix": 26,
  "network": "10.20.30.0",
  "broadcast": "10.20.30.63",
  "netmask": "255.255.255.192",
  "total_addresses": 64,
  "usable_hosts": 62,
  "first_host": "10.20.30.1",
  "last_host": "10.20.30.62",
  "contains": {"10.20.30.70": false, "10.20.30.5": true}
}
```

The `cidr` field echoes the input exactly as given (host bits preserved). Every other field is
computed. `contains` appears only when at least one `ip` argument was given.

### Rules

- `total_addresses` is `2 ** (32 - prefix)`.
- `usable_hosts` is `total_addresses - 2` for prefixes 0–30.
- `/31` has **2** usable hosts and both addresses are usable (RFC 3021 point-to-point). Its
  network, broadcast, first and last addresses are the two addresses themselves.
- `/32` has **1** usable host; network, broadcast, first and last are all that address.
- `first_host` is network + 1 and `last_host` is broadcast - 1, except for `/31` and `/32` as above.
- Membership uses the network mask, so `10.20.30.5/26` and `10.20.30.5` in the same call must agree.

### Errors

Print a one-line message to **stderr**, nothing to stdout, and exit **65** for:

- missing argument;
- an address with the wrong number of octets, a non-numeric octet, or an octet > 255;
- a prefix that is not an integer in 0–255, or greater than 32;
- IPv6 input;
- a non-address `ip` argument.

A prefix like `10.0.0.1/032` is valid input; echo it, compute with 32.

## Example

```bash
$ python subnet.py 192.168.10.130/26 192.168.10.200
{"cidr": "192.168.10.130/26", "prefix": 26, "network": "192.168.10.128", "broadcast": "192.168.10.191", "netmask": "255.255.255.192", "total_addresses": 64, "usable_hosts": 62, "first_host": "192.168.10.129", "last_host": "192.168.10.190", "contains": {"192.168.10.200": false}}
```

## Acceptance criteria

1. Each case above produces the exact numbers.
2. `/31` and `/32` follow the special rules, not the `-2` rule.
3. `0.0.0.0/0` reports 4294967296 total and 4294967294 usable.
4. Errors exit 65 and leave stdout empty.
5. Deterministic JSON key order as shown; `contains` keys sorted.
6. No `ipaddress` import; no third-party packages.

## How it is marked

| Criterion | Points |
|---|---|
| Network, broadcast, netmask, counts correct | 30 |
| `/31`, `/32`, `/0` edge cases | 20 |
| Membership tests agree with the mask | 15 |
| Validation and exit 65 | 20 |
| JSON shape, key order, `contains` only when asked | 10 |
| No `ipaddress`, no dependencies | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Convert to an integer first.** `int.from_bytes(bytes(octets), "big")`, or
   `(a << 24) | (b << 16) | (c << 8) | d`. Everything else is bitwise.
2. **The mask is arithmetic, not a table.** `mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF`.
   A `/0` needs the second `&` or Python's arbitrary precision gives you a negative number.
3. **Network is `addr & mask`; broadcast is `addr | ~mask & 0xFFFFFFFF`.** Host bits in the
   input are ignored by both.
4. **`netmask` is dotted-quad of the mask**, printed as four octets.
5. **Do not build `contains` eagerly.** Add the key only if `argv[2:]` is non-empty, then
   iterate sorted so the output is deterministic.
6. **A prefix of `032` must compare as 32**, but echoing the original string must keep the zero.
   Keep the raw string and the integer separate.

## The professional detail

Every network bug is an off-by-one or an off-by-one-bit. Writing this once means you will never
again wonder whether `10.0.0.0/24` ends at `.254` or `.255`, and you will recognise a bad mask in
a config file at a glance — which is exactly how a misconfigured VPC gets caught before deploy.
