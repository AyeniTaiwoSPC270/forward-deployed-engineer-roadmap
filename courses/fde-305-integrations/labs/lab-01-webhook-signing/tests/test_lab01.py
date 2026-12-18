import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import signing  # noqa: E402

SECRET = "whsec_test"
BODY = '{"id":"evt_1","type":"payment.succeeded"}'


def test_signature_is_hex_sha256():
    value = signing.signature(SECRET, 1000, BODY)
    assert len(value) == 64
    int(value, 16)


def test_signature_changes_with_body():
    assert signing.signature(SECRET, 1000, BODY) != signing.signature(SECRET, 1000, BODY + " ")


def test_signature_changes_with_timestamp():
    assert signing.signature(SECRET, 1000, BODY) != signing.signature(SECRET, 1001, BODY)


def test_signature_changes_with_secret():
    assert signing.signature(SECRET, 1000, BODY) != signing.signature("other", 1000, BODY)


def test_signature_accepts_bytes():
    assert signing.signature(SECRET, 1000, BODY.encode()) == signing.signature(SECRET, 1000, BODY)


def test_signature_rejects_empty_secret():
    with pytest.raises(ValueError):
        signing.signature("", 1000, BODY)


def test_signature_rejects_bad_timestamp():
    with pytest.raises(ValueError):
        signing.signature(SECRET, "1000", BODY)
    with pytest.raises(ValueError):
        signing.signature(SECRET, True, BODY)


def test_header_shape():
    value = signing.header(SECRET, 1000, BODY)
    assert value.startswith("t=1000,v1=")
    assert len(value.split("v1=")[1]) == 64


def test_parse_header():
    assert signing.parse_header("t=1000,v1=abc") == (1000, "abc")


def test_parse_header_order_independent():
    assert signing.parse_header("v1=abc,t=1000") == (1000, "abc")


def test_parse_header_rejects_malformed():
    with pytest.raises(ValueError):
        signing.parse_header("nonsense")
    with pytest.raises(ValueError):
        signing.parse_header("t=1000")
    with pytest.raises(ValueError):
        signing.parse_header("t=abc,v1=def")


def test_verify_accepts_valid():
    now = 1000
    assert signing.verify(SECRET, signing.header(SECRET, now, BODY), BODY, now) is True


def test_verify_rejects_tampered_body():
    value = signing.header(SECRET, 1000, BODY)
    assert signing.verify(SECRET, value, BODY + "x", 1000) is False


def test_verify_rejects_wrong_secret():
    value = signing.header("wrong", 1000, BODY)
    assert signing.verify(SECRET, value, BODY, 1000) is False


def test_verify_rejects_stale_timestamp():
    value = signing.header(SECRET, 1000, BODY)
    assert signing.verify(SECRET, value, BODY, 1000 + 301) is False


def test_verify_accepts_at_tolerance_boundary():
    value = signing.header(SECRET, 1000, BODY)
    assert signing.verify(SECRET, value, BODY, 1300, tolerance=300) is True


def test_verify_rejects_future_timestamp_beyond_tolerance():
    value = signing.header(SECRET, 2000, BODY)
    assert signing.verify(SECRET, value, BODY, 1000) is False


def test_verify_returns_false_on_malformed_header():
    assert signing.verify(SECRET, "bad", BODY, 1000) is False


def test_verify_rejects_negative_tolerance():
    with pytest.raises(ValueError):
        signing.verify(SECRET, "t=1,v1=a", BODY, 1000, tolerance=-1)


def test_verify_rejects_non_integer_now():
    with pytest.raises(ValueError):
        signing.verify(SECRET, "t=1,v1=a", BODY, 1000.0)


def test_signature_pins_known_value():
    assert signing.signature("secret", 1, "{}") == "1122767b193110cfec322b6f199b599edbf608ed087f2d27afb0b97d99523908"
