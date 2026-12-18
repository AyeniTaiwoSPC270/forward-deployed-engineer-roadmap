"""images.py — pick the right file and keep the disk bounded."""

from __future__ import annotations

from collections import OrderedDict


def select_variant(variants: list[dict], display_width: int, dpr: float = 2.0) -> dict:
    if not isinstance(variants, list) or not variants:
        raise ValueError("variants must be a non-empty list")
    if isinstance(display_width, bool) or not isinstance(display_width, int) or display_width <= 0:
        raise ValueError("display_width must be a positive integer")
    if dpr <= 0:
        raise ValueError("dpr must be positive")
    needed = display_width * dpr
    ordered = sorted(variants, key=lambda item: item["width"])
    for variant in ordered:
        if variant["width"] >= needed:
            return dict(variant)
    return dict(ordered[-1])


class ImageCache:
    def __init__(self, capacity: int):
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self._items: OrderedDict[str, int] = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    @property
    def bytes_used(self) -> int:
        return sum(self._items.values())

    def get(self, key: str) -> bool:
        if key in self._items:
            self._items.move_to_end(key)
            self.hits += 1
            return True
        self.misses += 1
        return False

    def put(self, key: str, size: int) -> list[str]:
        if not isinstance(key, str) or not key:
            raise ValueError("key must be a non-empty string")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise ValueError("size must be a positive integer")
        if size > self.capacity:
            raise ValueError("item larger than cache")
        evicted = []
        if key in self._items:
            del self._items[key]
        while self._items and self.bytes_used + size > self.capacity:
            old_key, _ = self._items.popitem(last=False)
            evicted.append(old_key)
            self.evictions += 1
        self._items[key] = size
        return evicted

    def stats(self) -> dict:
        return {
            "items": len(self._items),
            "bytes": self.bytes_used,
            "capacity": self.capacity,
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
        }
