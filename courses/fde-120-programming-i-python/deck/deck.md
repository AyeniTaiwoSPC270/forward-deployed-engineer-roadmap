# Programming I: Python
!!! title

---

# Nine weeks, one language
- One language, used properly: not syntax but the habits
- Read a traceback, repair a function, then write your own
- Every lab is a command-line tool with a contract
- By week 14 you will have shipped eight of them
> note: Set the frame. Nobody is here to memorise methods. The goal is that a customer's CSV, log or JSON no longer frightens you.

---

# Why Python, and why now
- Readable enough to hold a whole program in your head
- Standard library covers CSV, JSON, regex, dates, files
- The lingua franca of data, automation and AI tooling
- Slow to run, fast to change — the right trade early
> note: Mention that the same skills transfer to any language, and the labs are about contracts, not syntax.

---

# The loop: edit, run, read
- `python file.py` runs it; `python -i file.py` leaves you in the REPL
- The REPL is a scratchpad: test one expression, not a program
- Read the traceback bottom-up: last line first, then the frames
- Print what you think you have before you use it
> note: Demo one traceback and read it in the order the interpreter wants you to. This is the single highest-value habit in the course.

---

# Names point at objects
- Assignment binds a name; it does not copy
- `a = b` makes two names for one list
- `is` compares identity, `==` compares value
- Function arguments are bindings too
> note: Draw the boxes-and-arrows diagram for `a = [1,2]; b = a`. Then `b.append(3)` and ask what `a` is.

---

# Numbers and strings, without surprises
- `int` is arbitrary precision; `float` is not exact (`0.1 + 0.2`)
- `/` gives float, `//` floor-divides, `%` is a real operator
- f-strings for every formatted output: `f"${v:,.2f}"`
- Strings are immutable: methods return new strings
> note: The money rounding example is the one they will use at work. Show `round(2.675, 2)` and explain why it is not a Python bug.

---

# Lists, slices, and the off-by-one
- Index from 0; `[-1]` is the last item
- Slicing clamps and never raises: `items[10:20]` is `[]`
- `slice` end is exclusive — the source of half the bugs in Lab 8
- `sorted` returns a new list; `.sort()` mutates and returns `None`
> note: Ask them to predict `[1,2,3][1:-1]` before revealing. Then connect to chunking in Lab 1.

---

# Dicts are the workhorse
- Key → value, insertion-ordered since 3.7
- `d.get(k, default)` instead of `try/except KeyError`
- `Counter` for counts, `defaultdict(list)` for grouping
- Iterate `.items()` when you need both
> note: Show grouping emails with `setdefault`, then the `defaultdict` version. This is Lab 6 in miniature.

---

# Sets: the answer to "have I seen this?"
- `{...}` of unique, hashable values
- `in` is O(1) — the dedupe loop in Lab 8
- `|`, `&`, `-` for union, intersection, difference
- Order is not preserved; never print a set in a test
> note: Emphasise the test point: set iteration order is stable within a run but not a contract.

---

# Control flow that stays readable
- Guard clauses beat nesting: return early
- `for ... else` exists; use it once, then avoid it
- `enumerate(rows, start=2)` gives line numbers, not just items
- `zip` for parallel lists; `any`/`all` for conditions
> note: The `start=2` trick is why lab error messages can name the file line. Show it next to a header line.

---

# Functions: small, named, testable
- One job per function; the name is the documentation
- Default arguments are evaluated once, at definition
- Return values, not prints — printing is the caller's job
- Type hints are for the reader and the editor
> note: This is the setup for the mutable-default slide. Say "remember this" and move on.

---

# The mutable default trap
- `def add(x, bucket=[])` shares one list across all calls
- It is created when `def` runs, not when the function is called
- Use `None` and build inside: `if bucket is None: bucket = []`
- The same bug appears in dicts, sets, and dataclass fields
> note: Show three calls accumulating. Then say: a test that calls the function twice catches this; an order-dependent suite hides it.

---

# Errors are data
- `ValueError("row 3: bad number")` beats a bare traceback
- Raise your own type at the boundary; catch it in `main`
- `raise ... from None` when the chained error is noise
- Exit codes: 0 success, 65 bad data, 66 missing file
> note: Tie this to every lab brief. The exit code table is the contract with whatever runs the tool next.

---

# Files, encodings, and the BOM
- Always name the encoding: `open(path, encoding="utf-8")`
- `errors="replace"` when you must not crash on bad bytes
- `newline=""` for `csv`, or Windows doubles your blank lines
- `utf-8-sig` eats the BOM that Excel leaves behind
> note: The `ï»¿email` header from the exam is the story here. Everyone has seen it and nobody has been taught it.

---

# CSV: every customer has one
- `DictReader` gives dicts keyed by header
- Validate columns once, then validate rows with line numbers
- Write with `DictWriter` and `extrasaction="ignore"`
- Rejects belong in a file, not in a log line
> note: The rejects file is the professional detail of Lab 8: customers forgive a rule, not a lost row.

---

# JSON and nested data
- `json.loads` / `json.dumps`, `indent=2`, `ensure_ascii=False`
- Nested access needs a path walk, not a chain of `[]`
- Name the failing segment and the path so far
- `null` becomes `None`; booleans are lowercase in JSON
> note: Lab 5's error messages are the teaching point: "no such key: nope (at limits.nope)".

---

# Regex: enough to be dangerous
- `re.match` anchors at the start; add `$` yourself
- Named groups make parsing read like the spec
- `\d`, `\s`, `\w`; `+` is one or more, `*` is zero or more
- Test the pattern on six strings before writing the parser
> note: Warn about regex for email: good enough to reject garbage, never a validator. Then show the module-level constant habit.

---

# Modules and packages
- A file is a module; a folder with `__init__.py` is a package
- `python -m pkg` runs `pkg/__main__.py`
- Keep `main()` returning an int and `sys.exit` at the edge
- Imports at the top; no side effects on import
> note: Lab 7 is the same tool as Lab 4, restructured. The lesson is the seam, not the feature.

---

# Tests are the contract
- Assert behaviour: stdout, files, exit codes
- Run the suite before you trust a refactor
- A failing test is a specification, not an insult
- Write the test that would have caught the bug you just fixed
> note: Point at the hidden tests: they never import internals, so any design passes. That is what "contract" means.

---

# The capstone, and what comes next
- Lab 8 is a real ticket: dirty CSV in, two files and a count out
- Week 15 is the exam: predict output, repair bugs, write a function
- Next term: data structures, then the web
- Keep the eight tools; you will reuse them
> note: Close on reuse: the CSV validation loop from Lab 3 is the one they will paste into their first job. Ask them to name which lab frightened them most.
