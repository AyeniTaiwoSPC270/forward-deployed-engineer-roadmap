# How this lab manual works

## What you are building

Six standard-library modules that implement the mechanisms in the book. The deliverable is not a toy: each one encodes a rule you will otherwise get wrong in production.

- **Lab 1 — Signing.** HMAC over timestamp and raw body, constant-time verify, replay window.
- **Lab 2 — OAuth PKCE.** Verifier, S256 challenge, authorize URL, callback, token form, expiry skew.
- **Lab 3 — Events.** Validation, claim/release idempotency, ordering, deduplication.
- **Lab 4 — Retry.** Classification, `Retry-After`, full-jitter backoff, attempt cap.
- **Lab 5 — Queue.** Visibility timeout, attempts, ack/nack, dead letters, stats.
- **Lab 6 — Resilience.** Token bucket and a three-state circuit breaker with an injected clock.

125 hidden tests across the six. All offline, all deterministic.

## The rules

1. **Fixed interface.** The hidden tests import your module and call the names in each `lab.md`. A correct behaviour with a different name scores zero.
2. **Validate the boundary.** Bad input raises `ValueError` naming the argument. Booleans are not integers.
3. **No network, no wall clock.** Inject `now` and seeds. A test that depends on the real time is a flake.
4. **No third-party libraries.** `hashlib`, `hmac`, `secrets`, `random`, `base64`, `urllib` are enough.
5. **Do not edit the tests.** Build in `solution/`, copy to `submission/`.

## Running

```bash
rm -rf submission && cp -r solution submission
python -m pytest tests/ -q -p no:cacheprovider
```

## Marking

| Component | Weight | Evidence |
|---|---|---|
| Hidden tests | 40% | All green is full marks; 70% passes |
| Failure memo | 25% | One page: what each mechanism protects against, and its residual risk |
| Incident drill | 15% | Replay a duplicate webhook and a stale signature; show the logs |
| Code review | 10% | Names, validation, no hidden clock, no secret in logs |
| Public artefact | 10% | One lab published with a README and a threat note |

## What "done" looks like

- Tests green.
- You can explain, for each lab, the failure it prevents and the failure it does not.
- You have replayed a duplicate delivery and shown it is harmless.
- No secret appears in any log line you produced.
- One lab has a one-page threat note a client could read.
