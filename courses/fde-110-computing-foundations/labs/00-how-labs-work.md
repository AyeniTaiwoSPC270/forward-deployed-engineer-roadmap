# How this lab manual works

> Five labs, one per week, each graded by numbers you cannot talk your way past.

## The shape of a lab

```
lab-02-subnet/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  submission/       you create this; it is what gets marked
```

There is no `starter/` in most of these labs, and that is deliberate: the interface is the
starter. `lab.md` tells you the filename, the arguments, the output shape and the exit codes.
That is the same amount of information a customer gives you.

Build in `submission/`, then run:

```bash
python -m pytest tests/ -v
```

Do not read `tests/` before your first attempt. The tests are the contract, and reading them
first turns the lab into transcription — the one skill this programme will not pay for.

## The order

| Lab | What you build | Why it is here |
|---|---|---|
| 1 — Measure | a script that reports a machine's CPU, memory and disk | proves you can read the system instead of guessing from a screenshot |
| 2 — Addresses | IPv4 prefix arithmetic without `ipaddress` | proves you understand the bit that every network bug turns on |
| 3 — DNS | a zone linter with eight issue kinds | proves you can parse a declarative file and check invariants |
| 4 — HTTP | a raw response parser, chunked and binary-safe | proves you can work at the byte level when the framework lies |
| 5 — Ship | a three-page site plus nine measurements | proves you can deploy something and report evidence |

Labs 2, 3 and 4 are the same skill in three costumes: parse a defined format, compute, report
findings deterministically. Once you have done it three times you will do it in an interview
without notes.

## The rules

1. **The tests are the contract.** If the brief and the tests disagree, the tests win and the
   disagreement is a bug worth reporting.
2. **Do not edit the tests.** A changed assertion is a failed lab with extra steps.
3. **Exit codes matter.** `64` for usage, `65` or `66` for bad input, `1` for findings, `0` for
   clean. A tool that returns 0 on failure cannot be used in a pipeline, which is where tools
   live.
4. **Nothing on stdout when you fail.** Half a report is worse than none: a script that prints
   four fields and then exits 66 has taught its caller to parse garbage.
5. **Twenty minutes, then ask.** Three things tried, then the four-part question: what I
   expected, what happened, what I tried, what I think it is.

## Marking

Each lab is 20% of the lab mark; labs are 40% of the course total, the exam 25%, the oral
defence 15%, code review 10% and the public artefact 10%. The rubric inside each `lab.md` is the
authority within a lab.

Labs are marked by running the tests, then by reading the code. A passing suite built on
`eval`, a swallowed exception or a hard-coded fixture loses the professional-detail marks; the
suite passing is necessary, not sufficient.

## A note on the fixtures

Labs 1, 3 and 4 include fixture files (`fixtures/`). They exist so you can develop on a Windows
laptop with no Linux box and no network: the machine's `/proc` is a text file, a zone file is
text, and a captured HTTP response is bytes. Every fixture is small enough to read by hand, and
you should read them — a fixture you have not read is a test you do not understand.

## Deadlines

Due Saturday of the lab's week, 23:59 your local time. Late is capped at 70% and still counts.
Two missed labs in a term means the term repeats — deliberately strict, because a three-year
plan only survives if missing a week has a clear and survivable price.
