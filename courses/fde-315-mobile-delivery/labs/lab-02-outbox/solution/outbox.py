"""outbox.py — durable writes that survive a dead network and a killed app."""

from __future__ import annotations

import copy


class Outbox:
    def __init__(self):
        self._items: list[dict] = []
        self._next = 1
        self.sent = 0
        self.failed = 0

    def enqueue(self, operation: str, payload: dict, key: str) -> str:
        if not isinstance(operation, str) or not operation:
            raise ValueError("operation must be a non-empty string")
        if not isinstance(payload, dict):
            raise ValueError("payload must be a dict")
        if not isinstance(key, str) or not key:
            raise ValueError("key must be a non-empty string")
        if any(item["key"] == key for item in self._items):
            raise ValueError("duplicate idempotency key")
        item_id = f"op-{self._next}"
        self._next += 1
        self._items.append(
            {
                "id": item_id,
                "seq": self._next - 1,
                "operation": operation,
                "payload": payload,
                "key": key,
                "attempts": 0,
                "status": "pending",
            }
        )
        return item_id

    def pending(self) -> list[dict]:
        return [copy.deepcopy(item) for item in self._items if item["status"] == "pending"]

    def dead(self) -> list[dict]:
        return [dict(item) for item in self._items if item["status"] == "failed"]

    def mark_sent(self, item_id: str) -> None:
        for item in self._items:
            if item["id"] == item_id:
                if item["status"] != "pending":
                    raise ValueError("item is not pending")
                item["status"] = "sent"
                self.sent += 1
                return
        raise ValueError("unknown item")

    def fail(self, item_id: str) -> None:
        for item in self._items:
            if item["id"] == item_id:
                if item["status"] != "pending":
                    raise ValueError("item is not pending")
                item["status"] = "failed"
                self.failed += 1
                return
        raise ValueError("unknown item")

    def drain(self, send, max_attempts: int = 3) -> dict:
        if not callable(send):
            raise ValueError("send must be callable")
        attempted = 0
        for item in sorted(self._items, key=lambda row: row["seq"]):
            if item["status"] != "pending":
                continue
            if item["attempts"] >= max_attempts:
                item["status"] = "failed"
                self.failed += 1
                continue
            item["attempts"] += 1
            attempted += 1
            result = send(dict(item))
            if result == "ok":
                item["status"] = "sent"
                self.sent += 1
            elif result == "permanent":
                item["status"] = "failed"
                self.failed += 1
            else:
                break  # preserve order: stop on a transient failure
        return {
            "attempted": attempted,
            "sent": self.sent,
            "failed": self.failed,
            "pending": len(self.pending()),
        }


def make_key(device_id: str, sequence: int) -> str:
    if not isinstance(device_id, str) or not device_id:
        raise ValueError("device_id must be non-empty")
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
        raise ValueError("sequence must be a non-negative integer")
    return f"{device_id}:{sequence}"
