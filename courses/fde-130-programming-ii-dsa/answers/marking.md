# How to mark FDE-130, and what to do with the score

**100 marks · pass 70 · exam 25% of the course mark**

> This paper is marked by a person, not a test runner. The point of the marking notes is that two
> markers reading the same script give the same score, and that the score tells the learner which
> chapter to reread.

## The bands

| Score | Band | What it means | What to do next |
|---|---|---|---|
| 90–100 | Distinction | Costs and invariants are stated without prompting; the fixes are minimal and correct | Move on; the labs are the constraint, not the theory |
| 80–89 | Strong pass | All sections solid; one edge case or one missing justification | Reread the chapter behind the lost marks |
| 70–79 | Pass | Correct on the happy paths; the quadratic case, the tombstone or the invariant is fuzzy | Redo labs 5 and 7, then the self-check |
| 60–69 | Near miss | Can write code that works on examples but cannot say what it costs or why it works | Repeat the counting and invariant chapters (2, 13) before reassessment |
| below 60 | Not yet | Guessing at outputs, or fixing by trial | Full re-read of parts one and three, then the paper again |

Reassessment is the same paper with the numbers changed; there is no oral component to this one.

## Section-by-section rules

### Section A (20 marks, 2 each)

Mark the mechanism, not the vocabulary. "Because a set is faster" earns 0; "hashing gives O(1)
average lookup and costs memory" earns 2. A correct answer with a wrong complexity figure (for
example, claiming O(log n) for a dict) earns 1.

For A2, accept 4× and 2.1–2.2× with the arithmetic shown. A learner who writes "quadratic is worse"
without a number earns 1 of 2.

### Section B (30 marks, 10 each)

The output must be exact, including spacing and brackets. For B2, award 2 for each of the first three
values and 4 for the fourth (`place(data, 0) == 0`), because the boundary case is the one that
distinguishes a genuine lower bound from a membership test that happens to work.

For B3, the second line carries 6 marks: 2 for the root being 0, 2 for the length staying 4, 2 for
the sorted list. A learner who writes `[0, 5, 9, 7]` for the last item has confused the heap array
with a sorted list — 0 for that part, and a note to reread chapter 9.

### Section C (25 marks)

Each bug: marks for **naming the input that exposes it**, not for the corrected code alone. A correct
fix with no explanation scores at most half.

- C1 (8): 4 per defect, including the exposing case. `lo = mid + 1` without changing the loop
  condition still fails `contains([7], 7)`; award the first 4 only.
- C2 (8): 3 for the two outputs, 3 for "strict comparisons drop every equal element including the
  pivot", 2 for the fix.
- C3 (9): 3 for identifying node 8, 3 for `[3]`, 3 for the successor-based fix. A fix that promotes
  the left child *and* reattaches the right subtree as its rightmost descendant is also correct —
  award full marks; it is the predecessor variant.

### Section D (30 marks)

Run both functions. Marks are per criterion as listed in the answers, and the memory bound in D1 is
checked by reading the code, not by running it: any `list(stream)`, `sorted(stream)` or accumulating
list of all values scores 0 for that criterion even when the output is right.

D2 is about the invariant. A correct solution with no invariant comment loses 4 of 12 — the code is
right and the reasoning is invisible, which is exactly what an interview or a code review would
penalise.

### Section E (10 marks)

These are judgement questions and there is no single right answer, only a right *shape*: name a
measurement, name the algorithmic fix, name what you would not do, and quantify. For E2, any of the
three structures can be recommended if the cost comparison is honest; recommending a trie "because it
is fastest" with no memory figure earns 1 of 5.

## Partial credit, and the two traps

- **A right answer from a wrong reason** scores at most half. This is the paper's main defence
  against memorised outputs.
- **A wrong answer with correct reasoning** scores up to half in section C, because the diagnosis is
  the skill being tested.

Do not award marks for restating the question, for code without the required complexity statement, or
for "it depends" without the dependency named.

## Recording the result

Enter the section scores, not just the total, in the course record. A learner at 72 with 24/30 in
section D and 8/20 in section A needs chapter 2, not more coding practice; the reverse profile needs
labs 5 and 7. The total decides pass or fail; the section breakdown decides what comes next.
