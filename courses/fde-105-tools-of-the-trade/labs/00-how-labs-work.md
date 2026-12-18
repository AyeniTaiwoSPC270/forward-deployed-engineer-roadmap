# How this lab manual works

> Four labs, one per week of hard work, each graded by tests that you cannot talk your way past.

## The shape of a lab

```
lab-02-clean/
  lab.md            the specification, the rubric and a hint ladder
  starter/          files to copy; dirty data is supplied, not invented
  solution/         the reference answer, present for labs 1–4
  tests/            the hidden acceptance tests
  submission/       you create this; it is what gets marked
```

Copy `starter/*` into `submission/`, read the acceptance criteria, build, then run:

```bash
python -m pytest tests/ -v
```

Do not read `tests/` before your first attempt. The tests are the contract, but reading them
turns the lab into transcription, and transcription is the one skill this programme will not
pay for.

## The order

| Lab | What you build | Why it is here |
|---|---|---|
| 1 — Audit | a read-only inventory script | proves you can walk a tree, handle spaces, and report a number you trust |
| 2 — Clean | a CSV normaliser with counters | proves you can parse text and decide what to reject |
| 3 — History | a repository with a deliberate history | proves you can make work reviewable, not just done |
| 4 — Backup | a nightly job with rotation and a log | proves you can write something that runs when nobody is watching |

Labs 1 and 2 are the two halves of every data job: measure the mess, then fix it, without
losing the evidence. Lab 3 is how the fix gets reviewed. Lab 4 is how the fix keeps happening
after you leave.

## The rules

1. **The tests are the contract.** If the brief and the tests disagree, the tests win and the
   disagreement is a bug worth reporting.
2. **Do not edit the tests.** The marker sees the diff. A changed assertion is a failed lab
   with extra steps.
3. **Every lab gets committed.** One commit called "done" is not a submission; the history is
   part of the evidence, and Lab 3 grades it directly.
4. **No script without a header.** `set -euo pipefail`, a usage block, and a comment saying
   what breaks the script. Six lines, every time, until it is reflex.
5. **Twenty minutes, then ask.** Three things tried, then the four-part question from chapter
   13: what I expected, what happened, what I tried, what I think it is.

## Marking

Each lab is 40% of the coursework mark; the exam is the other 60% of the course total.
Within a lab the rubric in `lab.md` is the authority. Labs are marked by running the tests,
then by reading the script: a passing suite with a destructive one-liner and no error handling
loses the "professional detail" marks.

A lab that fails its tests can still earn partial credit for the parts that pass. A lab that
deletes the tests earns nothing.

## Deadlines

Due Saturday of the lab's week, 23:59 your local time. Late is capped at 70% and still counts.
Two missed labs in a term means the term repeats — deliberately strict, because a three-year
plan only survives if missing a week has a clear and survivable price.
