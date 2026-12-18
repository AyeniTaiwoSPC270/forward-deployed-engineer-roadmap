# Lab 7 — Decide what the cache does

**4 hours · 18 hidden tests · pass 70**

## Goal

Build `cache.py`: given a response's `Cache-Control`, its age, whether it has a validator, and the request's cache mode, decide whether the browser uses the stored copy, revalidates it, or fetches.

## Required interface

```
python cache.py <input.json>
```

```json
{"cache_control": "max-age=60, no-cache", "age": 30, "has_etag": true, "request_cache": "default"}
```

Output: `{"fresh": bool, "action": "use"|"revalidate"|"fetch", "reason": "...", "max_age": 60|null}`.

Decision order:

1. `request_cache` `reload` or `no-store` → `fetch`.
2. `request_cache` `force-cache` → `use`.
3. `no-store` directive → `fetch`.
4. `no-cache` → `revalidate` if `has_etag`, else `fetch`.
5. `max-age` present and `age < max-age` → `use`.
6. Otherwise `revalidate` if `has_etag`, else `fetch`.

## Rules

- Directives are case-insensitive; whitespace is ignored; `max-age="120"` is accepted.
- `fresh` is true only for `use`.
- `max_age` is the parsed number, or null when absent.
- Exit `0` ok, `64` usage, `65` bad input.

## Errors

Missing args → 64. Non-string `cache_control`, negative or non-integer `age`, non-boolean `has_etag`, unsupported `request_cache`, non-integer `max-age` → 65.

## Acceptance criteria

1. Fresh within `max-age`; stale at exactly `max-age`.
2. Stale with a validator revalidates; without one, fetches.
3. `no-store` always fetches, even with a long `max-age`.
4. `no-cache` revalidates when possible.
5. Case-insensitivity and quoted values parse correctly.
6. `reload` forces a fetch; `force-cache` uses the store.
7. Exit codes exact.

## Marking

Freshness 25 · validators 20 · `no-store`/`no-cache` 25 · request modes 15 · validation 15.

## Hint ladder

1. Parse `Cache-Control` into a dict first: `name=value` or bare flag.
2. Check request modes before response directives.
3. `no-store` before `max-age`.
4. `age < max_age` — equality is stale.
5. Return one dict from each branch with a specific `reason`.
6. `max-age` parse failure is exit 65, not a silent null.

## Fixtures

`fixtures/fresh.json` — a validated asset inside a one-hour `max-age`.

## Professional detail

"Cached" is not a boolean. Fresh, stale-with-validator, stale-without, and no-store are four different round trips, and the reason string is what you paste into a bug report when a user sees yesterday's price.
