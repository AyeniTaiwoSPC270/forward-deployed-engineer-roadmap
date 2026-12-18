# Lab 1 — Deep links

**3 hours · 18 hidden tests · pass 70**

Build `deeplinks.py`: parse custom-scheme and universal links, match routes with params, build links, and fall back safely instead of crashing on a cold start.

## Interface

```python
def parse_deep_link(url) -> dict        # scheme, route, segments, query
def match_route(pattern, path) -> dict | None
def build_deep_link(base, route, params=None) -> str
def safe_route(url, fallback="/home") -> str
```

## Rules

- `myapp://orders/123?ref=email` → route `/orders/123`. `https://app.example.com/...` and `www` are trusted; any other host or scheme raises.
- Query values: last duplicate wins.
- `match_route` supports `:name` segments; mismatched length or static segment returns `None`.
- `build_deep_link` preserves `myapp://` and encodes query values.
- `safe_route` returns the fallback for any invalid link.

## Tests check

Both schemes, untrusted host, unknown scheme, empty input, duplicate query keys, param matching, length/static mismatch, building and encoding, and fallback.

:::checklist
- Every link opens cold and warm, signed in and out.
- Invalid params show a useful screen, not a crash.
- I tested a link from an email and a push.
:::
