# Lab 3 — Doubles that admit what they are

**5 hours · 23 hidden tests · pass 70**

## Goal

Build `doubles.py`: a spy that records interactions, a stub that exhausts its script loudly, and an in-memory repository faithful enough to test against. The point is that each double makes a *specific* claim, and fails loudly when the claim is exceeded.

## Required interface

```python
class Spy:
    calls: list[tuple[str, tuple, dict]]
    def __getattr__(self, name): ...        # returns a recording callable
    def call_count(self, name: str | None = None) -> int
    def called_with(self, name: str, *args, **kwargs) -> bool
    def assert_called_once_with(self, name: str, *args, **kwargs) -> None

class UnexpectedCall(Exception):
    def __init__(self, name: str, args: tuple): ...

class Stub:
    def __init__(self, **script): ...       # name -> list of responses

class FakeRepo:
    def add(self, record: dict) -> None
    def get(self, record_id: str) -> dict | None
    def list(self, **filters) -> list[dict]
    def delete(self, record_id: str) -> bool
    def count(self) -> int
```

### `Spy`

`spy.send("a@example.com", subject="Hi")` records `("send", ("a@example.com",), {"subject": "Hi"})` and returns `None`. Any attribute name works, including one called twice. `calls` is in call order.

- `call_count()` counts all calls; `call_count("send")` counts that name only.
- `called_with` compares positional args exactly and requires the given keyword args to be a subset of the recorded ones (so a partial assertion on kwargs is allowed).
- `assert_called_once_with` raises `AssertionError` when the call happened zero times, more than once, or with different arguments; the message must contain the method name, the call count, and the expected arguments. When it happened once with matching arguments, it returns `None`.

### `Stub`

`Stub(send=["ok"], lookup=[0.92, 0.93])` gives `stub.send(...)` → `"ok"` on the first call and `UnexpectedCall` on the second; `stub.lookup(...)` → `0.92`, then `0.93`. Each name has its own queue, consumed in order.

- A response that is an exception *instance* is raised instead of returned (so `Stub(send=[TimeoutError("slow")])` simulates a failure).
- Asking for a name that was never scripted raises `UnexpectedCall` immediately.
- `UnexpectedCall` carries `.name` and `.args`; `str(exc)` contains both.

### `FakeRepo`

Records are dicts with an `"id"` string. Behaviour:

- `add` stores a deep copy; adding a duplicate id raises `ValueError("duplicate id: 'x'")`.
- `get` returns a deep copy, or `None`.
- `list` returns deep copies sorted by `id`, filtered by exact equality on each keyword (`list(status="paid")`).
- `delete` returns `True` if something was removed, `False` otherwise.
- `count` is the number of stored records.
- Mutating a returned copy must not change the store.

## What the hidden tests check

- Spy recording, order, counts by name, and kwargs-subset matching.
- The three failure messages of `assert_called_once_with` (never, twice, wrong args) and the pass case.
- Stub sequencing, per-name queues, exception instances, and unscripted names.
- `UnexpectedCall.name`, `.args`, and message content.
- FakeRepo duplicate ids, copying in both directions, sorting, filtering, deletion, and count.
- Independence of two repo instances.

:::terminal
$ python -c "import doubles; s=doubles.Spy(); s.send('a'); print(s.calls)"
$ python -m pytest tests/ -q
:::
