import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import deeplinks  # noqa: E402


def test_parse_custom_scheme():
    result = deeplinks.parse_deep_link("myapp://orders/123?ref=email")
    assert result["scheme"] == "myapp"
    assert result["route"] == "/orders/123"
    assert result["segments"] == ["orders", "123"]
    assert result["query"] == {"ref": "email"}


def test_parse_universal_link():
    result = deeplinks.parse_deep_link("https://app.example.com/orders/123")
    assert result["route"] == "/orders/123"


def test_parse_www_host():
    assert deeplinks.parse_deep_link("https://www.example.com/a")["route"] == "/a"


def test_parse_rejects_untrusted_host():
    with pytest.raises(ValueError):
        deeplinks.parse_deep_link("https://evil.example.net/orders")


def test_parse_rejects_unknown_scheme():
    with pytest.raises(ValueError):
        deeplinks.parse_deep_link("ftp://app.example.com/x")


def test_parse_rejects_empty():
    with pytest.raises(ValueError):
        deeplinks.parse_deep_link("  ")


def test_parse_rejects_non_string():
    with pytest.raises(ValueError):
        deeplinks.parse_deep_link(None)


def test_query_keeps_last_duplicate():
    result = deeplinks.parse_deep_link("myapp://x?a=1&a=2")
    assert result["query"]["a"] == "2"


def test_match_route_params():
    assert deeplinks.match_route("/orders/:id", "/orders/123") == {"id": "123"}


def test_match_route_static():
    assert deeplinks.match_route("/orders", "/orders") == {}


def test_match_route_length_mismatch():
    assert deeplinks.match_route("/orders/:id", "/orders/123/items") is None


def test_match_route_wrong_static():
    assert deeplinks.match_route("/orders", "/invoices") is None


def test_match_route_rejects_relative():
    with pytest.raises(ValueError):
        deeplinks.match_route("orders", "/orders")


def test_build_deep_link():
    value = deeplinks.build_deep_link("myapp://", "/orders/123", {"ref": "email"})
    assert value == "myapp:///orders/123?ref=email"


def test_build_deep_link_encodes():
    value = deeplinks.build_deep_link("https://app.example.com", "search", {"q": "red shoes"})
    assert "q=red%20shoes" in value


def test_build_rejects_bad_base():
    with pytest.raises(ValueError):
        deeplinks.build_deep_link("myapp", "/x")


def test_safe_route_falls_back():
    assert deeplinks.safe_route("https://evil/x", "/home") == "/home"


def test_safe_route_valid():
    assert deeplinks.safe_route("myapp://orders/1") == "/orders/1"
