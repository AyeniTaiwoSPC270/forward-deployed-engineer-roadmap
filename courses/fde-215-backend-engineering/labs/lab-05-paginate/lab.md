# Lab 5 — Keyset pagination

**5 hours · 27 hidden tests · pass 70**

## Goal

Build `paginate.py`: one page of rows, newest first, plus an opaque cursor for the next page. Offset pagination (`?page=3`) is the version everyone writes first and the version that shows duplicates and skips rows when data changes underneath it. Keyset pagination is what you ship.

## Required interface

```
python paginate.py <input.json>
```

```json
{"rows": [{"id": 5, "created_at": "2026-01-05T00:00:00Z", "title": "five"}],
 "limit": 2,
 "cursor": null}
```

stdout:

```json
{"items": [ {...}, {...} ], "next": "eyJpIjo0LCJ0IjoiMjAyNi0wMS0wNFQwMDowMDowMFoifQ", "has_more": true}
```

Last page: `"next": null, "has_more": false`. Exit `0` for any page; `64` usage; `65` bad input.

## The rules

1. **Sort by `(created_at, id)` descending.** String comparison on `created_at` — the fixture timestamps are ISO-8601 in `Z`, so lexical order is chronological order. `id` breaks ties, and it must, or a tie that straddles a page boundary loses rows.
2. **The cursor is the last row you returned**, encoded: `base64url` (no padding) of `{"i": <id>, "t": <created_at>}` with sorted keys and no spaces.
3. **The next page is strictly after the cursor** in that sort order: `created_at < t`, or `created_at == t and id < i`. Strictly — the cursor row itself never reappears.
4. **Opaque to the client.** The client sends back exactly what you gave it; it does not parse it, and you may change its shape later. That is the whole reason it is base64, not two query parameters.
5. **`has_more` is not `len(items) == limit`.** Prove it by looking one row past the page. Exact-page-size with nothing behind it is `has_more: false, next: null`.
6. **`limit` is an integer in `1..100`.** `0`, `-1`, `101`, `"2"`, and `true` are all `65`.
7. **Rows are sorted by you**, whatever order they arrive in. Assume the input is unsorted; it usually is.
8. **Cursor failures are `65`, never an empty page.** A truncated, tampered, or foreign cursor is a client error, not "no results".

:::box warn "Why `limit + 1`"
You need to know whether a next page exists without a second `COUNT(*)` query. Read `limit + 1` rows, return `limit`, and `has_more` is "did the extra row arrive". The tests exercise the exact-page-size case because `len(page) == limit → has_more` is the naive rule and it is wrong on the last page.
:::

:::practice "Break it deliberately"
Change the filter from `<` to `<=` and run the walk test: the cursor row comes back twice. Then switch the tie-breaker off and run the tie-split test: a row vanishes. Both bugs are invisible with one page of data and both are catastrophic at page 40, which is why the walk test exists.
:::

## Bad input (`65`)

- `rows` not a list, or a row that is not an object;
- a row without an integer `id` (`"7"` is not an id) or without a string `created_at`;
- `limit` missing, not an integer, out of range, or a bool;
- `cursor` present but not a string, not base64url, not JSON, or missing `t`/`i` with the right types.

## Definition of done

- 27 tests green.
- You can decode your own cursor by hand and say which row it points at.
- You can explain, in two sentences, why offset pagination duplicates rows under concurrent inserts and keyset does not.

## Solution notes

The reference filters the sorted list against the boundary before slicing, so `has_more` is one comparison against `len(ordered)` and no extra bookkeeping. `base64.urlsafe_b64encode(...).rstrip("=")` for writing, and padding restored on read — the padding is not part of the contract, so accept both and emit neither.
