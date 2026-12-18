# Classes, dataclasses, and when not to write either

> A class is a bundle of data and the operations that keep that data valid. If the operations are missing, you wrote a dict with extra steps.

Most beginner material teaches classes through animals, vehicles and inheritance hierarchies. That produces code nobody ships. This chapter teaches the small number of cases where a class earns its keep, and the dataclass that makes the common case three lines.

## When a class is the right tool

A class is worth writing when three things are true:

1. Several values belong together and must stay consistent.
2. There are operations that maintain that consistency.
3. The thing has a name in the problem domain — `Invoice`, `RetryPolicy`, `Connection`.

A dict holds the same data, and is the right choice when the keys are data (from a CSV, an API) rather than a fixed schema. The difference: `{"id": 1, "amount": 10}` is a record; `Invoice(id=1, amount=Decimal("10.00"))` is a concept.

## The minimal class

```python
class RetryPolicy:
    def __init__(self, attempts: int = 3, base: float = 0.5):
        if attempts < 1:
            raise ValueError("attempts must be at least 1")
        self.attempts = attempts
        self.base = base

    def delay(self, attempt: int) -> float:
        return self.base * 2 ** (attempt - 1)
```

`__init__` initialises an instance; `self` is the instance. Validation belongs in `__init__` because that is the only place every instance passes through. A `RetryPolicy(attempts=0)` that fails later is a bug with a delayed fuse.

## `__repr__`, `__eq__`, and why they matter

```python
class RetryPolicy:
    ...
    def __repr__(self):
        return f"RetryPolicy(attempts={self.attempts!r}, base={self.base!r})"

    def __eq__(self, other):
        if not isinstance(other, RetryPolicy):
            return NotImplemented
        return (self.attempts, self.base) == (other.attempts, other.base)
```

Without `__repr__`, printing an object gives `<RetryPolicy object at 0x7f...>`, which is useless in a log or a traceback. Without `__eq__`, two policies with the same values are unequal, which breaks tests and set membership.

If you define `__eq__`, you must define `__hash__` (or set it to `None`) — otherwise the object becomes unhashable, and Python is right to do that.

## Dataclasses: the same thing, less code

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Invoice:
    id: int
    customer: str
    amount_cents: int
    tags: tuple[str, ...] = ()

    def total(self) -> str:
        return f"£{self.amount_cents / 100:.2f}"

invoice = Invoice(1, "Ada", 1250)
print(invoice)                 # Invoice(id=1, customer='Ada', amount_cents=1250, tags=())
```

`@dataclass` generates `__init__`, `__repr__` and `__eq__` from the annotations. `frozen=True` makes instances immutable and hashable, so they can be dict keys and cannot be changed by accident.

Options worth knowing:

| Option | Effect |
|---|---|
| `frozen=True` | immutable, hashable |
| `slots=True` | less memory, faster attribute access, no dynamic attributes |
| `order=True` | comparison operators by field order |
| `kw_only=True` | all fields keyword-only |
| `field(default_factory=list)` | a fresh mutable default per instance |

```python
@dataclass
class Run:
    id: str
    rows: list[dict] = field(default_factory=list)   # never default to []
```

That last line is the fix for the mutable-default trap from chapter 2, expressed once instead of remembered.

## Validation in dataclasses

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Port:
    number: int

    def __post_init__(self):
        if not 1 <= self.number <= 65535:
            raise ValueError(f"port out of range: {self.number}")
```

`__post_init__` runs after the generated `__init__` and is where invariants live. With `frozen=True`, use `object.__setattr__` if you need to normalise a value in `__post_init__` — or better, accept the value as given and validate only.

## Methods, properties, and the difference

```python
@dataclass(frozen=True)
class Reading:
    celsius: float

    @property
    def fahrenheit(self) -> float:
        return self.celsius * 9 / 5 + 32
```

A property is a method that looks like an attribute. Use it when the computation is cheap, deterministic and has no side effects. If it hits the network or reads a file, make it a method so the caller knows something is happening.

## Composition over inheritance

Inheritance is for "is a kind of", and it couples the child to the parent's internals forever. Most of the time you want composition: an object that *has* another object.

```python
# inheritance: every subclass depends on every base method
class Notifier: ...
class EmailNotifier(Notifier): ...
class SlackNotifier(Notifier): ...

# composition: the policy is a value the sender holds
@dataclass
class Sender:
    transport: object          # anything with .send(text)
    retries: RetryPolicy

    def notify(self, text: str) -> None:
        self.transport.send(text)
```

The second is easier to test (pass a fake transport), easier to change (swap one field) and avoids the fragile-base-class problem. Use inheritance when the framework demands it (exceptions, `Exception`, some libraries); otherwise compose.

If you do subclass, keep hierarchies one level deep and make base classes abstract:

```python
from abc import ABC, abstractmethod

class Transport(ABC):
    @abstractmethod
    def send(self, text: str) -> None: ...
```

An abstract method makes the contract explicit and fails at instantiation, not at 03:00.

## Dunder methods, selectively

```python
class Batch:
    def __init__(self, rows):
        self.rows = list(rows)

    def __len__(self):
        return len(self.rows)

    def __iter__(self):
        return iter(self.rows)

    def __getitem__(self, index):
        return self.rows[index]
```

Implementing `__len__`, `__iter__` and `__getitem__` makes your object behave like a collection: `len(batch)`, `for row in batch`, `batch[0]`. That is the good kind of dunder — it makes the object usable with language features.

The bad kind is an operator overload that surprises: `+` on two objects meaning "merge and deduplicate" is clever, and clever is a cost.

## A worked example: a validated record type

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Event:
    service: str
    level: str
    at: datetime
    message: str

    def __post_init__(self):
        if not self.service:
            raise ValueError("service is required")
        if self.level not in {"DEBUG", "INFO", "WARN", "ERROR"}:
            raise ValueError(f"unknown level: {self.level!r}")
        if self.at.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")

    @property
    def is_error(self) -> bool:
        return self.level == "ERROR"
```

Sixteen lines, and it is impossible to create an invalid event. That is what a class is for: it makes the invalid state unrepresentable, so the rest of the program can stop checking.

:::practice "Model a report row"
Write `Sale` as a frozen dataclass with `region: str`, `amount_cents: int`, `at: datetime`, and a `tags: tuple[str, ...] = ()`.

Add `__post_init__` validation: region non-empty, amount non-negative, timestamp aware, tags unique.

Add a property `amount` returning a string with two decimals and a currency symbol.

Then write three constructions: a valid one, one with a negative amount, one with a naive datetime. Paste the two tracebacks; they are the deliverable.
:::

## What good looks like

Good classes are small, validated on construction, immutable when they can be, and defined by what they guarantee rather than what they contain. Good code uses dataclasses for records, composition for behaviour, and plain dicts for data whose schema comes from outside.

The professional test: could you hand this class to another developer with a one-line docstring and have them use it correctly? If the answer needs a paragraph, the class is doing too much.

:::resources
WATCH | Classes, dataclasses, and when not to write either — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+classes+dataclasses+write+either | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
