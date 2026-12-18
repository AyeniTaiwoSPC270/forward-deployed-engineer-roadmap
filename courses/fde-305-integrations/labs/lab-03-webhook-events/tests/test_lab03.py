import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import events  # noqa: E402


def event(event_id="evt_1", created=100, key=None):
    payload = {"id": event_id, "type": "payment.succeeded", "created": created, "data": {"id": "pay_1"}}
    if key:
        payload["key"] = key
    return payload


def test_validate_good_event():
    events.validate(event())


@pytest.mark.parametrize("field", ["id", "type", "created"])
def test_validate_requires_fields(field):
    broken = event()
    del broken[field]
    with pytest.raises(ValueError):
        events.validate(broken)


def test_validate_rejects_bool_timestamp():
    with pytest.raises(ValueError):
        events.validate(event(created=True))


def test_validate_rejects_non_dict_data():
    broken = event()
    broken["data"] = []
    with pytest.raises(ValueError):
        events.validate(broken)


def test_handle_processes_once():
    applied = []
    store = events.EventStore()
    assert events.handle(event(), store, applied.append) == "processed"
    assert applied == [event()]


def test_handle_duplicate_does_not_apply_again():
    applied = []
    store = events.EventStore()
    events.handle(event(), store, applied.append)
    assert events.handle(event(), store, applied.append) == "duplicate"
    assert len(applied) == 1


def test_handle_releases_claim_on_failure():
    store = events.EventStore()

    def boom(_):
        raise RuntimeError("downstream")

    with pytest.raises(RuntimeError):
        events.handle(event(), store, boom)
    assert store.seen("evt_1") is False
    assert events.handle(event(), store, lambda _: None) == "processed"


def test_store_claim_and_release():
    store = events.EventStore()
    assert store.claim("a") is True
    assert store.claim("a") is False
    store.release("a")
    assert store.claim("a") is True
    assert len(store) == 1


def test_store_rejects_empty_id():
    with pytest.raises(ValueError):
        events.EventStore().claim("")


def test_handle_rejects_non_store():
    with pytest.raises(ValueError):
        events.handle(event(), {}, lambda _: None)


def test_handle_rejects_non_callable():
    with pytest.raises(ValueError):
        events.handle(event(), events.EventStore(), "apply")


def test_is_newer():
    assert events.is_newer(event(created=200), 100) is True
    assert events.is_newer(event(created=100), 100) is False
    assert events.is_newer(event(created=50), 100) is False


def test_is_newer_rejects_bad_current():
    with pytest.raises(ValueError):
        events.is_newer(event(), True)


def test_latest_per_key():
    old = event("evt_1", 100)
    new = event("evt_2", 200)
    result = events.latest_per_key([old, new])
    assert result["pay_1"]["id"] == "evt_2"


def test_latest_per_key_uses_explicit_key():
    a = dict(event("evt_1", 100), key="customer-1")
    b = dict(event("evt_2", 200), key="customer-2")
    result = events.latest_per_key([a, b])
    assert set(result) == {"customer-1", "customer-2"}


def test_latest_per_key_requires_key():
    broken = event()
    broken.pop("data")
    with pytest.raises(ValueError):
        events.latest_per_key([broken])


def test_dedupe_keeps_first():
    assert [item["id"] for item in events.dedupe([event("a"), event("a"), event("b")])] == ["a", "b"]


def test_dedupe_rejects_non_list():
    with pytest.raises(ValueError):
        events.dedupe({})
