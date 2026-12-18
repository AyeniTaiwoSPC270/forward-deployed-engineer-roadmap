# Lab 4 — Cache policy

**3 hours · 25 hidden tests · pass 70**

Build `cache.py`: parse `Cache-Control`, compute freshness with shared-cache precedence, decide cacheability, check freshness, match ETags weakly, and audit unsafe combinations before a CDN does.

## Interface

```python
def parse_cache_control(headers) -> dict
def freshness_lifetime(headers, shared=True) -> int
def is_cacheable(headers, shared=True) -> bool
def is_fresh(headers, age_seconds, shared=True) -> bool
def etag_matches(if_none_match, etag) -> bool
def audit(headers) -> dict             # cacheable, lifetime, problems, ok
```

## Rules

- Header keys are case-insensitive; directives are lowercased; `max-age`, `s-maxage`, `stale-*` parse as integers and raise on bad values.
- `no-store` means lifetime 0 and not cacheable. Shared caches prefer `s-maxage`; `private` blocks shared caching.
- Cacheable requires an explicit `max-age` or `s-maxage`; `public` alone is not enough.
- Fresh while `age < lifetime`; the exact lifetime is stale. Reject negative ages.
- ETag comparison strips `W/` on both sides, accepts a comma list, and treats `*` as a match.
- Audit codes: `no_store_with_cacheable`, `private_and_public`, `immutable_without_max_age`, `vary_user_agent`.

## Tests check

Directive parsing, quoted and missing values, integer errors, `s-maxage` precedence, `no-store`, private/shared, lifetime presence, the freshness boundary, weak/list/star ETags, and each audit code.

:::checklist
- I know which responses must be `private` or `no-store`.
- HTML revalidates; fingerprinted assets are immutable.
- I checked the cache key before celebrating a hit ratio.
:::
