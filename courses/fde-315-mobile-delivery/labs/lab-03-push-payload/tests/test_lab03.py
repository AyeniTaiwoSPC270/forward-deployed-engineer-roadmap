import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import push  # noqa: E402


def order():
    return {"notification": {"title": "Shipped", "body": "Order 42 is on its way"},
            "data": {"type": "order", "id": "42"}}


def test_valid_payload():
    assert push.validate_payload(order()) == []


def test_missing_notification_is_silent_but_valid():
    payload = {"data": {"type": "order", "id": "42"}}
    assert push.validate_payload(payload) == []
    assert push.is_silent(payload) is True


def test_missing_title():
    payload = order()
    payload["notification"]["title"] = ""
    assert "notification.title required" in push.validate_payload(payload)


def test_missing_body():
    payload = order()
    del payload["notification"]["body"]
    assert "notification.body required" in push.validate_payload(payload)


def test_notification_wrong_type():
    payload = order()
    payload["notification"] = "hi"
    assert "notification must be a dict" in push.validate_payload(payload)


def test_missing_data():
    assert "data required" in push.validate_payload({"notification": {"title": "a", "body": "b"}})


def test_invalid_type():
    payload = order()
    payload["data"]["type"] = "unknown"
    assert "data.type invalid" in push.validate_payload(payload)


def test_order_requires_id():
    payload = order()
    del payload["data"]["id"]
    assert "data.id required" in push.validate_payload(payload)


def test_system_does_not_require_id():
    payload = {"data": {"type": "system"}}
    assert push.validate_payload(payload) == []


def test_empty_payload():
    assert "empty payload" in push.validate_payload({"notification": None})


def test_validate_rejects_non_dict():
    with pytest.raises(ValueError):
        push.validate_payload([])


def test_route_order():
    assert push.route_for(order()) == "/orders/42"


def test_route_message():
    payload = {"data": {"type": "message", "id": "m1"}}
    assert push.route_for(payload) == "/messages/m1"


def test_route_system():
    assert push.route_for({"data": {"type": "system"}}) == "/settings"


def test_route_falls_back_on_invalid():
    assert push.route_for({"data": {"type": "order"}}) == "/inbox"


def test_channel():
    assert push.channel_for(order()) == "orders"
    assert push.channel_for({"data": {"type": "promo", "id": "p"}}) == "promotions"
    assert push.channel_for({"data": {"type": "wat"}}) == "default"


def test_collapse_key_per_item():
    assert push.collapse_key(order()) == "order:42"


def test_collapse_key_promo_is_shared():
    payload = {"data": {"type": "promo", "id": "p1"}}
    assert push.collapse_key(payload) == "promo"


def test_collapse_key_missing():
    assert push.collapse_key({}) is None
