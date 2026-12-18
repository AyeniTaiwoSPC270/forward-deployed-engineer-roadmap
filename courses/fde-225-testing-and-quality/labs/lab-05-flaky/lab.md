# Lab 5 — A flake analyser and a quarantine ledger

**5 hours · 29 hidden tests · pass 70**

## Goal

Build `flaky.py`: repeat a test often enough to expose instability, classify a failure message into the taxonomy from Chapter 9, and keep a quarantine ledger with owners and expiry dates so nothing is quietly forgotten.

## Required interface

```python
def repeat(fn, n: int) -> dict
def classify(text: str) -> str
class Quarantine:
    def add(self, test_id: str, reason: str, ticket: str, days: int = 14) -> None
    def release(self, test_id: str) -> bool
    def expired(self, today: str) -> list[str]
    def summary(self, today: str) -> dict
```

### `repeat`

Calls `fn()` `n` times, catching `Exception` (not `BaseException`). Returns:

```json
{"runs": 50, "failures": 3, "flaky": true, "first_error": "TimeoutError: slow"}
```

- `flaky` is true when `0 < failures < runs`.
- `first_error` is `"<TypeName>: <message>"` of the first failure, or `null`.
- `n < 1` raises `ValueError("n must be >= 1")`.

### `classify`

Case-insensitive keyword match over the text, returning the first category in this precedence order:

| category | matches when the text contains |
|---|---|
| `network` | `connectionerror`, `timeout`, `econnrefused`, `503`, `429`, `dns` |
| `resource` | `too many open files`, `enospc`, `memoryerror`, `disk full` |
| `async` | `thread`, `race`, `eventually`, `not yet`, `wait` |
| `time` | `timezone`, `utc`, `midnight`, `23:59`, `freeze_time` |
| `random` | `random`, `pythonhashseed`, `uuid`, `seed` |
| `order` | `in isolation`, `previous test`, `polluted`, `order` |

Anything else is `"unknown"`. Empty or non-string input is `"unknown"`.

Careful: `"order"` appears inside `"border"`, `"reorder"`, `"in order to"`. Match it as a **word** (`order` surrounded by non-letters). The other keywords match as substrings.

### `Quarantine`

Stores `{test_id: {"reason", "ticket", "days", "added"}}` with `added` taken from the current UTC date (`%Y-%m-%d`).

- `add` on an existing id raises `ValueError("duplicate test: 'x'")`; `days < 1` raises `ValueError("days must be >= 1")`; empty reason or ticket raises `ValueError` naming the field.
- `release` removes and returns `True`, or returns `False` if absent.
- `expired(today)` returns the ids whose age in days is **greater than or equal to** `days`, sorted. `today` is `YYYY-MM-DD`; a malformed value raises `ValueError("invalid today")`.
- `summary(today)` returns `{"total": n, "active": a, "expired": e}`, where `total` counts every entry, `expired` counts those in `expired(today)`.

## What the hidden tests check

- `repeat` with zero, some, and all failures; `first_error` format; the `n` guard.
- Each classifier category, precedence when several keywords appear, word-boundary `order`, and unknown input.
- Duplicate ids, invalid days, empty reason/ticket.
- `release` truthiness and idempotence.
- Expiry at exactly the boundary, sorting, and the future-date rejection.
- `summary` arithmetic.

:::terminal
$ python -c "import flaky; print(flaky.classify('Timeout after 5s'))"
$ python -m pytest tests/ -q
:::
