"""Hidden tests for FDE-225 Lab 2 — factory.py."""

import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB / "submission"))

import factory  # noqa: E402


@pytest.fixture(autouse=True)
def fresh():
    factory.reset()
    yield
    factory.reset()


def test_default_order_is_exact():
    assert factory.make_order() == {
        "id": "o-1",
        "status": "draft",
        "currency": "USD",
        "items": [{"sku": "A-1", "qty": 1, "unit_cents": 500}],
        "total_cents": 500,
        "created_at": "2027-01-01T00:00:00Z",
    }


def test_default_ticket_is_exact():
    assert factory.make_ticket() == {
        "id": "t-1",
        "status": "open",
        "priority": "normal",
        "assignee_id": None,
        "created_at": "2027-01-01T00:00:00Z",
    }


def test_total_sums_multiple_items():
    order = factory.make_order(items=[
        {"sku": "A-1", "qty": 2, "unit_cents": 500},
        {"sku": "B-2", "qty": 1, "unit_cents": 250},
    ])
    assert order["total_cents"] == 1250


def test_total_is_recomputed_when_items_change():
    order = factory.make_order(items=[])
    assert order["total_cents"] == 0


def test_id_increments():
    ids = [factory.make_order()["id"] for _ in range(3)]
    assert ids == ["o-1", "o-2", "o-3"]


def test_ticket_ids_have_their_own_counter():
    assert factory.make_order()["id"] == "o-1"
    assert factory.make_ticket()["id"] == "t-1"
    assert factory.make_ticket()["id"] == "t-2"
    assert factory.make_order()["id"] == "o-2"


def test_reset_restarts_ids_and_clock():
    first = factory.make_order()
    factory.reset()
    assert factory.make_order() == first


def test_created_at_advances_one_minute_per_order():
    a = factory.make_order()["created_at"]
    b = factory.make_order()["created_at"]
    assert (a, b) == ("2027-01-01T00:00:00Z", "2027-01-01T00:01:00Z")


def test_clock_is_frozen_between_builds():
    factory.make_order()
    factory.make_ticket()
    assert factory.make_order()["created_at"] == "2027-01-01T00:01:00Z"


def test_clock_advance_is_explicit_and_validated():
    clock = factory.FrozenClock()
    assert clock.advance(90) == "2027-01-01T00:01:30Z"
    with pytest.raises(ValueError):
        clock.advance(-1)


def test_override_applies_only_what_is_stated():
    order = factory.make_order(status="paid")
    assert order["status"] == "paid"
    assert order["currency"] == "USD"
    assert order["items"][0]["sku"] == "A-1"


def test_ticket_assignee_override():
    assert factory.make_ticket(assignee_id="u-9")["assignee_id"] == "u-9"


def test_unknown_field_is_rejected_by_name():
    with pytest.raises(ValueError, match="unknown field: 'foo'"):
        factory.make_order(foo=1)


def test_derived_field_cannot_be_overridden():
    with pytest.raises(ValueError, match="derived field: 'total_cents'"):
        factory.make_order(total_cents=0)
    with pytest.raises(ValueError, match="derived field: 'id'"):
        factory.make_ticket(id="t-99")


def test_invalid_status_names_the_value():
    with pytest.raises(ValueError, match="invalid status: 'lost'"):
        factory.make_order(status="lost")


def test_invalid_currency_is_rejected():
    with pytest.raises(ValueError, match="invalid currency: 'CHF'"):
        factory.make_order(currency="CHF")


@pytest.mark.parametrize("qty", [0, -2, 1.5, "2", True])
def test_invalid_qty_is_rejected(qty):
    with pytest.raises(ValueError, match="invalid qty"):
        factory.make_order(items=[{"sku": "A-1", "qty": qty, "unit_cents": 500}])


def test_negative_unit_cents_and_empty_sku():
    with pytest.raises(ValueError, match="invalid unit_cents: -1"):
        factory.make_order(items=[{"sku": "A-1", "qty": 1, "unit_cents": -1}])
    with pytest.raises(ValueError, match="empty sku"):
        factory.make_order(items=[{"sku": "", "qty": 1, "unit_cents": 500}])


def test_batch_zero_is_empty():
    assert factory.make_orders(0) == []


def test_batch_ids_are_distinct_and_ordered():
    orders = factory.make_orders(3)
    assert [o["id"] for o in orders] == ["o-1", "o-2", "o-3"]
    assert len({o["id"] for o in orders}) == 3


def test_batch_applies_overrides_to_every_record():
    orders = factory.make_orders(2, status="paid")
    assert [o["status"] for o in orders] == ["paid", "paid"]


def test_negative_batch_is_rejected():
    with pytest.raises(ValueError, match="n must be >= 0"):
        factory.make_orders(-1)


def test_returned_records_are_independent():
    a = factory.make_order()
    a["items"][0]["qty"] = 99
    a["status"] = "cancelled"
    b = factory.make_order()
    assert b["items"][0]["qty"] == 1
    assert b["status"] == "draft"


def test_bad_ticket_priority_is_rejected():
    with pytest.raises(ValueError, match="invalid priority: 'asap'"):
        factory.make_ticket(priority="asap")
