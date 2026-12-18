# How the labs work

**7 labs · 33 hours of lab time · 139 hidden tests**

## What a lab is

Each lab is a directory with three parts:

```
lab-02-select/
  lab.md          the brief: interface, rules, marking, hints
  solution/       a reference answer you may read after you have attempted it
  tests/          hidden tests — do not edit these
```

You create `submission/` yourself and put your file there. The tests run against `submission/`, never against `solution/`. Copying the reference into `submission/` and calling it done is how you pass the test file and fail the exam.

## Running a lab

From inside a lab directory:

```bash
mkdir -p submission
cp solution/queries.sql submission/       # only after you have written your own
python -m pytest tests/ -q -p no:cacheprovider
```

On Windows, `-p no:cacheprovider` avoids a permission error when the test directory is open elsewhere. If your terminal mangles non-ASCII output, prefix with `PYTHONIOENCODING=utf-8`.

SQL labs (1–6) are graded by executing your `.sql` against a fixture database and comparing rows exactly — order included where the brief says so. Lab 7 is a Python program graded by running it as a subprocess and inspecting both its output and the database file afterwards.

## The six labs, and what each one is really testing

| Lab | Artefact | The habit |
|---|---|---|
| 1 | `schema.sql` | constraints instead of validation code |
| 2 | `queries.sql` | the logical order of a query, and total ordering |
| 3 | `queries.sql` | fan-out, anti-joins, and `ON` versus `WHERE` |
| 4 | `queries.sql` | denominators: what a number actually means |
| 5 | `queries.sql` | windows, and the tie-break that makes them stable |
| 6 | `indexes.sql` | reading a plan, and not adding the fourth index |
| 7 | `transfer.py` | atomicity and idempotency in a real file |

## Marking

| Component | Weight |
|---|---|
| Labs (7) | 40% |
| Examination | 25% (pass 70) |
| Oral defence of one lab | 15% |
| Code review of your SQL | 10% |
| Public artefact (a schema or a query set in a repo) | 10% |

A lab passes at 70% of its hidden tests. A lab that passes with `select *` or an f-string in production code is a lab that fails code review, and the review mark is separate on purpose.

## Exit codes (lab 7)

| Code | Meaning |
|---|---|
| 0 | ran, whatever the business outcome (`committed`, `rolled_back`, `duplicate`) |
| 64 | usage: wrong number of arguments |
| 65 | bad input: unparseable JSON, missing field, negative amount, unknown account |

The distinction matters: a rolled-back transfer is a correct program doing its job, so it exits `0` with `"status": "rolled_back"`. A malformed request is not a business outcome, so it exits `65` and prints nothing.

## Five rules that apply to every lab

1. **Read the whole brief before writing a line.** The acceptance criteria tell you what is measured; the hint ladder tells you the order to build in.
2. **Make it fail first.** Run the tests before you start. A red test file is a specification; a green one you have not read is a coincidence.
3. **One query at a time.** Run each statement in a scratch database and look at the rows before you trust them.
4. **No `select *`, no string-formatted SQL, no `date()` around an indexed column.** These three are marked, and they are the three you will see most often in review.
5. **Write down what surprised you.** One line per lab in a notes file. That file is what you revise from before the exam, and it is worth more than the reference solutions.
