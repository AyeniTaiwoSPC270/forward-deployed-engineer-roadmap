# How to mark FDE-140, and what the score tells you

**100 marks · pass 70 · exam 25% of the course mark**

> This paper marks reasoning. The values matter, but a value without a method is worth at most half, and a method with an arithmetic slip is worth most of the marks. Mark the section profile, not only the total.

## The bands

| Score | Band | What it means | What to do next |
|---|---|---|---|
| 90–100 | Distinction | Definitions and cases are stated without prompting; the flaws in C are named, not guessed | Move on; the labs are the limit now |
| 80–89 | Strong pass | All sections solid, one missing justification or a slipped count | Reread the chapter behind the lost marks |
| 70–79 | Pass | Methods correct; the polynomial-vs-logarithmic distinction or the CRT modulus is fuzzy | Redo labs 2 and 5, then the self-check |
| 60–69 | Near miss | Can run the algorithms but cannot say why they are right | Repeat chapters 3, 4 and 8 before reassessment |
| below 60 | Not yet | Guessing at truth values or at complexities | Full re-read of parts one and three |

Reassessment is the same paper with the values changed; there is no oral component.

## Section rules

### Section A (20 marks, 2 each)

Each question has two separable ideas; award 1 for each. A3 and A4 are the discriminators: "false" for A3 means the learner is reading `↔` as "if"; "no order has exactly one customer" for A4 means the quantifier was not flipped.

A9 expects Θ and the case. `O(n log n)` alone earns 1: big-O is an upper bound, and the question asks for the order.

### Section B (25 marks)

B1.5 is the estimate question: `(10)² = 100`, so 4 s. Accept 4 s ± 0.5 s and any clearly stated assumption (quadratic growth, constants unchanged, no cache effects). A learner who answers "400 ms" has used linear scaling and should lose 2 of 3.

B2.2 requires **25**, not 24 or 15. Award 1 for the correct method with an off-by-one in the count. B2.5 requires 28 with the arithmetic from the given Fibonacci numbers; accepting 27 loses the mark because `calls(27) < 10⁶`.

### Section C (25 marks)

The marks are for diagnosis, not repair.

- C1: 4 marks for naming "`B ⊆ A` is assumed and false". A learner who produces the counterexample but cannot say what is wrong earns 2.
- C2.2: the modulus must be **12**; "24" with "because 4·6 = 24" earns 0. C2.3 needs the missed solution (21) and the lcm fix.
- C3: "log n is not polynomial" is the whole answer to C3.1/C3.3. A learner who says "case 2 is right because f = n log n" without the extended form earns 3 for C3.2 only.

### Section D (20 marks)

Run both functions.

D1: a correct inverse that falls back to `pow(a, -1, m)` scores 0 on the constraint (5 marks lost), because the question is about the algorithm. `egcd` with negative inputs that returns a negative `x` is fine, provided the final `% m` normalises it. A missing `ValueError` — returning 0, `None`, or raising `ZeroDivisionError` — scores 0 for that criterion (3).

D2: the failure mode is a single-pass merge: `a-b`, `b-c`, `c-d` must end in one class of four. Tests should include a shuffled pair order, and the class order must be deterministic (sorted by first element).

### Section E (10 marks)

Judgement questions accept any defensible recommendation; the marks are for the numbers and for the honesty about optimality. In E2, "NP-hard, use a solver, no guaranteed optimum" is the complete answer. "Use a faster computer" or "try all combinations" earns 0.

## Partial credit and the two traps

- **A right answer from a false premise** — C1's "since B ⊆ A" — scores at most half, because the premise is the thing under test.
- **A wrong count with a right method** scores the method marks: B1.3 gives the closed form even if B1.1's value is wrong.

Never award marks for restating a definition when the question asks for a use of it, and never accept "approximately" for a count.

## Recording the result

Record section scores. A learner at 72 with 18/20 in A and 8/25 in C knows the definitions but cannot audit an argument — chapter 4 and lab 2. A learner at 74 with 22/25 in C and 9/20 in A has the opposite gap — chapters 2 and 8. The total decides pass or fail; the profile decides the next two weeks.
