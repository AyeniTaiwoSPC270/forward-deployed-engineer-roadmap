import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import contracts  # noqa: E402


def test_error_status_mapping():
    assert contracts.error_response("not_found", "No claim")["status"] == 404
    assert contracts.error_response("conflict", "Version")["status"] == 409


def test_error_body_shape():
    response = contracts.error_response("invalid_input", "Bad date", field="date")
    assert response["body"] == {"error": {"code": "invalid_input", "message": "Bad date", "field": "date"}}


def test_error_unknown_code():
    with pytest.raises(ValueError):
        contracts.error_response("teapot", "no")


def test_error_empty_message():
    with pytest.raises(ValueError):
        contracts.error_response("internal", "  ")


def test_rate_limited_requires_retry_after():
    with pytest.raises(ValueError):
        contracts.error_response("rate_limited", "slow down")


def test_rate_limited_header():
    response = contracts.error_response("rate_limited", "slow down", retry_after=30)
    assert response["headers"]["Retry-After"] == "30"
    assert response["status"] == 429


def test_cursor_round_trip():
    cursor = contracts.encode_cursor("42")
    assert contracts.decode_cursor(cursor) == "42"


def test_cursor_is_opaque():
    assert contracts.encode_cursor("42") != "42"


def test_decode_rejects_garbage():
    with pytest.raises(ValueError):
        contracts.decode_cursor("not-base64!!")


def test_decode_rejects_bad_shape():
    import base64
    raw = base64.urlsafe_b64encode(b'{"x": 1}').decode()
    with pytest.raises(ValueError):
        contracts.decode_cursor(raw)


def test_paginate_first_page():
    page = contracts.paginate(list(range(1, 46)), limit=20)
    assert page["items"] == list(range(1, 21))
    assert page["next_cursor"] is not None


def test_paginate_second_page():
    first = contracts.paginate(list(range(1, 46)), limit=20)
    second = contracts.paginate(list(range(1, 46)), cursor=first["next_cursor"], limit=20)
    assert second["items"] == list(range(21, 41))


def test_paginate_last_page_has_no_cursor():
    page = contracts.paginate([1, 2, 3], limit=20)
    assert page["next_cursor"] is None


def test_paginate_rejects_large_limit():
    with pytest.raises(ValueError):
        contracts.paginate([1], limit=101)


def test_paginate_rejects_zero_limit():
    with pytest.raises(ValueError):
        contracts.paginate([1], limit=0)


def test_idempotent_replay():
    store = contracts.IdempotencyStore()
    calls = []

    def handler():
        calls.append(1)
        return {"id": 7}

    first = store.execute("k1", handler)
    second = store.execute("k1", handler)
    assert first["replayed"] is False
    assert second["replayed"] is True
    assert len(calls) == 1


def test_idempotency_returns_copy():
    store = contracts.IdempotencyStore()
    first = store.execute("k1", lambda: {"id": 7})
    first["response"]["id"] = 99
    assert store.execute("k1", lambda: {"id": 0})["response"]["id"] == 7


def test_idempotency_rejects_empty_key():
    with pytest.raises(ValueError):
        contracts.IdempotencyStore().execute("", lambda: {})


def test_idempotency_requires_dict():
    with pytest.raises(ValueError):
        contracts.IdempotencyStore().execute("k", lambda: "ok")
