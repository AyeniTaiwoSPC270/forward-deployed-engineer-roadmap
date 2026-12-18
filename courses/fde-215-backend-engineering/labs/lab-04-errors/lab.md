# Lab 4 — Error handlers

**5 hours · 27 hidden tests · pass 70**

## Goal

Build `errors.py`: given a declared exception hierarchy, a set of handlers, and one raised exception, produce the response — status, detail, headers — that a service sends back. The subject is not the JSON. The subject is **dispatch under inheritance**, and the two places clients break: a leaked internal message, and a status code with no required header.

## Required interface

```
python errors.py <input.json>
```

```json
{
  "exceptions": [
    {"name": "AppError", "bases": []},
    {"name": "NotFound", "bases": ["AppError"]}
  ],
  "handlers": [
    {"exception": "AppError", "status": 400, "detail": "Bad request"},
    {"exception": "NotFound", "status": 404, "detail": "Not found"}
  ],
  "raised": {"exception": "NotFound", "message": "ticket 7 missing"}
}
```

stdout:

```json
{"status": 404, "detail": "Not found", "handler": "NotFound",
 "headers": {"Content-Type": "application/json"}}
```

Unhandled or unknown exception — exit `0`:

```json
{"status": 500, "detail": "Internal Server Error", "handler": null,
 "headers": {"Content-Type": "application/json"}}
```

## The rules

1. **Resolve by inheritance order.** Walk the raised class first, then its ancestors **left to right, depth-first, first visit only**; the first class with a handler wins. No handler at all → the generic `500`.
2. **Exact class beats any ancestor**, because it is visited first.
3. **A sibling is not an ancestor.** Raising `Conflict` when only `NotFound` is handled is a `500`.
4. **The generic `500` never contains the exception message.** Not truncated, not prefixed. `handler` is `null`.
5. **`detail`**: the handler's `detail` if given; else the raised `message` if the handler sets `"use_message": true`; else the literal `"Error"`.
6. **Headers** start as `{"Content-Type": "application/json"}`; `401` adds `WWW-Authenticate: Bearer`; `429` adds `Retry-After: 1`; the handler's own `headers` are applied last and may override either.
7. **A `405` handler must supply `Allow`.** If it does not, the handler is misconfigured: exit `65`, print nothing to stdout. This is a boot-time failure, not a request failure — and the test that checks it is the one most people fail by emitting a `405` with no header.

:::box warn "Leaking internals"
A `500` body of `"psycopg: password authentication failed for user 'app'"` is a gift to an attacker and a support ticket for you. Detail belongs in logs with an id; the client gets a generic message and that id. The tests assert the message string appears nowhere in stdout.
:::

:::practice "Write the client report"
For three of these responses, write the line a frontend engineer would need: status, what the user sees, and whether a retry is safe. Notice that `429` with `Retry-After` is the only one that says "try again"; `400` and `404` never do.
:::

## Bad input (`65`)

- `exceptions`/`handlers` not lists; a handler for an undeclared class; two handlers for the same class;
- `bases` naming an undeclared class; an inheritance cycle;
- `status` not an integer in `100..599` (`"404"` and `true` are not statuses);
- headers not a string→string map;
- `raised` missing or without a string `exception`.

## Definition of done

- 27 tests green.
- You can state which handler wins for a class with two parents, and why, without running it.
- You can explain why an unknown exception is a `500` and not a `65`.

## Solution notes

Two depth-first walks, kept separate on purpose: `linearise` returns the dispatch order with a visited set, while `has_cycle` carries the current path as a tuple. Folding cycle detection into the first walk is the natural shortcut, and it silently passes every diamond — because a revisited node is exactly what a visited set is supposed to hide.
