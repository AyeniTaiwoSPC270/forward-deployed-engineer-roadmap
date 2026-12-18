!!! title

---

# Programming I: Python

!!! section Weeks 9–16 · 4 credits

---

# What a shipped script must do

- Read its input
- Decide correctly
- Survive bad data
- Pass a test somebody else wrote
- Everything this term serves those four
> note: Not "learn Python". Python is the vehicle; these four are the destination.

---

# The shape of a program

!!! code

- def greet(name: str) -> str:
-     if not name or not name.strip():
-         raise ValueError("name must not be blank")
-     return f"Hello, {name.strip()}"
> note: Four lines: a promise, a refusal, an answer. Callers do not need to read the body.

---

# Types have consequences

- float: 0.1 + 0.2 != 0.3 — never compare money with ==
- bool("False") is True — non-empty strings are truthy
- None means "we do not know" — not zero
- int / int is float: 7 / 2 == 3.5
> note: The None-is-not-zero bug will reach a customer report if you let it.

---

# Functions: four rules

- One job — if the name needs "and", it is two functions
- Arguments in, return out; do not print the answer
- Say what it accepts with type hints
- Refuse early, then write the happy path flat
> note: Rule four is why your code stops marching off the right margin.

---

# Collections

!!! section Weeks 11–13

---

# If you search a list, you wanted a dict

- list — order matters
- dict — look things up by key, O(1)
- set — membership and de-duplication
- tuple — a fixed record, e.g. a row
> note: One substitution turns four minutes into under a second on 50,000 rows.

---

# Transform, don't index

!!! code

- records = [r for r in map(parse, rows) if r]
- totals[region] = totals.get(region, 0.0) + amount
- for region, total in sorted(totals.items(), key=lambda kv: kv[1]):
> note: get() avoids KeyError without a branch; sorted with key beats re-sorting strings.

---

# Three bugs that pass every demo

- "North", "north", " north" are three regions
- Missing is not zero — float("") raises, float("0") lies
- One "N/A" turns a numeric column into text
> note: Normalise on entry; decide what blank means once and write it down.

---

# Files are the enemy

- encoding="utf-8-sig" swallows Excel's byte-order mark
- newline="" stops CSV mangling line endings
- Build paths with Path / , anchored to __file__
- A file handle leaks until the process dies at row 4,000
> note: The BOM turns row["region"] into KeyError on a file that looks perfect.

---

# Failing loudly

!!! section Week 14

---

# Three failures, three reactions

- Data is wrong — skip, count, report
- Input is unusable — stop now, nothing downstream is trustworthy
- Your assumption is wrong — stop and fix your code
> note: A tool that dies on one bad line is useless; one that reports which line is a tool.

---

# Write the message for 2 a.m.

- Bad: KeyError: 'amount'
- Good: line 41: amount is not a number: 'twelve'
- Name the line and the offending value
- Errors to stderr, results to stdout
- Non-zero exit code, or a pipeline cannot tell
> note: except: pass is the same bug wearing different clothes.

---

# Prove it works

!!! section Week 15

---

# A test is three lines

!!! code

- def test_one_bad_value_means_string():
-     assert column_kind(["1", "2", "N/A"]) == "string"
> note: tests/test_*.py, functions test_*, plain assert. pytest tests/ -v.

---

# Test the decisions, not the plumbing

- What counts as a number
- What a blank cell means
- Empty file, one column, 200 columns
- Duplicate headers
- The bug you just fixed — that test must exist
> note: If a test needs five assertions, the function has five jobs.

---

# Read a traceback bottom-up

- Last line: what broke
- Line above: where
- Frame above that: who called it
- '\ufeffregion' tells you the header has a BOM
- The answer is encoding="utf-8-sig"
> note: You only learn this once, if a fixture named messy_csv exists.

---

# Build week

!!! section Week 16 · datapeek

---

# Write the help text first

- If you cannot describe it in four lines, you do not know what it is
- --help is a design tool, not documentation
- Layers: cli.py, io.py, profile.py
- Edges on Thursday, happy path on Tuesday
> note: profile.py tested without disk; io.py changes when the export changes.

---

# What is marked

- Tests pass — 6
- Correct on unseen files — 4
- CLI design — 3
- README a stranger can follow — 2
- Clever code — zero
> note: The README's limits section is why people trust the tool.

---

# Next

- FDE-120 — Programming II: Data Structures
- Week 17, four credits, the same habits with bigger inputs
- Bring your datapeek tests; they are the standard from here on
