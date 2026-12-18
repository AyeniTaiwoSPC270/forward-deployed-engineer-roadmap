# How the four labs work

**20 lab hours · 106 hidden tests · pass 70 per lab**

The labs in this course build the tools a forward deployed engineer uses to make other people's work reviewable: a diff scanner, a release-notes generator, a documentation checker, and a pipeline planner. Each is a CLI, because each has to run in CI, on a machine that has no editor and no patience.

## The four labs

| # | Folder | Build | Hours | Tests |
|---|---|---|---|---|
| 1 | `lab-01-diff-review` | `review.py` — risk findings from a unified diff | 5 | 26 |
| 2 | `lab-02-release-notes` | `notes.py` — semver bump and changelog from commits | 4 | 28 |
| 3 | `lab-03-docs-check` | `doccheck.py` — README, links, and ADR checks | 4 | 27 |
| 4 | `lab-04-pipeline` | `plan.py` — validate, stage, and price a job graph | 5 | 25 |

Eighteen hours of building plus two of review, which is the lab allocation in a 60-hour, 2-credit course.

## The contract for every lab

All four are command-line tools with the same shape:

```
python <tool>.py <input>
```

- **stdout** is one JSON object, indented, UTF-8.
- **stderr** carries human-readable errors only.
- **exit 0** means success; **exit 1** means a policy result (blocking findings, over budget); **exit 2** means the input was unusable, and stdout is exactly `null`.
- Each module also exposes a pure function the hidden tests import: `review`, `build`, `check`, `plan`. Keep those names and signatures exactly.

That split matters: the function is testable without a subprocess, and the CLI is testable as a program. Both are graded.

## The rhythm

1. Read `lab.md` fully; the rules are exact, including message strings.
2. Build the pure function first, and call it from `main`.
3. Write your own tests: one happy path, one policy failure, one invalid input, one boundary.
4. Copy `solution/` into `submission/` and run the hidden tests.
5. Fix the code, not the test. If a message differs by a word, the message is part of the interface.
6. Rewrite one function after the suite is green.

:::terminal
$ cd lab-04-pipeline
$ cp -r solution submission
$ python -m pytest tests/ -q
......................... 25 passed in 0.94s
:::

## Submission rules

- Only `submission/` is graded. Standard library only; no network.
- Do not rename files or functions. Do not print anything except the documented JSON on stdout.
- Exit codes are graded. A tool that prints the right JSON and returns 0 when it should return 1 has failed the lab.
- Your own tests belong in your own file; do not modify `tests/`.

## Marking

| Band | Criterion |
|---|---|
| 90–100 | all tests pass, clean structure, no duplicated parsing |
| 70–89 | all tests pass with clumsy naming or repetition |
| 50–69 | one or two failures, or an exit-code contract missed |
| 0–49 | does not run, wrong interface, or crashes on invalid input |

**70 is a pass**, and resubmission has no penalty. The exam assumes all four have passed.

:::checklist
- I read the whole lab before coding.
- I tested the exit codes, not just the JSON.
- My stdout is only JSON.
- I handled the invalid input cases deliberately.
- I rewrote something after the tests went green.
:::
