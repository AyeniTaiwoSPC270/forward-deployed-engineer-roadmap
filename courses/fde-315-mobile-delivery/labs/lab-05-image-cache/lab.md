# Lab 5 — Image variants and cache

**3 hours · 17 hidden tests · pass 70**

Build `images.py`: choose the smallest image variant that covers the display at the device pixel ratio, and keep a bounded LRU disk cache.

## Interface

```python
def select_variant(variants, display_width, dpr=2.0) -> dict
class ImageCache:
    def __init__(self, capacity)
    def get(self, key) -> bool
    def put(self, key, size) -> list[str]
    def stats(self) -> dict
```

## Rules

- `select_variant` returns the smallest variant with `width >= display_width × dpr`; if none, the largest. Input need not be sorted. Invalid width/dpr raise.
- `ImageCache` stores key → size bytes, evicts least-recently-used first, and never exceeds capacity. `get` refreshes recency and counts hits/misses. `put` returns evicted keys, replaces an existing key, and rejects an item larger than capacity.
- `stats` returns items, bytes, capacity, hits, misses, evictions.

## Tests check

Variant selection at boundaries, DPR 1 and 2, fallback, unsorted input, argument errors; cache put/get/miss, LRU eviction, recency refresh, replacement, oversize rejection, eviction list, and stats.

:::checklist
- Images are sized for the display, not the camera.
- The cache is bounded and survives app restarts.
- I measured scroll jank with a full cache.
:::
