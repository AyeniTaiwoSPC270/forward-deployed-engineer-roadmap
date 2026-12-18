# Lab 1 — The router

**5 hours · 22 hidden tests · pass 70**

## Goal

Build `route.py`: given a list of registered routes and one incoming request, decide which handler owns it — or whether the answer is `404` or `405`. This is the first stage of the request pipeline, and the one whose mistakes look like correct answers.

## Required interface

```
python route.py <input.json>
```

```json
{
  "routes": [
    {"method": "GET", "path": "/tickets/me"},
    {"method": "GET", "path": "/tickets/{id:int}"}
  ],
  "request": {"method": "GET", "path": "/tickets/7"}
}
```

stdout, one JSON object, keys sorted:

```json
{"status": 200, "route": 1, "params": {"id": "7"}}
```

or

```json
{"status": 405, "allow": ["GET", "PATCH"]}
```

or

```json
{"status": 404}
```

Exit `0` for any decision — including `404` and `405`, which are successful runs. Exit `64` on usage, `65` on bad input.

## The rules

1. **Registration order decides.** The first route whose path matches *and* whose method matches wins. Not the most specific.
2. **Path matching is exact, segment by segment.** `/tickets/` (trailing slash) does not match `/tickets`. `/tickets/7/comments` does not match `/tickets/{id}`.
3. **A segment `{name}` matches one non-empty segment.** A segment `{name:int}` matches only a segment of digits (`str.isdigit()`), so `-1` and `7a` do not match.
4. **`404` before `405`-ness is determined by all routes.** Collect every route whose *path* matches. If none, `404`. If some match but none with the method, `405` with `allow` = the sorted, de-duplicated methods of those path-matching routes.
5. **The query string is not part of the path.** `?expand=user` is stripped before matching.
6. **Methods are case-insensitive** on the way in; output them as registered, upper-cased in `allow`.
7. **`/` is the empty segment list**, and matches only the pattern `/`.

## Bad input (`65`)

- input file missing, unreadable, or not JSON;
- top level not an object, or `routes` not a list, or `request` not an object;
- a route without string `method` and `path`;
- a request path that does not start with `/`;
- an empty interior segment (`/a//b`);
- an unknown converter (`{id:uuid}`) or an empty parameter name (`{}`);
- the same parameter name twice in one pattern.

Note what is *not* bad input: a path that matches nothing. That is `404`, exit `0`.

:::box warn "Two traps"
`str.isdigit()` accepts `"７"` (full-width seven) and rejects `"-1"`. Both are correct here — an int path parameter is ASCII digits by this contract, and a negative id is not a valid resource id. Decide, document, test.

The second trap: `allow` must be a **set** of methods. Registering `GET /x` twice must not produce `["GET", "GET"]`.
:::

## Design before you type

Sketch the data structures first, on paper:

- a **pattern** as a list of parts, each either a literal or a parameter with a converter;
- a **matcher** that returns `None` or a dict of captured parameters;
- a loop that separates "path matched" from "method matched".

If you find yourself writing `if "{id}" in route["path"]`, stop: that is string surgery, and it breaks on `/teams/{team}/members/{member}` and on literal braces in a path.

## What the tests check

They are behavioural, not structural: no test imports your module or cares about your function names. They run the script with a fixture and compare the JSON exactly. Two consequences:

- key order does not matter (the dict is compared, not the text), but **extra keys fail**;
- `params` values are strings, never integers — the router captures text; coercion is a later stage's job.

## Definition of done

- All 22 tests pass from a clean `submission/` copy of your `solution/`.
- You can explain, in one sentence each: why registration order matters, why `405` beats `404` here, and what a converter is for.
- Your script has no `print` outside the single result line and no traceback on any `65` path.

## Solution notes

The reference implementation parses every pattern **before** matching, so a malformed route is a `65` even if it would never have matched. That ordering is deliberate: a broken registration is a deployment bug, not a request bug, and it must not depend on which request happens to arrive first.
