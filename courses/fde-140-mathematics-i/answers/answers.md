# FDE-140 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Marks are attached to reasoning. A correct value with no justification earns at most half; a wrong value with a correct method can earn most of the marks. Where a question asks for a count, the exact number is required.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** `A △ B = {1, 2, 4}` and `U \ (A ∪ B) = {5}`. One mark each.

**A2 (2).** `(A ∪ B)ᶜ = Aᶜ ∩ Bᶜ` and `(A ∩ B)ᶜ = Aᶜ ∪ Bᶜ`, where complement is relative to `U`. Both laws, one mark each; a version without the universe loses the mark.

**A3 (2).** Both implications are vacuously true when the premise is false, so the conjunction is **true**. Award 1 if the answer is "true" with the wrong reason ("they are equal, so it is true" is not the reason).

**A4 (2).** "Some order does not have exactly one customer" — formally `∃o, |customers(o)| ≠ 1`, which includes zero and more than one. One mark for flipping ∀ to ∃, one for the negation of the body. "No order has exactly one customer" is wrong: that is `∀o, |customers(o)| ≠ 1`.

**A5 (2).** `⌈50/7⌉ = 8`. The generalised pigeonhole principle.

**A6 (2).** `C(10,3) = 120`, the number of 3-element subsets of a 10-element set — equivalently the number of ways to choose 3 without regard to order. One mark for the number, one for "subsets/order does not matter".

**A7 (2).** `⌊100/4⌋ + ⌊100/6⌋ − ⌊100/12⌋ = 25 + 16 − 8 = 33`. One mark for the three terms, one for the result.

**A8 (2).** `3^6 = 729 ≡ 1 (mod 7)`, so `3^100 = 3^(6·16 + 4) ≡ 3^4 = 81 ≡ 4 (mod 7)`. One mark for the period, one for the result.

**A9 (2).** `Θ(n log n)`. Case 2: `a = 2`, `b = 2`, `n^{log_b a} = n`, and `f(n) = n` ties, adding the log factor. No marks for "O(n log n)" with no case, since the question asks for the order.

**A10 (2).** **NP-complete** (subset sum). No polynomial-time exact algorithm is known; an exact solution is exponential in the worst case, so the plan is dynamic programming when the amounts and target are bounded integers (pseudo-polynomial), or an ILP/solver, or a stated approximation. One mark for the class, one for the implication.

## Section B — Reading code (25 marks)

**B1 (12).**

1. **2** — the pairs `(1, -1)` and `(2, -2)`. The single `0` has no partner. (2)
2. **15** — `C(6,2) = 15`. (2)
3. `n(n−1)/2`. The outer loop fixes `i` and the inner runs `n−1−i` times; summing gives `n(n−1)/2`. (3: closed form 1, the sum 1, the reason 1)
4. `Θ(n²)` — the number of candidate pairs is quadratic and there is no early exit. (2)
5. About **4 s**, on the assumption that the cost is quadratic and constants are unchanged: `(10,000/1,000)² = 100`, so `40 ms × 100 = 4,000 ms`. (3: the factor 100, the result, the assumption stated)

**B2 (13).**

1. **8** — `f(6) = f(5) + f(4) = 5 + 3`. (2)
2. **25** calls. (3) — counting the root: `f(6)` calls 1 + 15 + 9 = 25, or via `2·F(7) − 1 = 2·13 − 1 = 25`.
3. The same subproblem is recomputed from scratch in every branch: `f(n−2)` appears in the tree of `f(n−1)` as well as directly, so the tree has exponentially many nodes rather than n. (3)
4. Time `Θ(n)`, space `Θ(n)` — each of `f(0) … f(n)` is computed once, and the table plus the recursion stack are linear. (3: time 2, space 1)
5. **n = 28**: `calls(28) = 2·F(29) − 1 = 1,028,457 > 10⁶`, while `calls(27) = 2·F(28) − 1 = 635,621 < 10⁶`. (2)

## Section C — Diagnose the argument (25 marks)

**C1 (8).** The flaw is the clause **"since `B ⊆ A`"**. Nothing in the statement gives that, and it is exactly what the claim needs. Counterexample with `U = {1,2,3,4}`, `A = {1}`, `B = {2}`: the left side is `{1, 2}`, which is not `A`. The correct identity is `(A \ B) ∪ B = A ∪ B`.

