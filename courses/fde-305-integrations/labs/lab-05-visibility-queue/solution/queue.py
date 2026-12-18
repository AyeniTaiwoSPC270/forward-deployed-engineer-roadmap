"""queue.py — at-least-once delivery with visibility timeouts and a dead letter queue."""

from __future__ import annotations


class Queue:
    def __init__(self, visibility: int = 30, max_attempts: int = 3):
        if isinstance(visibility, bool) or not isinstance(visibility, int) or visibility <= 0:
            raise ValueError("visibility must be a positive integer")
        if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
            raise ValueError("max_attempts must be a positive integer")
        self.visibility = visibility
        self.max_attempts = max_attempts
        self._messages: dict[str, dict] = {}
        self._next = 1
        self.dead: list[dict] = []

    def enqueue(self, payload, now: int = 0, key: str | None = None) -> str:
        if isinstance(now, bool) or not isinstance(now, int):
            raise ValueError("now must be an integer")
        message_id = f"msg-{self._next}"
        self._next += 1
        self._messages[message_id] = {
            "id": message_id,
            "payload": payload,
            "key": key,
            "enqueued_at": now,
            "visible_at": now,
            "attempts": 0,
            "inflight": False,
        }
        return message_id

    def receive(self, now: int) -> dict | None:
        if isinstance(now, bool) or not isinstance(now, int):
            raise ValueError("now must be an integer")
        for message in self._messages.values():
            if message["visible_at"] <= now:
                message["inflight"] = True
                message["attempts"] += 1
                message["visible_at"] = now + self.visibility
                return dict(message)
        return None

    def ack(self, message_id: str) -> None:
        message = self._messages.get(message_id)
        if message is None or not message["inflight"]:
            raise ValueError("message is not in flight")
        del self._messages[message_id]

    def nack(self, message_id: str) -> str:
        message = self._messages.get(message_id)
        if message is None or not message["inflight"]:
            raise ValueError("message is not in flight")
        if message["attempts"] >= self.max_attempts:
            message["inflight"] = False
            self.dead.append(dict(message))
            del self._messages[message_id]
            return "dead"
        message["inflight"] = False
        message["visible_at"] = 0
        return "requeued"

    def extend(self, message_id: str, now: int) -> None:
        message = self._messages.get(message_id)
        if message is None or not message["inflight"]:
            raise ValueError("message is not in flight")
        message["visible_at"] = now + self.visibility

    def stats(self, now: int) -> dict:
        visible = [m for m in self._messages.values() if not m["inflight"] and m["visible_at"] <= now]
        inflight = [m for m in self._messages.values() if m["inflight"]]
        ages = [now - m["visible_at"] for m in visible]
        return {
            "queued": len(visible),
            "inflight": len(inflight),
            "dead": len(self.dead),
            "oldest_visible_age": max(ages) if ages else 0,
        }
