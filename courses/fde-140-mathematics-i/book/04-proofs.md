# Proof: direct, contrapositive, contradiction, induction

> An invariant is a sentence that is true at the top of a loop. If you can write it, you can prove the loop correct; if you cannot, you do not yet know what the loop does.

There are four proof shapes, and between them they cover nearly every argument you will make about a program. None requires inspiration. Each is a template with slots, and the work is filling the slots honestly — which is exactly the work of writing a good comment above a loop.

## Direct proof

To prove `p → q`, assume `p` and derive `q`. That is all.

**Claim.** If n is even, then n² is even.

*Proof.* n even means n = 2k for some integer k. Then n² = 4k² = 2(2k²), which is twice an integer, so n² is even. ∎

Direct proof is the default. Try it first, and only move on when the hypothesis is hard to use or the conclusion is a negative statement.

## Contrapositive

`p → q` is logically equivalent to `¬q → ¬p` (chapter 3). Sometimes the contrapositive is much easier.

**Claim.** If n² is even, then n is even.

*Proof.* Contrapositive: if n is odd, n = 2k + 1, so n² = 4k² + 4k + 1 = 2(2k² + 2k) + 1, which is odd. ∎

Direct proof here would require reasoning about square roots of integers; the contrapositive is two lines. In code review, the same move appears as arguing "if the result is wrong, one of these three conditions must have failed" — reason backwards from the failure.

## Contradiction

To prove `q`, assume `¬q` and derive a falsehood. It is the tool for impossibility results: "no comparison sort can beat n log n" is not proved by trying algorithms, it is proved by assuming a faster one and deriving a contradiction (chapter 12).

**Claim.** `√2` is irrational.

*Proof.* Suppose `√2 = a/b` in lowest terms. Then `a² = 2b²`, so a² is even, so a is even (contrapositive above), so a = 2c and `4c² = 2b²`, giving `b² = 2c²` and b even. Both a and b even contradicts "lowest terms". ∎

## Induction: the proof that matches recursion

To prove `P(n)` for all n ≥ 0:

1. **Base case.** Show `P(0)` (or the smallest n in scope).
2. **Inductive step.** Assume `P(k)` for some arbitrary k ≥ 0, and show `P(k+1)`.

That is *weak* induction. *Strong* induction assumes `P(0), …, P(k)` to prove `P(k+1)`, and it is what you need when the step depends on more than the immediate predecessor — quicksort's correctness, for example, needs both halves.

**Claim.** `1 + 2 + … + n = n(n+1)/2` for all n ≥ 1.

*Base.* n = 1: 1 = 1·2/2. ✓

*Step.* Assume `1 + … + k = k(k+1)/2`. Then

```
1 + … + k + (k+1) = k(k+1)/2 + (k+1) = (k+1)(k+2)/2
```

which is the formula at n = k+1. ∎

**Claim.** A binary tree with n internal nodes has n + 1 leaves.

*Base.* A single node: 0 internal, 1 leaf. ✓

*Step.* A tree with k+1 internal nodes has a root whose two subtrees have i and j internal nodes with i + j = k. By strong induction each has i+1 and j+1 leaves, so the total is i + j + 2 = k + 2. ∎

That second proof is why the formula in a balanced-tree argument is always "n+1 leaves": it is structural induction on a recursive data type, and you will use it whenever you reason about JSON, ASTs or nested permissions.

:::box "Induction is recursion, and the base case is the bug"
Every recursive function has a base case and a step; every inductive proof has the same two. A missing base case is an infinite recursion; a missing base case in a proof is a claim that is true for no n at all. When a proof "works" for every step and still feels wrong, check the base — `n = 0` with an empty set is where vacuous truth hides.
:::

## Loop invariants: induction over time

A loop invariant is a statement that holds before the loop, after every iteration, and therefore after the loop. Proving a loop correct is induction where the "n" is the iteration count.

The three obligations:

1. **Initialisation.** The invariant holds before the first iteration.
2. **Maintenance.** If it holds at the top of an iteration, it holds at the top of the next.
3. **Termination.** When the loop exits, the invariant plus the exit condition gives the answer.

```python
def total(xs):
    acc = 0
    i = 0
    while i < len(xs):
        acc += xs[i]
        i += 1
    return acc
```

*Invariant:* `acc == sum(xs[:i])` and `0 <= i <= len(xs)`.

*Initialisation:* i = 0, acc = 0 = sum of an empty slice. ✓
*Maintenance:* assume `acc == sum(xs[:i])`; the body adds `xs[i]` and increments i, so the new acc is `sum(xs[:i+1])`. ✓
*Termination:* the loop exits when `i == len(xs)`, so `acc == sum(xs[:len(xs)]) == sum(xs)`. ✓

Now the payoff. Change the body to `acc += xs[i]` *before* incrementing and forget the increment, and the invariant fails maintenance at i = 0 — you can see the bug in the proof before running anything.

Binary search (FDE-130, chapter 13) is the same proof with a boundary invariant. Quicksort's partition, Dijkstra's settled set, and the "no gap before lo" invariant of lab 3's answer are all instances.

## Counterexamples, and when to stop proving

A single counterexample disproves a universal claim. That is why "it works on my data" is not evidence and "here is an input where it fails" is conclusive. The productive use is *searching* for the counterexample: if you cannot find one for ten minutes, that is weak evidence the claim is true; if you find one immediately, you have saved an afternoon.

```python
def find_counterexample(predicate, candidates):
    for case in candidates:
        if not predicate(case):
            return case
    return None
```

Lab 1 uses exactly this to check set identities, and lab 5 uses it to check that a claimed closed form for a recurrence agrees with the computed values.

## What to write in the review

A proof in a code review is three sentences, not a page:

> The loop maintains `queue` = nodes discovered but not expanded, and every node is added at most once because `seen` is checked before the append. So each node is expanded once and each edge scanned once: O(V+E).

That is a direct argument (each node once), an invariant (what the queue holds), and a cost derived from both. It is more convincing than a benchmark and it takes ninety seconds.

:::practice "Four proofs and one broken loop"
1. Prove directly: if a and b are both divisible by 3, then a + b is divisible by 3.
2. Prove by contrapositive: if n³ is odd, n is odd.
3. Prove by induction that `2^n > n²` for all n ≥ 5. Where exactly does the base case have to start, and why not at n = 4?
4. Write the invariant for `insertion_sort`, prove the three obligations, and state why the array is sorted at exit.
5. Find the bug: a loop claims `acc == sum(xs[:i])` but the body is `acc += xs[i]; i += 1` only when `xs[i] > 0`. Give an input where maintenance fails.
:::

The four shapes are not ceremony. Each one is a way of making an argument checkable by someone who does not trust you — which, in a client engagement, is everyone.

:::resources
WATCH | Proof: direct, contrapositive, contradiction, induction — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+proof+direct+contrapositive+contradiction+induction | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
