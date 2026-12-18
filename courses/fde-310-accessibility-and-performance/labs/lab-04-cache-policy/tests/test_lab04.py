import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import cache  # noqa: E402


def headers(value, **extra):
    return {"Cache-Control": value, **extra}


def test_parse_directives():
    parsed = cache.parse_cache_control(headers("public, max-age=3600"))
    assert parsed["public"] is True
    assert parsed["max-age"] == 3600


def test_parse_s_maxage():
    assert cache.parse_cache_control(headers("s-maxage=60"))["s-maxage"] == 60


def test_parse_quoted_value():
    assert cache.parse_cache_control(headers('max-age="120"'))["max-age"] == 120


def test_parse_missing_header():
    assert cache.parse_cache_control({}) == {}


def test_parse_rejects_bad_number():
    with pytest.raises(ValueError):
        cache.parse_cache_control(headers("max-age=soon"))


def test_parse_rejects_non_dict():
    with pytest.raises(ValueError):
        cache.parse_cache_control([])


def test_freshness_prefers_s_maxage_for_shared():
    value = headers("max-age=60, s-maxage=300")
    assert cache.freshness_lifetime(value, shared=True) == 300
    assert cache.freshness_lifetime(value, shared=False) == 60


def test_no_store_has_zero_freshness():
    assert cache.freshness_lifetime(headers("no-store, max-age=3600")) == 0


def test_cacheable_public():
    assert cache.is_cacheable(headers("public, max-age=60")) is True


def test_not_cacheable_private_shared():
    assert cache.is_cacheable(headers("private, max-age=60"), shared=True) is False
    assert cache.is_cacheable(headers("private, max-age=60"), shared=False) is True


def test_not_cacheable_no_store():
    assert cache.is_cacheable(headers("no-store")) is False


def test_not_cacheable_without_lifetime():
    assert cache.is_cacheable(headers("public")) is False


def test_is_fresh_true():
    assert cache.is_fresh(headers("max-age=60"), 59) is True


def test_is_fresh_boundary():
    assert cache.is_fresh(headers("max-age=60"), 60) is False


def test_is_fresh_rejects_bad_age():
    with pytest.raises(ValueError):
        cache.is_fresh(headers("max-age=60"), -1)


def test_etag_exact():
    assert cache.etag_matches('"abc"', '"abc"') is True


def test_etag_weak_matches_strong():
    assert cache.etag_matches('W/"abc"', '"abc"') is True


def test_etag_list():
    assert cache.etag_matches('"a", "b"', '"b"') is True


def test_etag_star():
    assert cache.etag_matches("*", '"anything"') is True


def test_etag_mismatch():
    assert cache.etag_matches('"a"', '"b"') is False


def test_audit_good():
    result = cache.audit(headers("public, max-age=60"))
    assert result["ok"] is True
    assert result["cacheable"] is True


def test_audit_no_store_conflict():
    assert "no_store_with_cacheable" in cache.audit(headers("no-store, max-age=60"))["problems"]


def test_audit_private_and_public():
    assert "private_and_public" in cache.audit(headers("private, public"))["problems"]


def test_audit_immutable_without_max_age():
    assert "immutable_without_max_age" in cache.audit(headers("public, immutable"))["problems"]


def test_audit_vary_user_agent():
    result = cache.audit({"Cache-Control": "public, max-age=60", "Vary": "User-Agent"})
    assert "vary_user_agent" in result["problems"]
