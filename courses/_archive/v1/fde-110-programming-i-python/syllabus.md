# FDE-110 · Programming I: Python

| | |
|---|---|
| **Credits** | 4 (96 hours) |
| **Weeks** | 9–16 · 18 Jan – 14 Mar 2027 |
| **Prerequisites** | FDE-101 |
| **Assessment** | 100 points — §5 |
| **Pass mark** | 70/100 |
| **Auto-graded** | 🧪 `tests/` — see §6 |

---

## 1. Why this course exists

Python is the default FDE language: it does the customer's data work, glues their systems, and hosts the prototype they will actually see. This course is not "Python trivia". It is eight weeks of writing programs that read input, make decisions, handle failure, and pass tests — the four things every script you ship for a customer must do.

## 2. Learning outcomes

1. Write functions with clear inputs, outputs and error behaviour; no top-level soup.
2. Use lists, dicts, sets and comprehensions to transform data rather than loop over indexes.
3. Read and write files (CSV, JSON) and handle messy real input.
4. Raise and handle exceptions deliberately; fail loudly with useful messages.
5. Split code into modules and use the standard library instead of reinventing it.
6. Write pytest tests for your own functions, and read a traceback to the exact line.
7. Explain the difference between a bug you caused, a bug in the input, and a bug in your assumption.

## 3. Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **5** | Values, variables, I/O, f-strings | CS50P **L0** (cs50.harvard.edu/python) · *Automate the Boring Stuff* ch. 1–2 | — |
| **6** | Conditionals, functions, arguments | CS50P **L1–L2** | `A1`, `Q1` |
| **7** | Loops, strings, slicing | CS50P **L2** (rest) · python.org tutorial ch. 3–4 | — |
| **8** | Lists, dicts, sets, comprehensions | CS50P **L4** (libraries) · *Automate* ch. 4–5 | `A2` |
| **9** | Files, CSV, JSON, paths | CS50P **L6** (file I/O) · python docs `pathlib` | `Q2` |
| **10** | Exceptions, modules, `argparse` | CS50P **L3** (exceptions) · CS50P **L4** | `A3` |
| **11** | Classes, dataclasses, testing | CS50P **L8** (OOP) · CS50P **L5** (unit tests) | `E1` |
| **12** | Build week — CLI tool | pytest docs | `P1` |

**Deload week:** week 9 (6 hours, review only). Take it; the second half of the course is harder.

## 4. Daily method

| Day | What you do |
|---|---|
| Mon | Watch the lecture at 1.25×, note every new syntax form once |
| Tue | Re-type every example from the lecture, changing one thing each time |
| Wed | 3 small problems from the week's topic (not from the assignment) |
| Thu | Assignment work — one function at a time, test as you go |
| Fri | Quiz + re-read your own code from Monday and improve one thing |
| Sat | Build: extend the week's program into something you'd actually use |
| Sun | Review, log, plan |

**The 20-minute rule:** stuck? Read the error → reproduce it in 5 lines → check docs → add `print()`. Only then search or ask.

## 5. Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W6 | W6 Sun | Unit converter CLI — functions, validation, argparse |
| `Q1` | Quiz | 10 | W6 | W6 Fri | 12 questions on values, conditionals, functions |
| `A2` | Assignment | 20 | W8 | W8 Sun | CSV cleaner — reads a messy file, outputs clean JSON + a report |
| `Q2` | Quiz | 10 | W9 | W9 Fri | 10 questions on files, paths, exceptions |
| `A3` | Assignment | 15 | W10 | W10 Sun | Log analyser with custom exceptions and a `--verbose` flag |
| `E1` | Exam | 10 | W11 | W11 Fri | 60 min open-editor, no AI: 4 short programs |
| `P1` | Project | 15 | W11 | W12 Sun | **`datapeek`** — a CLI that profiles any CSV: types, nulls, ranges |
| | | **100** | | | |

## 6. 🧪 Auto-graded tests

`tests/` contains pytest suites for `A1`, `A2`, `A3` and `P1`. Run them before you mark yourself:

```bash
cd courses/fde-110-programming-i-python
pip install pytest
pytest tests/ -v
```

The suite is the marker for the code portion of each assignment. See [`assignments.md`](assignments.md) for how test results combine with the rubric.

## 7. Passing criteria

- ≥70/100, **and**
- `P1` runs on a fresh check-out with only `pip install -r requirements.txt`, **and**
- every assignment has a `NOTES.md` (worth 15% of that assignment's points).

## 8. Portfolio artefact

**`datapeek`** — the CSV profiler. Small, but it is the first thing you can show a stranger: it solves a real annoyance for anyone who receives customer data, which is the first hour of every FDE engagement.

## 9. Common failure modes

| Symptom | Cause | Fix |
|---|---|---|
| Code works once, never again | Global state, hardcoded paths | Pass data as arguments; use `pathlib` |
| Endless `if` chains | Not using dicts/dispatch | Map keys → functions |
| Tracebacks feel like noise | Reading only the last line | Read bottom-up: line, then call chain, then message |
| Assignment takes 3× estimate | Skipped Tuesday practice | Never skip Tuesday |

## 10. Next

`FDE-120 Programming II: Data Structures & Problem Solving` — week 17.
