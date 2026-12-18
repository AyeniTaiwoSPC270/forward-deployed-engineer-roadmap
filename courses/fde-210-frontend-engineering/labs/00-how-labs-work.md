# How this lab manual works

> Three labs that make the React runtime execute: render, reconcile, schedule.

## Why Python

The book is React; the labs are Python, because they reimplement the *runtime*, not the app. Each lab takes a JSON description of elements, children or renders, and returns the output React would produce: HTML, a mount/update/unmount decision, a run/cleanup schedule. The algorithms are language-neutral — the reconciler in React is JavaScript, but "same key, same type, same position" is a rule you can implement in anything.

That keeps the course offline and deterministic: Python 3.10+, `pytest`, no `npm install`, no browser, no network. The React itself you write in the book exercises, in a real app, on your machine.

## Shape and loop

```
lab-02-reconcile/
  lab.md        specification, rubric, hint ladder
  solution/     reference answer
  tests/        hidden acceptance tests
  fixtures/     shared inputs
  submission/   you create this; it is marked
```

```bash
cd lab-02-reconcile
mkdir -p submission
# write submission/reconcile.py
python -m pytest tests/ -v
```

Every tool reads one JSON file and prints one JSON object. Exit `0` for a successful run (even when the answer is "this is invalid"), `64` for usage, `65` for bad input, `70` reserved.

## The order

| Lab | What you build | Hours | Tests |
|---|---|---|---|
| 1 — Render | element tree → escaped HTML, components expanded | 5 | 21 |
| 2 — Reconcile | mount/update/unmount, state preserved by identity | 5 | 17 |
| 3 — Effects | dependency comparison, cleanup ordering, StrictMode | 6 | 18 |

56 hidden tests. Labs are 40% of the course mark; each `lab.md` carries its rubric. A lab is done when the suite is green and you can explain, without the code, why an unkeyed prepend moves state and a keyed one does not.
