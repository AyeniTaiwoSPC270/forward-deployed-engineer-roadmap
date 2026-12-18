# How the labs work

> A lab is not homework. It is a specification with acceptance tests, and the tests are the only opinion that counts.

## The shape of every lab

Each lab folder contains four things:

```
lab-03-orders-report/
  lab.md            the specification, rubric and hint ladder
  starter/          files to copy, including deliberately dirty data
  tests/            the hidden acceptance tests
  submission/       you create this; it is what gets marked
```

You read `lab.md`, copy `starter/` into `submission/`, and build until `python -m pytest
tests/ -v` passes. The tests are hidden in the sense that you should not read them before
your first attempt: reading them turns the lab into transcription.

## The rules

1. **The tests are the contract.** If the spec and the tests disagree, the tests win, and you
   should report the disagreement — that is a real bug in the course and worth knowing about.
2. **Do not edit the tests.** If you change an assertion to make it pass, you have learned
   nothing and the marker will see it in the diff.
3. **Commit as you go.** A lab with one commit called "done" teaches you nothing about how
   work is reviewed.
4. **Write the decision down.** Every lab has at least one judgement call. One sentence at the
   top of your submission is enough.
5. **Ask after twenty minutes.** Three things tried, then ask with the four-part question from
   chapter 8.

## Deadlines and late work

Labs are due on the Sunday of their week. A late lab is capped at 60% and still counts. A lab
never submitted counts as zero, and two zeros in a term means the term repeats.

This is deliberately strict: a three-year plan survives missed weeks only if the cost of
missing one is clear and survivable.

## How a lab is marked

| Component | Weight | What the marker looks for |
|---|---|---|
| Acceptance tests | 50% | All tests pass, unmodified |
| Rubric criteria | 30% | The behaviours the tests cannot see: readable output, honest reporting, sensible decisions |
| Code review | 10% | Naming, structure, no dead code, comments where the why is not obvious |
| Commit history | 10% | Incremental commits with messages that explain why |

The oral defence can override the test result downward: if you cannot explain a line you
submitted, the lab is not yours and the mark reflects that.

## The hint ladder

Every lab ends with four hints in escalating order. Use them in order, and note which one
unblocked you. If hint 4 was needed, reread the relevant chapter before the next lab — the
ladder is diagnostic information about your understanding, not just a rescue.

## When the tests will not run

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: pytest` | Wrong virtual environment | Activate `.venv`, reinstall |
| `no tests ran` | You are in the wrong folder | Run from the lab folder, not from `tests/` |
| `fixture not found` | Test file copied out of place | Tests must stay in `tests/` |
| `FileNotFoundError: submission/...` | You did not copy the starter | Copy `starter/` to `submission/` |
| Everything passes instantly | You edited the tests | Restore them from the repository |

## The submission checklist

Before you call a lab finished:

:::checklist
- `submission/` contains every file the spec asks for
- `python -m pytest tests/ -v` passes without edits to `tests/`
- The output is readable by a person who has not read the spec
- Your decision note is at the top of the main file
- At least three commits, with messages that explain why
- The lab is pushed to your public repository, if the lab asks for it
- The score is recorded in `progress/labs.csv`
:::
