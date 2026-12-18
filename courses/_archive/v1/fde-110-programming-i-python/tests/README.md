# FDE-110 · Auto-graded tests

This is the pattern every 🧪 course in the programme uses. Run it before submitting an assignment.

## Run

```bash
cd tests
pip install -r requirements.txt
pytest -v
```

Point the suite at your work with `FDE_WORK` (default: `../../work/FDE-110`):

```bash
FDE_WORK=/path/to/work/FDE-110 pytest -v
```

## Behaviour

- Tests look for **your** files under `work/FDE-110/<ID>/`.
- If a submission is missing, that group is **skipped** with a message naming the file it wanted — it is not a failure, so a partial submission scores only what exists.
- Every test prints the assertion that failed with the input that caused it. Debugging a red test is meant to be local, not a mystery.

## What each file grades

| File | Assignment | Covers |
|---|---|---|
| `test_a1_wrangle.py` | `A1` (20) | filtering, grouping, sorting, error handling, stdlib-only |
| `test_a3_package.py` | `A3` (15) | package layout, separation, mocked tests passing |
| `test_p1_datapeek.py` | `P1` (15) | CLI contract, JSON output, type inference, streaming |

Quizzes (`Q1`, `Q2`) and the exam (`E1`) are hand-marked with `quiz-key.md`.

## Marking

Each test file reports points in its docstring header. The suite does **not** calculate your grade; it verifies behaviour. `NOTES.md` and code quality are marked separately by the rubric in `assignments.md`.

## Note on style

The suite checks behaviour, not formatting. It will not fail you for using a `for` loop where a comprehension would be shorter — but `A1`'s rubric does award clarity, so write the version you could explain.
