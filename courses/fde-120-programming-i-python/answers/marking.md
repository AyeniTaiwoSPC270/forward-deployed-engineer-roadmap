# How to mark this paper

## Before you start

Mark question by question across all papers, not paper by paper. It keeps the standard steady and
stops a strong Section B from lifting a weak Section D. Cover the name.

Have the model answers beside you. When an answer is correct but not in the book, award the marks
and write it down — the answer book is a living document, and Section D in particular will collect
better solutions than the model one.

## Bands

| Score | Band | What it means |
|---|---|---|
| 90–100 | Distinction | Traces code without running it; names the mechanism, not just the symptom; writes a function with a contract and the empty case handled. |
| 80–89 | Merit | One reading slip or one incomplete fix, but the method is visible everywhere. |
| 70–79 | Pass | Sections A–C solid; D works for the happy path but mishandles blank lines or the empty file; E argues without naming the cost. |
| 60–69 | Near miss | Can describe bugs but not repair them; fixes by trial rather than by naming the invariant. Oral defence decides whether to re-sit C and D only. |
| below 60 | Fail | Cannot predict output of code they wrote in a lab; or "fixes" by wrapping in `try/except: pass`. |

## Partial credit rules

- **Predicted output:** one wrong character in a string costs 1 mark on that line, not the line.
  Wrong type of output (a list where a tuple was printed) costs the line.
- **Bug identification:** naming the *symptom* ("it drops elements") earns half; naming the cause
  (`size - 1` in the slice end) earns full marks even with a clumsy fix.
- **Fixes:** a fix that passes the stated test but breaks `size=1` or the empty list earns half.
  Accept `min()` instead of sorting in C3.
- **D1:** a correct happy path with no empty-file handling scores at most 10 of 15. A `while` loop
  with manual `close()` is acceptable if the `finally` is present.
- **E2:** any defensible choice earns marks; the marks are for naming what the *other* choice
  costs. "Package, because it is cleaner" with no failure mode earns 2 of 5.

## What the sections are really measuring

- **A** — whether the vocabulary is load-bearing. "Mutable default" without "created once at def
  time" is a phrase, not an understanding.
- **B** — whether you can execute code in your head. This is the skill that makes code review
  possible, and the closure question (B3) is the one that separates people who have read about
  closures from people who have been bitten by one.
- **C** — the core of the job: a failing behaviour becomes a named invariant, a one-line fix, and
  a test that would have caught it. C2 is the same bug as A3 on purpose; a candidate who misses
  both has not internalised it.
- **D** — whether "write a function" includes the boring parts: blank lines, empty input, line
  numbers, closing the file. These are the parts that get code rejected in review.
- **E** — judgement under ambiguity. There is no single right answer to E2; there is a right way to
  argue it.

## After marking

Record the section scores, not only the total. A pass with 18/20 in A and 8/25 in C is a different
student from one with 12/20 and 18/25, and the second needs a conversation about vocabulary, not
about practice. Feed both into the oral defence: ask the candidate to fix their weakest Section C
answer live, without notes.
