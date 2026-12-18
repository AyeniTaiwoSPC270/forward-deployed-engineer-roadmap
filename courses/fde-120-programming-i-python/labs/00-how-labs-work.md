# How this lab manual works

> Eight labs, one per week, each marked by tests you cannot argue with.

## The shape of a lab

```
lab-03-stockcheck/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  fixtures/         input files the tests and you both use
  submission/       you create this; it is what gets marked
```

Lab 1 is the exception: it also ships a `starter/` with six deliberately broken functions, because
reading a traceback is a skill you learn by repairing, not by writing from scratch.

Everything else gives you the interface and nothing else. `lab.md` names the file, the arguments,
the output and the exit codes — the same amount of information a customer gives you on a Monday.

## The loop

```bash
cd lab-03-stockcheck
mkdir -p submission
# write submission/stockcheck.py
python -m pytest tests/ -v
```

Read `lab.md` first, `tests/` never (until you are stuck and have used the hint ladder twice).
The tests are the contract; reading them first turns the lab into transcription, and transcription
is the one skill this programme will not pay for.

Copy `solution/` only after your tests are green — or after an hour of being genuinely stuck.
Then diff it against yours and write down, in one sentence, what the reference does differently.
That sentence is worth more than the mark.

## The order

| Lab | What you build | The skill it proves | Hours |
|---|---|---|---|
| 1 — Triage | repair six broken functions from tracebacks | reading errors instead of guessing | 4 |
| 2 — Textkit | slug, fold, stats and wrap a text file | strings, Unicode, encodings, exit codes | 4 |
| 3 — Stockcheck | a Markdown stock report from a CSV | csv, validation with row numbers, sorting with `None` | 4 |
| 4 — Parselog | a log summary with levels and top messages | regex, `Counter`, malformed accounting | 4 |
| 5 — Jsondig | a tiny `jq` over nested JSON | dicts, lists, error paths with context | 4 |
| 6 — Mergecontacts | merge two customer exports | grouping, sets, tie-breaks, writing CSV | 4 |
| 7 — Logreport | the same log tool as an importable package | modules, dataclasses, API vs CLI | 5 |
| 8 — Cleancrm | a CRM export cleaner with a rejects file | everything, on a realistic ticket | 6 |

Labs 3, 4, 6 and 8 are one skill in four costumes: parse a defined format, validate with line
numbers, compute, report deterministically. By the fourth you should be able to write the loop
from memory, and the capstone should feel like assembly rather than invention.

## Marking

Each lab is marked out of 100 by the hidden tests plus the rubric in its `lab.md`; the pass mark is
70. Labs are 40% of the course mark. The tests check behaviour — stdout, files, exit codes — never
the shape of your code, so a different design that meets the contract passes.

Run the tests from inside the lab directory. If a test fails, the assertion tells you what was
expected; use it, do not edit it.

## What "done" means

Not "the tests pass". Done means:

1. tests pass on a clean `submission/` with no stray files;
2. you can explain every exit code in `lab.md` without looking;
3. you deleted `submission/` and rebuilt it from your notes once;
4. you can name the bug the lab was designed to catch — off-by-one, encoding, `None` in a sort,
   a silent drop — and say how the test would have caught it in production.
