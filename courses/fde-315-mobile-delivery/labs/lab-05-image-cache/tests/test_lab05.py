import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import images  # noqa: E402

VARIANTS = [
    {"width": 320, "url": "small.jpg", "size": 30},
    {"width": 640, "url": "medium.jpg", "size": 80},
    {"width": 1280, "url": "large.jpg", "size": 200},
]


def test_select_smallest_sufficient():
    assert images.select_variant(VARIANTS, 200, dpr=2)["url"] == "medium.jpg"


def test_select_exact_boundary():
    assert images.select_variant(VARIANTS, 160, dpr=2)["url"] == "small.jpg"


def test_select_falls_back_to_largest():
    assert images.select_variant(VARIANTS, 2000, dpr=2)["url"] == "large.jpg"


def test_select_dpr_one():
    assert images.select_variant(VARIANTS, 320, dpr=1)["url"] == "small.jpg"


def test_select_sorts_input():
    shuffled = list(reversed(VARIANTS))
    assert images.select_variant(shuffled, 200, dpr=2)["url"] == "medium.jpg"


def test_select_rejects_empty():
    with pytest.raises(ValueError):
        images.select_variant([], 100)


def test_select_rejects_bad_width():
    with pytest.raises(ValueError):
        images.select_variant(VARIANTS, 0)


def test_select_rejects_bad_dpr():
    with pytest.raises(ValueError):
        images.select_variant(VARIANTS, 100, dpr=0)


def test_cache_put_and_get():
    cache = images.ImageCache(1000)
    cache.put("a", 100)
    assert cache.get("a") is True
    assert cache.bytes_used == 100


def test_cache_miss():
    cache = images.ImageCache(1000)
    assert cache.get("missing") is False
    assert cache.stats()["misses"] == 1


def test_cache_evicts_least_recent():
    cache = images.ImageCache(100)
    cache.put("a", 60)
    cache.put("b", 60)
    assert cache.get("a") is False
    assert cache.get("b") is True
    assert cache.stats()["evictions"] == 1


def test_cache_get_refreshes_recency():
    cache = images.ImageCache(120)
    cache.put("a", 60)
    cache.put("b", 30)
    assert cache.get("a") is True
    cache.put("c", 50)
    assert cache.get("a") is True
    assert cache.get("b") is False


def test_cache_replacing_key_updates_size():
    cache = images.ImageCache(100)
    cache.put("a", 40)
    cache.put("a", 80)
    assert cache.bytes_used == 80
    assert cache.stats()["items"] == 1


def test_cache_rejects_oversize():
    cache = images.ImageCache(100)
    with pytest.raises(ValueError):
        cache.put("big", 200)


def test_cache_rejects_bad_capacity():
    with pytest.raises(ValueError):
        images.ImageCache(0)


def test_cache_put_returns_evicted_keys():
    cache = images.ImageCache(100)
    cache.put("a", 60)
    assert cache.put("b", 60) == ["a"]


def test_stats():
    cache = images.ImageCache(100)
    cache.put("a", 10)
    cache.get("a")
    cache.get("b")
    stats = cache.stats()
    assert stats["items"] == 1
    assert stats["hits"] == 1
    assert stats["misses"] == 1
