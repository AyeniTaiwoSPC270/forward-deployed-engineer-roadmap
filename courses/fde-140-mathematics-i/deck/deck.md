# Mathematics I: discrete maths and complexity
!!! title

---

# Part One
!!! section Exactness

---

# The bug was the word "or"
- "Managers can approve under 10k or urgent"
- Junior clerk approves an urgent $50k invoice
- Eleven months, two readings, no test caught it
- The fix was parentheses, not code
> note: Open with the permissions story from chapter 1. Ask the room to write the rule as a formula before discussing the implementation. The point lands when someone writes `Managers ∩ (...)` and the bug becomes visible on the board.

---

# Proof is a code review comment
- "It works because of this invariant"
- Not "I ran it" — "here is why it survives each iteration"
- Forty confirmations are not a proof
- n² + n + 41 at n = 40
> note: Use the prime-generating polynomial. It is a compact demonstration that evidence and proof are different things, and that the counterexample was one step past where the person stopped.

---

# Sets are specifications
- State the universe first
- Intersection means "all conditions"
- Union means "any condition"
- Complement flips the operator
> note: Write the approvers formula on the board and ask which parentheses the customer meant. This is the ninety-second habit that prevents the most expensive class of access-control bug.

---

# Part Two
!!! section Counting

---

# Before promising coverage, multiply
- 6 toggles → 64; 12 → 4,096; 20 → a million
- 40 options → 780 pairs, not 40 tests
- 300 accounts cannot cover 500 combinations
- The product rule is the cheapest estimate in engineering
> note: Ask for a real test plan from their own work and compute its combination count live. The number is usually the moment the room goes quiet.

---

# The pigeonhole principle, in one line
- More things than places: some place gets two
- Every hash table must handle collisions
- 1,000,000 keys, 1,000 slots: 1,000 per slot on average
- It is a proof, not a warning
> note: Connect to hashing: a perfect hash is not a better hash, it is a hash that is injective on a fixed key set — which is only possible because the set is fixed.

---

# Part Three
!!! section Numbers

---

# Modular arithmetic is the real arithmetic
- Remainders are the quotient of the integers
- Division needs an inverse, and most numbers do not have one
- `pow(a, -1, m)` raises when gcd ≠ 1
- Negative remainders are the classic language bug
> note: Show `6x ≡ 4 (mod 9)` has three solutions and `6x ≡ 1 (mod 9)` has none. The existence condition is the whole chapter.

---

# RSA in six numbers
- p = 61, q = 53 → n = 3233, φ = 3120
- e = 17, d = 2753
- 65 → 2790 → 65
- Security is the hardness of factoring, not the secrecy of the method
> note: Do the arithmetic on the board, then ask what would change at 2048 bits. Nothing in the structure — only the size of the numbers and the padding.

---

# A modulus is a one-way door
- Forward is fast: log(exponent) multiplications
- Backward is factoring
- A trapdoor is the extra information that makes backward fast
- Hashing is the same shape with no trapdoor
> note: This is why a password hash cannot be "decrypted by support" and why losing an RSA private key is unrecoverable rather than inconvenient.

---

# Part Four
!!! section Growth

---

# A recurrence is a promise about scale
- `T(n) = 2T(n/2) + n` → n log n
- Compare f(n) with n^(log_b a)
- Tie adds a log; a polynomial gap decides the case
- Write it in the docstring
> note: Run the arithmetic for merge sort on the board. Then show `2T(n/2) + n log n`, where the basic theorem does not apply and the answer is n log² n.

---

# The numbers that decide the meeting
- n log n at 10⁶: about 20 million steps
- n² at 10⁶: 10¹² — hours
- 2ⁿ at n = 40: 10¹² — impossible
- Say n, the operation and the budget
> note: This is the slide that turns a performance discussion into a decision. Every claim needs an n and an operation.

---

# Part Five
!!! section Limits

---

# Graphs ask four questions first
- Is it a tree: connected, n−1 edges
- Is it acyclic: topological order exists
- Is it bipartite: no odd cycle
- Is it planar: drawable without crossings
> note: The structural questions are cheap and decide which algorithms are even applicable. Ask them before choosing BFS or Dijkstra.

---

# Euler versus Hamilton
- Euler: every edge once — two-line parity test
- Hamilton: every vertex once — NP-complete
- Same-sounding problems, different classes
- "It sounds similar" is not an argument
> note: This pair is the best illustration in the course of why complexity classification precedes algorithm choice.

---

# P, NP and the honest deliverable
- P: fast to solve. NP: fast to check
- NP-complete: every NP problem reduces to it
- Subset sum, TSP, colouring, bin packing
- Then: exact for small n, approximation with a bound, or a solver
> note: Most NP-complete problems are scheduling and packing — the vocabulary of operations work. Recognising the shape early is the skill.

---

# Part Six
!!! section Practice

---

# The four questions on every claim
- Which operation: build, query, update, memory?
- Which case: worst, expected, amortised?
- What is n: rows, keys, bytes, tenants?
- What is the constant, and when does it dominate?
> note: These four questions are the exam's section E and the interview. Practise them out loud on the four claims in chapter 12 that are usually false.

---

# What you can now do
- Write a rule as a formula and negate it correctly
- Prove a loop with an invariant, not a test run
- Count a search space before promising coverage
- Predict a cost before running the code
- Recognise an NP-hard request in the first meeting
> note: Close on the labs: six tools, 187 tests, and the habit of attaching a number and a reason to every claim about correctness or speed.
