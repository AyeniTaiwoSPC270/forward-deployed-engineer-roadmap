import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import outbox  # noqa: E402


def make():
    return outbox.Outbox()


def test_enqueue_and_pending():
    box = make()
    box.enqueue("create", {"id": 1}, "k1")
    pending = box.pending()
    assert len(pending) == 1
    assert pending[0]["status"] == "pending"
    assert pending[0]["attempts"] == 0


def test_duplicate_key_rejected():
    box = make()
    box.enqueue("create", {}, "k1")
    with pytest.raises(ValueError):
        box.enqueue("update", {}, "k1")


def test_enqueue_validation():
    box = make()
    with pytest.raises(ValueError):
        box.enqueue("", {}, "k")
    with pytest.raises(ValueError):
        box.enqueue("x", [], "k")
    with pytest.raises(ValueError):
        box.enqueue("x", {}, "")


def test_drain_sends_in_order():
    box = make()
    box.enqueue("a", {}, "k1")
    box.enqueue("b", {}, "k2")
    seen = []
    result = box.drain(lambda item: seen.append(item["operation"]) or "ok")
    assert seen == ["a", "b"]
    assert result["sent"] == 2
    assert result["pending"] == 0


def test_transient_failure_stops_and_keeps_pending():
    box = make()
    box.enqueue("a", {}, "k1")
    box.enqueue("b", {}, "k2")
    seen = []

    def send(item):
        seen.append(item["operation"])
        return "retry" if item["operation"] == "a" else "ok"

    result = box.drain(send)
    assert seen == ["a"]
    assert result["pending"] == 2
    assert box.pending()[0]["attempts"] == 1


def test_retry_then_success():
    box = make()
    box.enqueue("a", {}, "k1")
    assert box.drain(lambda item: "retry")["pending"] == 1
    assert box.drain(lambda item: "ok")["sent"] == 1


def test_permanent_failure_marks_dead():
    box = make()
    box.enqueue("a", {}, "k1")
    box.drain(lambda item: "permanent")
    assert len(box.dead()) == 1
    assert box.pending() == []


def test_max_attempts_moves_to_dead():
    box = make()
    box.enqueue("a", {}, "k1")
    for _ in range(3):
        box.drain(lambda item: "retry", max_attempts=3)
    result = box.drain(lambda item: "retry", max_attempts=3)
    assert result["failed"] == 1
    assert box.dead()[0]["attempts"] == 3


def test_mark_sent_unknown():
    with pytest.raises(ValueError):
        make().mark_sent("nope")


def test_mark_sent_twice_rejected():
    box = make()
    item_id = box.enqueue("a", {}, "k1")
    box.mark_sent(item_id)
    with pytest.raises(ValueError):
        box.mark_sent(item_id)


def test_fail_explicit():
    box = make()
    item_id = box.enqueue("a", {}, "k1")
    box.fail(item_id)
    assert box.failed == 1
    assert len(box.dead()) == 1


def test_pending_returns_copies():
    box = make()
    box.enqueue("a", {}, "k1")
    item = box.pending()[0]
    item["payload"]["tampered"] = True
    assert "tampered" not in box.pending()[0]["payload"]


def test_drain_requires_callable():
    with pytest.raises(ValueError):
        make().drain("send")


def test_make_key():
    assert outbox.make_key("device-1", 7) == "device-1:7"


def test_make_key_validation():
    with pytest.raises(ValueError):
        outbox.make_key("", 1)
    with pytest.raises(ValueError):
        outbox.make_key("d", -1)
    with pytest.raises(ValueError):
        outbox.make_key("d", True)


def test_sent_not_retried():
    box = make()
    box.enqueue("a", {}, "k1")
    box.drain(lambda item: "ok")
    result = box.drain(lambda item: "ok")
    assert result["attempted"] == 0
    assert result["sent"] == 1
