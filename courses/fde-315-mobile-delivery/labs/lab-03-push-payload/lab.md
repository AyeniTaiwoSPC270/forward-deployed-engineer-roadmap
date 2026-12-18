# Lab 3 — Push payloads

**3 hours · 19 hidden tests · pass 70**

Build `push.py`: validate notification payloads, route them to a screen, choose the Android channel, compute a collapse key, and distinguish silent data messages.

## Interface

```python
def validate_payload(payload) -> list[str]
def route_for(payload) -> str
def channel_for(payload) -> str
def collapse_key(payload) -> str | None
def is_silent(payload) -> bool
```

## Rules

- Types: `order`, `message`, `promo`, `system`. Every type except `system` requires a string `data.id`.
- A `notification` block, when present, needs non-empty `title` and `body`. No notification is a valid silent message.
- `route_for` returns `/orders/{id}`, `/messages/{id}`, `/promotions/{id}`, `/settings`; any invalid payload returns `/inbox`.
- Channels: orders, messages, promotions, system; unknown → `default`.
- Collapse keys: `type:id` for order/message, the type for promo/system, `None` when insufficient.
- `validate_payload` raises only for a non-dict payload.

## Tests check

Valid and silent payloads, missing fields, bad types, system without id, empty payload, routing and fallback, channels, collapse keys, and non-dict rejection.

:::checklist
- Tapping a notification with the app killed lands on the right screen.
- Signed-out taps show a login screen and return afterwards.
- Promotions use a channel the user can mute.
:::
