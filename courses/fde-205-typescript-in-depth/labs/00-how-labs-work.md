# How this lab manual works

> Five labs that make the type checker executable: assign, narrow, infer, map, parse.

## Why these labs are Python

The book is TypeScript; the labs are Python. That is deliberate. Every lab reimplements the *algorithm* the compiler runs, and the algorithm is language-neutral: a JSON document describes the types, a JSON document describes the input, and the tool returns a JSON verdict. Writing the checker yourself is the only way to stop treating type errors as weather.

There is no `tsc` on the machines this programme targets, no network install during an exam, and no browser requirement. Python 3.10+ and `pytest` are the entire toolchain — the same as the rest of the programme.

## The shape of a lab

```
lab-03-infer/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  fixtures/         input files the tests and you both use
  submission/       you create this; it is the only thing marked
```

Every lab is a command-line tool with a JSON contract, one JSON object on stdout, and documented exit codes. The contract is the specification: read it before writing code, and test the error paths, because a third of the marks are there.

## The loop

```bash
cd lab-03-infer
mkdir -p submission
# write submission/infer.py
python -m pytest tests/ -v
```

Read `lab.md`, not `tests/`, until you can say which acceptance criterion is failing. The tests are the contract; reading them first turns the exercise into transcription.

## Exit codes

| Code | Meaning |
|---|---|
| `0` | the tool ran; a refusal is still a successful run |
| `64` | usage: wrong number of arguments |
| `65` | bad input: unreadable file, invalid JSON, malformed type or schema |
| `70` | reserved for a bug (never used by the reference solutions) |

An empty stdout on every failure is part of the contract: a caller parsing stdout must never receive a half-written object.

## The order

| Lab | What you build | What it proves | Hours | Tests |
|---|---|---|---|---|
| 1 — Assign | structural assignability with reasons and paths | why `X` is not assignable to `Y` | 5 | 29 |
| 2 — Narrow | control-flow narrowing over unions | why the compiler believes what it believes in a branch | 5 | 28 |
| 3 — Infer | generic inference with constraints | what `T` becomes at a call site | 5 | 23 |
| 4 — Map | mapped and conditional type evaluation | what `Partial`, `keyof`, `Omit` actually do | 5 | 28 |
| 5 — Parse | a runtime schema parser with field errors | where types meet untrusted data | 6 | 26 |

134 hidden tests in total. A lab is "done" when its suite is green **and** you can explain each refusal reason without looking at the code.

## How the labs are marked

Labs are 40% of the course. Each lab's rubric is in its `lab.md`, and the pass mark is 70. The marker runs the hidden tests against `submission/` and then reads the code for the criteria the tests cannot see: whether the error paths are real, whether the recursion carries its path, and whether validation happens before checking.

Keep `submission/` clean. The tests run `python <submission>/<tool>.py`, so a helper module beside it is fine, an undeclared dependency is not.
