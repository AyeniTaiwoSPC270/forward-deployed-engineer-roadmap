# How the six labs work

**34 lab hours · 141 hidden tests · pass 70 per lab**

These labs build the toolkit the book argues for. Each one is a small library or command-line tool that you will use on real projects afterwards — not an exercise to be deleted. The hidden tests treat your code the way a reviewer would: exact behaviour, exact messages, and the edge cases that make a suite trustworthy.

## The six labs

| # | Folder | Build | Hours | Tests |
|---|---|---|---|---|
| 1 | `lab-01-expect` | `expect.py` — assertions with path-level diffs | 5 | 23 |
| 2 | `lab-02-factory` | `factory.py` — deterministic, validating test data | 4 | 28 |
| 3 | `lab-03-doubles` | `doubles.py` — spy, stub, fake repository | 5 | 23 |
| 4 | `lab-04-mutate` | `mutate.py` — AST mutation engine and score | 6 | 19 |
| 5 | `lab-05-flaky` | `flaky.py` — repeat, classify, quarantine | 5 | 29 |
| 6 | `lab-06-gate` | `gate.py` — the CI quality gate | 6 | 19 |

Total: 31 hours of building, plus 3 hours of review and rewriting — 34 hours, which is the lab allocation for a 3-credit course at 15 hours per week.

## The rhythm of a lab

1. **Read `lab.md` end to end before writing anything.** The interface section is a contract; the hidden tests are written against it to the character.
2. **Build the smallest version that satisfies the interface.** Run it by hand once, as the `:::terminal` block shows.
3. **Write your own tests first** — this is a testing course, and the method is the point. At minimum: the happy path, each error message, and one boundary.
4. **Copy your solution into `submission/`** and run the hidden tests.
5. **Read every failure, not just the summary.** If a message is unclear, that is a defect in your code or in your understanding, and both are worth fixing.
6. **Rewrite one thing after passing.** A lab is not finished when it is green; it is finished when you would show it to a reviewer.

:::terminal
$ cd lab-01-expect
$ cp -r solution submission
$ python -m pytest tests/ -q
........ 23 passed in 0.15s
:::

## Submission rules

- The submission directory is `submission/`, inside the lab folder. Only files there are graded.
- Labs 1, 2, 3, and 5 are **modules**, imported by the hidden tests. Keep the file names and function signatures exactly as specified. Do not add an `if __name__ == "__main__"` requirement to them.
- Labs 4 and 6 are **CLIs**, invoked as `python mutate.py input.json` and `python gate.py results.json`. stdout must be valid JSON; stderr carries errors; exit codes are part of the contract.
- Standard library only. `pytest` may be used in your own tests, never inside a submitted module.
- No network access, no reading files outside the lab folder, no writing outside `tmp_path`-style temporary locations.

## Marking

Each lab is marked out of 100 from the hidden tests:

| Band | Criterion |
|---|---|
| 90–100 | all tests pass, code is readable, no duplicated logic |
| 70–89 | all tests pass; some structure or naming is clumsy |
| 50–69 | one or two tests fail, or a required behaviour is missing |
| 0–49 | does not import/run, or the interface is not implemented |

**70 is a pass.** Below 70 you rewrite and resubmit; there is no penalty for a resubmission, and no cap on the resubmitted mark. The exam assumes every lab has passed.

## Exit codes and output discipline

For the two CLI labs:

| Code | Meaning |
|---|---|
| 0 | success; stdout is the documented JSON |
| 1 | (gate only) the evidence failed the policy |
| 2 | invalid input; stderr explains, stdout is `null` |

Errors go to stderr. A program that prints a traceback to stdout has failed the lab even if the logic is right, because the hidden tests parse stdout.

## Honest notes

- These labs are graded by tests you cannot read in advance. The tests are strict about wording where the lab specifies wording, because failure messages are part of the product in this course.
- If a hidden test seems to contradict `lab.md`, the lab manual wins and you should say so in your review — that has happened once in the programme and the test was fixed.
- Labs 4 and 6 are the hardest. Budget the full six hours, and do not start them after 21:00.

:::checklist
- I read the whole lab before coding.
- I wrote my own tests for the happy path, each error, and a boundary.
- My submission runs from a clean copy of `submission/`.
- I read at least one hidden-test failure in full before fixing it.
- I rewrote one thing after the suite went green.
:::
