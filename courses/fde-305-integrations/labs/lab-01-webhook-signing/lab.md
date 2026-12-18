# Lab 1 — Webhook signing

**3 hours · 21 hidden tests · pass 70**

Build `signing.py`: HMAC-SHA256 signatures over `timestamp.body`, a header parser, and a verifier that rejects tampering and replays.

## Interface

```python
def signature(secret, timestamp, body) -> str
def header(secret, timestamp, body) -> str
def parse_header(value) -> tuple[int, str]
def verify(secret, header_value, body, now, tolerance=300) -> bool
```

## Rules

- The signed message is `str(timestamp) + "." + body`, body as UTF-8 bytes. `signature` returns lowercase hex; `header` returns `t=<timestamp>,v1=<hex>`.
- `parse_header` accepts the two fields in any order, rejects anything malformed, and raises `ValueError`.
- `verify` returns `False` for a malformed header, a bad signature, or `abs(now - timestamp) > tolerance`; uses `hmac.compare_digest`; raises only for an invalid tolerance or non-integer `now`.
- Secret must be non-empty; timestamp a non-negative integer; body `str` or `bytes`; booleans rejected.

## Tests check

Determinism, sensitivity to body/timestamp/secret, bytes equivalence, header round-trip, field order, malformed headers, tampered body, wrong secret, stale and future timestamps, exact tolerance boundary.

:::checklist
- I verify before parsing JSON.
- I compare in constant time.
- I know why the timestamp is inside the signature.
:::
