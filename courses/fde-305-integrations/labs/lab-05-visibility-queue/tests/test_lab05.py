import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import queue as queue_module  # noqa: E402


def make(**kwargs):
    return queue_module.Queue(**kwargs)


def test_enqueue_returns_id():
    q = make()
    assert q.enqueue({"job": 1}) == "msg-1"
    assert q.enqueue({"job": 2}) == "msg-2"


def test_receive_returns_message():
    q = make()
    q.enqueue({"job": 1}, now=5)
    message = q.receive(5)
    assert message["payload"] == {"job": 1}
    assert message["attempts"] == 1


def test_receive_returns_none_when_empty():
    assert make().receive(0) is None


def test_visibility_hides_message():
    q = make(visibility=30)
    q.enqueue("x", now=0)
    first = q.receive(0)
    assert q.receive(10) is None
    second = q.receive(30)
    assert second["id"] == first["id"]
    assert second["attempts"] == 2


def test_ack_removes_message():
    q = make()
    q.enqueue("x", now=0)
    message = q.receive(0)
    q.ack(message["id"])
    assert q.receive(1000) is None


def test_ack_rejects_unknown():
    with pytest.raises(ValueError):
        make().ack("nope")


def test_ack_rejects_not_inflight():
    q = make()
    message_id = q.enqueue("x")
    with pytest.raises(ValueError):
        q.ack(message_id)


def test_nack_requeues_immediately():
    q = make()
    q.enqueue("x", now=0)
    message = q.receive(0)
    assert q.nack(message["id"]) == "requeued"
    assert q.receive(0)["attempts"] == 2


def test_nack_to_dead_after_max_attempts():
    q = make(max_attempts=2)
    q.enqueue("bad", now=0)
    first = q.receive(0)
    q.nack(first["id"])
    second = q.receive(0)
    assert q.nack(second["id"]) == "dead"
    assert len(q.dead) == 1
    assert q.receive(100) is None


def test_dead_message_keeps_attempts():
    q = make(max_attempts=1)
    q.enqueue("bad", now=0)
    message = q.receive(0)
    q.nack(message["id"])
    assert q.dead[0]["attempts"] == 1


def test_extend_hides_longer():
    q = make(visibility=10)
    q.enqueue("x", now=0)
    message = q.receive(0)
    q.extend(message["id"], now=5)
    assert q.receive(10) is None
    assert q.receive(15)["id"] == message["id"]


def test_extend_rejects_not_inflight():
    q = make()
    message_id = q.enqueue("x")
    with pytest.raises(ValueError):
        q.extend(message_id, 0)


def test_stats_counts():
    q = make(visibility=10)
    q.enqueue("a", now=0)
    q.enqueue("b", now=0)
    q.receive(0)
    stats = q.stats(0)
    assert stats["queued"] == 1
    assert stats["inflight"] == 1
    assert stats["dead"] == 0


def test_stats_oldest_age():
    q = make()
    q.enqueue("a", now=0)
    assert q.stats(25)["oldest_visible_age"] == 25


def test_constructor_rejects_bad_visibility():
    with pytest.raises(ValueError):
        make(visibility=0)
    with pytest.raises(ValueError):
        make(visibility=True)


def test_constructor_rejects_bad_attempts():
    with pytest.raises(ValueError):
        make(max_attempts=0)


def test_key_preserved():
    q = make()
    q.enqueue("x", key="customer-1")
    assert q.receive(0)["key"] == "customer-1"
