# How this lab manual works

> Five labs that build the request pipeline by hand: route, validate, resolve, fail, page.

## Why the labs are Python, not FastAPI

The book writes FastAPI. The labs are plain Python command-line tools, and that is on purpose.

FastAPI is a thin layer over five mechanisms, and those mechanisms are where every production bug in a backend lives: path matching, boundary validation, dependency lifetime, exception dispatch, and cursor correctness. If you learn only the decorator, you learn to *call* the mechanism and you will not be able to debug it. So each lab makes one mechanism into an executable specification: a JSON input, a JSON output, hidden tests, and exit codes.

You will still write FastAPI — in the book, in the exam, and in your project. The labs sit underneath it. When `@app.get("/tickets/{id:int}")` returns a `422` you did not expect, you will know which of the two layers produced it.

No server, no network, no Docker during an exam. Python 3.10+, `pytest`, and the standard library are the whole toolchain.

## The shape of a lab

```
lab-03-deps/
  lab.md            the specification, the rules and a design prompt
  solution/         the reference implementation
  tests/            hidden acceptance tests (do not read first)
  submission/       you create this; it is the only thing marked
```

Every lab is a command-line tool with a JSON contract, exactly one JSON object on stdout, and documented exit codes. The contract is the specification. The tests check behaviour, never structure: no test imports your module or names your functions, so you are free to design the insides.

## The loop

```bash
cd lab-03-deps
mkdir -p submission
# write submission/deps.py
python -m pytest tests/ -q
```

Read `lab.md` until you can name which rule is failing. Reading `tests/` first turns the exercise into transcription, and the exam will not have the tests.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | the tool ran; a `404`, a `422` or a generic `500` is still a successful run |
| `64` | usage: wrong number of arguments |
| `65` | bad input: unreadable file, malformed JSON, invalid contract |
| `70` | the input is well-formed but the graph or operation is impossible (a dependency cycle) |

The distinction between `65` and a domain outcome is the point of the code: a malformed *registration* is a bug in your program, while a request that matches no route is a normal day. Both appear in the tests.

## What each lab is worth

Labs are 40% of the course mark. Each is marked 0–100, pass 70:

| | |
|---|---|
| Correctness on the happy path | 40 |
| Contract and error paths, including exit codes | 25 |
| Design: could another engineer extend this without rewriting it | 15 |
| Tests you wrote yourself, before the hidden ones | 10 |
| Explanation, in `NOTES.md`: one page, no code | 10 |

`NOTES.md` is not optional. If you cannot explain why registration order beats specificity, or why the override must skip sub-dependencies, you have copied an answer rather than learned one.

## Order and time

| Lab | Tool | Hours | Week |
|---|---|---|---|
| 1 | `route.py` — match a request to a handler | 5 | 30 |
| 2 | `validate.py` — schema in, typed value or field errors out | 5 | 31 |
| 3 | `deps.py` — resolve a provider graph once per request | 4 | 32 |
| 4 | `errors.py` — exception hierarchy to status, detail, headers | 5 | 33 |
| 5 | `paginate.py` — keyset pagination with an opaque cursor | 5 | 34 |

Do them in order. Lab 2's error objects reappear in lab 4's responses, and lab 3 assumes you already think in graphs of names. Attempting lab 5 first is the most common way to lose a week.

## Marks come from the boring cases

Every lab has at least four tests for bad input and at least two for a boundary. They are not padding. A backend engineer is paid for the `404` that is actually a `405`, the `true` that passed an integer check, the page that repeats a row at 3 a.m. All three are in this manual.
