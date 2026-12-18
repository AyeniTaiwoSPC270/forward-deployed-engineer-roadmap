"""Hidden tests for FDE-225 Lab 3 — doubles.py."""

import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "submission"))

import doubles  # noqa: E402


def test_spy_records_positional_and_keyword_arguments():
    spy = doubles.Spy()
    spy.send("a@example.com", subject="Hi")
    assert spy.calls == [("send", ("a@example.com",), {"subject": "Hi"})]


def test_spy_records_calls_in_order_and_returns_none():
    spy = doubles.Spy()
    assert spy.first(1) is None
    spy.second()
    assert [c[0] for c in spy.calls] == ["first", "second"]


def test_spy_counts_all_and_by_name():
    spy = doubles.Spy()
    spy.a()
    spy.b()
    spy.a()
    assert spy.call_count() == 3
    assert spy.call_count("a") == 2
    assert spy.call_count("missing") == 0


def test_spy_called_with_matches_all_positional_arguments():
    spy = doubles.Spy()
    spy.send("a", "b")
    assert spy.called_with("send", "a", "b")
    assert not spy.called_with("send", "a")


def test_spy_called_with_allows_partial_keyword_assertion():
    spy = doubles.Spy()
    spy.send("a", subject="Hi", body="x")
    assert spy.called_with("send", "a", subject="Hi")
    assert not spy.called_with("send", "a", subject="Bye")


def test_spy_assert_called_once_with_passes():
    spy = doubles.Spy()
    spy.send("a", subject="Hi")
    assert spy.assert_called_once_with("send", "a", subject="Hi") is None


def test_spy_assert_called_once_with_never_called_mentions_zero():
    spy = doubles.Spy()
    with pytest.raises(AssertionError) as info:
        spy.assert_called_once_with("send", "a")
    text = str(info.value)
    assert "send" in text
    assert "0 time(s)" in text


def test_spy_assert_called_once_with_twice_mentions_two():
    spy = doubles.Spy()
    spy.send("a")
    spy.send("a")
    with pytest.raises(AssertionError, match="2 time"):
        spy.assert_called_once_with("send", "a")


def test_spy_assert_called_once_with_wrong_args_shows_expected():
    spy = doubles.Spy()
    spy.send("b")
    with pytest.raises(AssertionError) as info:
        spy.assert_called_once_with("send", "a", subject="Hi")
    text = str(info.value)
    assert "send" in text
    assert "'a'" in text
    assert "subject" in text


def test_stub_consumes_each_name_queue_independently():
    stub = doubles.Stub(send=["ok", "ok2"], lookup=[0.92, 0.93])
    assert stub.send("a") == "ok"
    assert stub.lookup("USD") == 0.92
    assert stub.send("b") == "ok2"
    assert stub.lookup("EUR") == 0.93


def test_stub_exhaustion_raises_unexpected_call_with_name_and_args():
    stub = doubles.Stub(send=["once"])
    assert stub.send("a") == "once"
    with pytest.raises(doubles.UnexpectedCall) as info:
        stub.send("b")
    assert info.value.name == "send"
    assert info.value.args == ("b",)


def test_stub_unscripted_name_raises_immediately():
    stub = doubles.Stub(send=["ok"])
    with pytest.raises(doubles.UnexpectedCall) as info:
        stub.delete("x")
    assert info.value.name == "delete"


def test_stub_exception_instance_is_raised():
    stub = doubles.Stub(send=[TimeoutError("slow")])
    with pytest.raises(TimeoutError, match="slow"):
        stub.send("a")


def test_unexpected_call_message_contains_name_and_args():
    err = doubles.UnexpectedCall("delete", ("x",))
    assert "delete" in str(err)
    assert "x" in str(err)


@pytest.fixture
def repo():
    r = doubles.FakeRepo()
    r.add({"id": "b", "status": "paid"})
    r.add({"id": "a", "status": "draft"})
    return r


def test_repo_get_returns_deep_copy(repo):
    row = repo.get("a")
    row["status"] = "cancelled"
    assert repo.get("a")["status"] == "draft"


def test_repo_get_missing_is_none(repo):
    assert repo.get("zzz") is None


def test_repo_add_stores_a_copy():
    payload = {"id": "x", "status": "draft"}
    r = doubles.FakeRepo()
    r.add(payload)
    payload["status"] = "paid"
    assert r.get("x")["status"] == "draft"


def test_repo_duplicate_id_is_rejected_by_name(repo):
    with pytest.raises(ValueError, match="duplicate id: 'a'"):
        repo.add({"id": "a"})


def test_repo_list_sorts_by_id(repo):
    assert [r["id"] for r in repo.list()] == ["a", "b"]


def test_repo_list_filters_by_exact_equality(repo):
    assert [r["id"] for r in repo.list(status="paid")] == ["b"]
    assert repo.list(status="lost") == []


def test_repo_list_returns_copies(repo):
    rows = repo.list()
    rows[0]["status"] = "x"
    assert repo.get("a")["status"] == "draft"


def test_repo_delete_reports_whether_anything_was_removed(repo):
    assert repo.delete("a") is True
    assert repo.delete("a") is False
    assert repo.count() == 1


def test_repos_are_independent():
    one = doubles.FakeRepo()
    two = doubles.FakeRepo()
    one.add({"id": "a"})
    assert two.count() == 0
