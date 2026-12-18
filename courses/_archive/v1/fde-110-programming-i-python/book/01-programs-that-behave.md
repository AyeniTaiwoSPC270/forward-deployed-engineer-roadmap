# Programs that behave

> A script you ship to a customer is judged on four things: does it read its input, does it decide correctly, does it survive bad data, and does it pass a test somebody else wrote. Everything in these eight weeks serves those four.

## From a script to a program

This runs, and it is not a program:

```python
name = input("Name: ")
print("Hello, " + name)
```

It has no boundary between "the part that gets data" and "the part that decides"; it
cannot be tested without a human typing; and if `name` is empty it says `Hello, ` and
returns success. Every week of this course moves a piece of that mess into a function
with a name, an input, an output and a failure mode.

The target shape is this:

```python
def greet(name: str) -> str:
    """Return a greeting. Raise ValueError if the name is blank."""
    if not name or not name.strip():
        raise ValueError("name must not be blank")
    return f"Hello, {name.strip()}"
```

Four lines of body, one clear promise, one clear refusal. Callers do not have to read it
to use it.

## Values have types, and types have consequences

| Type | Example | Trap |
|---|---|---|
| `int` | `42` | division produces `float` — `7 / 2` is `3.5` |
| `float` | `3.5` | `0.1 + 0.2 != 0.3`; never compare money with `==` |
| `str` | `"south"` | immutable; every method returns a new string |
| `bool` | `True` | `bool("False")` is `True` — a non-empty string is truthy |
| `None` | `None` | the absence of a value, and a whole class of bugs |

That last row is the one that costs money. `None` means "we do not know". A function
that returns `0` when it means "unknown" has told a lie that will end up in a report.

:::box note "f-strings are the whole formatting story"
`f"{name}: {total:,.2f} items"` gives you variables, thousands separators and rounding
in one expression. You will still meet `%` and `.format()` in older code; write
f-strings in new code.
:::

## Functions: the four rules

1. **One job.** If the name needs "and", it is two functions.
2. **Arguments in, return out.** Do not read globals, do not print the answer as a side
   effect of computing it. Printing is a caller's decision.
3. **Say what it accepts.** Type hints are documentation the tools can check:
   `def parse(amount: str) -> float:`.
4. **Refuse early.** Validate at the top, then write the happy path without indentation
   creeping rightwards.

That last rule is the difference between code that reads like this:

```python
def shipping_cost(weight_kg: float, express: bool) -> float:
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    base = 4.50 + weight_kg * 1.20
    return round(base * 1.75, 2) if express else round(base, 2)
```

and code where the real logic is buried four levels deep inside `if weight_kg > 0:`.

## Conditionals without the trap

Python's `and`/`or` return values, not booleans: `user or "anonymous"` works, and
`if items:` is the idiomatic "is this non-empty". Both are fine. What is not fine is
using them to hide a missing case. `user or "anonymous"` silently forgives a bug
upstream; `if user is None: raise ...` does not.

Watch the classic:

```python
if role == "admin" or "owner":   # always True — the second clause is a truthy string
    ...
```

If it can be true regardless of your variable's value, it is a bug, not a condition.

## The `A1` shape: a CLI that validates

`A1` asks for a unit converter. The grade does not come from the conversion arithmetic —
that is two multiplications. It comes from what happens when somebody types this:

:::terminal
$ python convert.py 12 kg lb
26.4555 lb
$ python convert.py 12 kg
usage: convert.py VALUE FROM TO
$ python convert.py twelve kg lb
error: VALUE must be a number, got 'twelve'
$ python convert.py 12 stone lb
error: unknown unit 'stone'; try one of: kg, g, lb, oz
:::

Three of those four lines are failure paths, and they are most of the marks. A tool that
only works on the input you had in mind is a demo, not a tool.

:::practice "Convert one thing properly"
Write `convert(value, from_unit, to_unit) -> float` as a pure function with a lookup
table of conversion factors, then a `main()` that parses arguments and prints results or
errors. Test the function in the REPL with five calls before you ever run `main()`.
:::

## Why this matters on a deployment

Every one of these habits exists because of a specific 2 a.m. call. A function with one
job can be fixed without breaking the rest. A function that refuses bad input tells you
what the customer's data actually contained, which is information. A script that prints
"success" while writing an empty file costs you a week of trust.

:::checklist
- Can you explain, for one function you wrote this week, what it does not accept?
- Does anything in your program read input outside a function?
- Could a stranger call your function correctly without reading its body?
:::
