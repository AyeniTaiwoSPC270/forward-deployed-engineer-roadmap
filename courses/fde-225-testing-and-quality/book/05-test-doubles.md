# Stubs, spies, fakes, and mocks

> Every double is a lie you chose to tell. Write down what the lie is, so the next person knows what the test does not prove.

A test double is anything that stands in for a real collaborator. The vocabulary comes from Gerard Meszaros and it is worth keeping straight, because "mock" is used for all four and the differences are exactly what determines whether a test is honest.

## The four doubles

**Stub** — returns canned answers. It exists to get the code past a dependency.

```python
class StubRates:
    def lookup(self, currency):
        return 0.92
```

**Spy** — a stub that records how it was called, so the test can assert on the interaction afterwards.

```python
class SpyMailer:
    def __init__(self): self.sent = []
    def send(self, to, subject, body): self.sent.append((to, subject))
```

**Fake** — a working implementation with a shortcut unsuitable for production. An in-memory user store instead of Postgres; a dictionary instead of Redis. Fakes are the most valuable double because they behave, not just respond.

```python
class FakeUserStore:
    def __init__(self): self.rows = {}
    def add(self, user): self.rows[user.id] = user
    def get(self, user_id): return self.rows.get(user_id)
```

**Mock** — a double pre-programmed with expectations that fails if the interaction does not happen as specified. Useful at hard boundaries; dangerous everywhere else, because it asserts on *how* the code talks, not on *what* it accomplishes.

:::box note "pytest's mock is all four"

`unittest.mock.Mock` is a chameleon: it stubs by default, records calls like a spy, and verifies like a mock when you write `assert_called_with`. The library does not tell you which one you need. That is your decision, and it is the decision that determines whether the test survives a refactor.

:::

## The rule that prevents most damage

**Do not mock what you do not own.** Mocking a third-party SDK couples your tests to that SDK's call shape. When the vendor renames a method or changes a signature, your tests still pass — because they mock the old name — while production breaks. The test has become a lie that costs maintenance.

Instead, wrap the third party in an adapter of your own, and fake the adapter:

```python
class PaymentGateway(Protocol):
    def charge(self, amount_cents: int, token: str) -> str: ...

class StripeGateway:            # real, tested once against a test key
    ...
class FakeGateway:              # used everywhere else
    ...
```

Now the vendor's API appears in exactly one file, and only that file's tests know about it. This is the "humble object" pattern: push the untestable part to the edge, keep the logic in the middle where it is pure.

## Test behaviour, not choreography

A test that asserts a sequence of internal calls is a test of the implementation:

```python
service.create_invoice(order)
repo.save.assert_called_once()
mailer.send.assert_called_once()
```

This breaks when you inline the mailer, batch the saves, or reorder independent steps — none of which is a behaviour change. Worse, it passes when the invoice is saved with the wrong total, because it never looked at the data.

Prefer asserting the outcome through a fake, where the outcome is visible:

```python
assert repo.rows[invoice.id].total_cents == 4200
assert mailer.sent == [("a@example.com", "Invoice 17", ...)]
```

Interaction assertions are justified when the interaction *is* the outcome: an email that must be sent exactly once, a payment that must not be retried, a webhook that must be idempotent. Say so in the test name: `test_charge_is_not_retried_after_decline`.

## Fakes need their own tests

A fake that diverges from the real thing is a bug factory: your tests pass against behaviour the production dependency does not have. Two defences:

**Contract-test the fake.** Run the same test suite against both implementations, parameterised by fixture. If the fake passes and the real one fails, the fake is wrong.

```python
@pytest.fixture(params=["fake", "sqlite"])
def store(request): ...
```

**Keep fakes small.** A fake that implements thirty methods will diverge on at least one. Implement only what the code under test uses, and raise `NotImplementedError` loudly for the rest, so an unexpected call is a failure rather than a silent default.

:::box warning "The mock that always passes"

A `Mock()` accepts any call and returns another `Mock()`. Code that does `if user.is_admin:` gets a truthy mock and takes the admin branch; code that iterates a mock gets nothing and loops zero times. Tests built on bare mocks can pass while exercising a branch that never runs in production. If you must use a bare mock, assert something about the result.

:::

## When a double is the wrong tool

If a test needs four doubles to run, that is a design signal, not a testing problem. The function has four collaborators because it does four jobs. Split it: one piece that fetches, one that decides, one that writes. The deciding piece then needs no doubles at all, and its tests are fast and honest.

The same signal appears when a double is hard to construct because the dependency is created inside the function (`datetime.now()`, `requests.get(...)`, `StripeClient()`). Dependency injection is not architecture astronautics; it is the minimum change that makes the seam testable.

:::practice "Replace one mock"

Find a test that uses `Mock()` for one of your own classes. Replace it with a hand-written fake that stores data in a dict. Then delete the interaction assertions and assert on the stored data instead. Note which assertions you could not replace — those are the real contracts.

:::

:::resources
WATCH | "Test doubles" — stubs, mocks, fakes explained with code | https://www.youtube.com/results?search_query=test+doubles+stubs+mocks+fakes+explained | 20 minutes; watch the fake example twice
READ | Martin Fowler, "Mocks Aren't Stubs" | https://martinfowler.com/articles/mocksArentStubs.html | the classic; read the conclusion first
READ | pytest docs, "How to monkeypatch/mock" | https://docs.pytest.org/en/stable/how-to/monkeypatch.html | `monkeypatch` is often enough and less invasive
:::
