# Type hints, and reading code you did not write

> You will spend more time reading code than writing it. Typed code is code that can be read faster, and by tools as well as people.

Type hints do nothing at runtime. That sentence is both true and misleading: they do nothing *in the interpreter*, and they do a great deal in the editor, in review, and in the head of the person who reads the function six months later.

## The basics

```python
def total(amounts: list[float], *, include_zero: bool = False) -> float:
    ...
```

- `list[float]` — a list of floats. Built-in generics work from 3.9.
- `bool` — the type of the keyword-only parameter.
- `-> float` — what comes back.
- `| None` — the value may be absent (3.10+; `Optional[float]` before).

The common types:

| Type | Meaning |
|---|---|
| `int`, `str`, `float`, `bool` | primitives |
| `list[str]`, `dict[str, int]`, `tuple[int, str]`, `set[str]` | containers |
| `str \| None` | maybe a string |
| `Sequence[str]` | anything list-like, read-only |
| `Mapping[str, int]` | anything dict-like, read-only |
| `Callable[[int], str]` | a function |
| `Iterable[dict]` | something you can loop over |

`Sequence` and `Mapping` in parameters are the professional habit: they accept lists, tuples and custom types, where `list` would force a copy.

## What hints give you

1. **Editor autocomplete and inline errors.** `amounts.app` suggests nothing, because the editor knows it is a float.
2. **A checker** can find the bug where you pass a string to `int` arithmetic. `mypy` or `pyright` is optional here; the hints are useful without it.
3. **Documentation at the call site.** `def retry(fn: Callable[[], T], attempts: int = 3) -> T` says more than a paragraph.
4. **Design pressure.** Writing `-> dict[str, Any]` is often the moment you realise the function should return a dataclass.

They are not validation. `total([None])` runs and fails at runtime, because Python does not check.

## Hints at the boundaries

The highest-value places to annotate:

- public functions (the ones another module calls);
- functions that parse external data — the hints document what you promise;
- the return of anything that can be `None`.

```python
def find_user(email: str) -> User | None:
    ...
```

That signature forces the caller to handle absence, which is the single most useful piece of documentation a function can carry.

Inside a 12-line helper, annotations add noise for no benefit. Use judgement.

## `dataclass` and hints together

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Event:
    at: datetime
    level: str
    service: str
    line: int
```

The dataclass turns annotations into code: fields, constructor, repr, equality. Hints and dataclasses are the same idea — say what the data is, once — expressed in two places.

## Protocols, in one page

Sometimes you want to accept "anything with a `.read()` method" without inheriting from a class:

```python
from typing import Protocol

class Readable(Protocol):
    def read(self) -> str: ...

def parse(source: Readable) -> list[str]:
    return source.read().splitlines()
```

`Protocol` is structural typing: the caller's object does not need to inherit, only to have the method. Use it when you want duck typing with editor support. File objects, sessions and fakes all fit.

## Reading an unfamiliar codebase

The order that works:

1. **README, then the entry point.** `pyproject.toml` or `setup.py` names the package; `__main__.py` or `cli.py` is the front door.
2. **Follow one request end to end.** Pick the simplest command and trace it: CLI → handler → data layer → output. You now have the spine.
3. **Find the data types.** Dataclasses, models and schemas tell you what the system believes about the world.
4. **Find the tests.** Tests are executable documentation; they show intended behaviour and edge cases, and they rarely lie.
5. **Find the boundaries.** Where does I/O happen? Where is the database? Where is the external API? Bugs cluster there.
6. **Only then** read the file you actually need to change.

```bash
# useful, and not obvious
git log --oneline -20            # what changed recently
git log -S "def summarise"       # when a function appeared
grep -rn "TODO" --include="*.py" .
```

The most valuable of those is `git log -S`, which finds the commit that introduced a string. It is how you learn why code is the way it is.

## Asking good questions about code

Bad: "how does this work?"
Good: "this function takes the rows and returns a dict keyed by service — where is the deduplication that makes the key unique?"

A good question names what you already understand and where the model breaks. It gets an answer in one message and makes you look competent.

## Naming, one last time

```python
def calc(d, t):           # no
def mean_latency(rows, seconds):   # yes
```

- Functions: verb phrases (`load_rows`, `is_valid`, `to_json`).
- Booleans: `is_/has_/can_` (`is_active`, `has_retries`).
- Collections: plural (`rows`, `errors`).
- Units in the name when it is ambiguous: `timeout_seconds`, `amount_cents`, `size_bytes`. The unit bug is the most common production bug that naming can prevent.

## The review checklist for your own code

Before you call something done:

1. Run it from a different directory; does it still find its files?
2. Run it with no arguments; is the usage message useful?
3. Run it with bad input; is the error naming the value?
4. Run it twice; is the output identical?
5. Read the diff as if someone else wrote it; what would you ask?
6. Delete a line; does a test fail? If not, the test is decoration.

That last one is the professional habit that separates a suite from a ritual.

:::practice "Annotate and explain"
Take your `logreport` package and:

1. annotate every public function and the `Event`/`Report` dataclasses;
2. replace any `list` parameter that is only iterated with `Sequence`;
3. run the code and confirm nothing changed (hints are not enforcement);
4. write a five-line "how to read this codebase" note for a new contributor: entry point, data types, where I/O lives, where tests are.

Post the note. It is the artefact a reviewer would find most useful.
:::

## What good looks like

Good typed Python annotates public boundaries, uses dataclasses for records, prefers `Sequence`/`Mapping` in parameters, and documents absence with `| None`. It reads top-down: entry point, data types, boundaries, tests.

The measure of readable code: a competent stranger can find the line to change in ten minutes, and can say why it is that line.

:::resources
WATCH | Type hints, and reading code you did not write — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+type+hints+reading+code+did+write | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