*Marks:* the false premise identified (4), a valid counterexample (2), the corrected identity (2).

**C2 (9).**

1. `crt([(1, 4), (3, 6)])` returns `(9, 24)`. Check: `9 mod 4 = 1` and `9 mod 6 = 3`. (3)
2. The modulus should be **12**, not 24: the set of solutions is `x ≡ 9 (mod 12)`, and 24 is not the least common multiple of 4 and 6 but their product. (3)
3. A caller enumerating `9, 33, 57, …` (step 24) never produces **21**, which also satisfies both congruences. The fix is to replace `M = M * m` with `M = M // gcd(M, m) * m` (or `math.lcm(M, m)`). (3)

**C3 (8).**

1. `f(n) = n log n` is larger than `n`, but the ratio `f(n)/n^{log_b a} = log n` is not `n^ε` for any `ε > 0`. Case 3 requires a **polynomial** factor, so it does not apply. (3)
2. `T(n) = Θ(n log² n)` — the extended case 2 for `f(n) = n log^k n` with `k = 1` gives `n log^{k+1} n`. (3)
3. "Larger" permits a logarithmic factor, which is smaller than any polynomial factor: `log n / n^ε → 0` for every `ε > 0`. Case 3 needs `f(n) = Ω(n^{log_b a + ε})`, and no such ε exists here. (2)

## Section D — Write code (20 marks)

**D1 (12).**

```python
def egcd(a, b):
    """Return (g, x, y) with a*x + b*y == gcd(a, b)."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


def inverse_mod(a, m):
    """Inverse of a modulo m, in [0, m). O(log m) arithmetic steps.

    Raises ValueError when gcd(a, m) != 1, since no inverse exists then.
    """
    if m < 2:
        raise ValueError("modulus must be at least 2")
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError(f"{a} has no inverse modulo {m}")
    return x % m
```

*Marks:* correctness, including a test that `a * inverse_mod(a, m) % m == 1`, 5; the no-inverse case raising `ValueError` rather than returning 0 or None, 3; the docstring stating `O(log m)`, 2; the result normalised into `[0, m)` (the `% m`, which matters when `x` is negative), 2.

A solution that returns `pow(a, -1, m)` scores 0 on the "does not use `pow`" requirement, however correct.

**D2 (8).**

```python
def classes(elements, pairs):
    """Equivalence classes of the relation generated by pairs. O((n + p) α(n))."""
    parent = {x: x for x in elements}

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    for a, b in pairs:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    groups = {}
    for x in elements:
        groups.setdefault(find(x), []).append(x)
    return sorted((sorted(g) for g in groups.values()), key=lambda g: g[0])
```

*Marks:* correct grouping through the transitive closure, 4 (union–find or an equivalent closure); order-independence — the result does not depend on the order of `pairs`, including a shuffled input, 2; complexity `O((n + p) α(n))` or `O(n + p)` amortised, 2. A pairwise merge that stops after one pass scores at most 2 for grouping.

## Section E — Judgement (10 marks)

**E1 (5).** Pairs: `C(40,2) = 780`. Flag combinations: `2^12 = 4,096`. Environment matrix: `4,096 × 9 = 36,864` (or `780 × 9 = 7,020` if only pairwise combinations are crossed with environments). Exhaustive flag × environment coverage is not feasible for every release; pairwise per environment plus full flag coverage in one environment is. Recommendation: pairwise combinations crossed with environments, with flag combinations tested exhaustively once and the risky interactions named. *Marks:* the three counts (3), feasibility judgement (1), recommendation (1).

**E2 (5).** It is a constrained subset-selection problem — NP-hard (a knapsack/ILP shape), 400 items with 1,200 coupling rules is far beyond enumeration (`C(400,30)` is astronomical). The two approaches: an ILP/CP-SAT solver with a time limit, or a greedy/heuristic with repair and a stated quality bound. To the customer: an exact optimum is not guaranteed within a practical time; the deliverable is "best found within the limit, with the bound or the gap reported". *Marks:* classification (2), two approaches (2), the honest statement about optimality (1).

---

**End of model answers.** Distribution: A 20, B 25, C 25, D 20, E 10. Pass 70.
