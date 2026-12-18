# Worked problems, with the reasoning shown

> Twelve problems of the kind the exam asks, with the full reasoning. Cover the solution, write yours, then compare the *method*, not just the answer.

These are not practice exercises — the chapters already have those. They are worked examples of the four question types in the paper: classify a claim, compute an exact value, diagnose an argument, and choose with a number. Each solution names the step that earns the marks.

## Problem 1 — classify a growth rate

**Question.** A function does `n + n/2 + n/4 + …` work. Give its complexity and justify the constant.

**Solution.** This is a geometric series with ratio ½, summing to `2n`. The complexity is Θ(n), not Θ(n log n): the halving happens within one pass, there are not log n levels of full work. The constant 2 is why the doubling array's copies are `2n` in total.

*Marks:* the closed form (2), the reason it is not log n (2), the constant (1).

## Problem 2 — compute a lower bound by hand

**Question.** `xs = [0, 1, 3, 4, 7]`. Give the output of `lower_bound(xs, 3)`, `lower_bound(xs, 5)`, `lower_bound(xs, 7)` and `lower_bound(xs, 8)`.

**Solution.** `2` (first index ≥ 3 is index 2, value 3); `4` (first value ≥ 5 is 7, index 4); `4`; `5` (past the end, `len(xs)`). The loop is `while lo < hi: mid; if xs[mid] < t: lo = mid+1 else: hi = mid`, and the answer is `lo`.

*Marks:* 1 each, plus 1 for noting the past-the-end case is legal.

## Problem 3 — diagnose an infinite loop

**Question.** `while lo < hi: mid = (lo+hi)//2; if xs[mid] < t: lo = mid; else: hi = mid`. What is wrong, and on which input does it hang?

**Solution.** `lo = mid` does not make progress when `hi = lo + 1` and `xs[mid] < t`: mid equals lo, and the range stays the same. Example: `[1, 3]` searching for 3. The fix is `lo = mid + 1`.

*Marks:* the non-progress condition (3), an input (2), the fix (2).

## Problem 4 — negation with a quantifier

**Question.** Negate: "Every invoice over 10,000 that is not deleted has at least one approval."

**Solution.** `∃i : amount(i) > 10_000 ∧ ¬deleted(i) ∧ approvals(i) = 0`. The quantifier flips, the implication becomes a conjunction, and "has at least one" becomes "has none".

*Marks:* quantifier flip (1), conjunction instead of implication (2), the numeric predicate (2).

## Problem 5 — a counting decision

**Question.** A form has 6 optional toggles, 4 payment methods and 3 shipping options. How many combinations, and what do you do about testing them?

**Solution.** `2⁶ · 4 · 3 = 768`. That is testable exhaustively if each case is cheap (768 × 2 s ≈ 26 minutes), so cover combinations, not samples. With 20 toggles it would be `2²⁰ · 12 ≈ 12.6 million`, and the answer becomes pairwise plus a risk argument.

*Marks:* the product (3), the decision with a time estimate (3), the threshold where the decision flips (2).

## Problem 6 — modular inverse

**Question.** Find `17⁻¹ mod 101` and verify.

**Solution.** Extended Euclid: `101 = 5·17 + 16`, `17 = 1·16 + 1`, so `1 = 17 − 16 = 17 − (101 − 5·17) = 6·17 − 101`. Thus the inverse is 6, and `17·6 = 102 ≡ 1 (mod 101)`. ✓

*Marks:* the Euclid steps (4), the back-substitution (3), verification (1).

## Problem 7 — solve a recurrence

**Question.** `T(n) = 8T(n/2) + n²`, `T(1) = 1`. Solve it.

**Solution.** `log₂ 8 = 3`, so the leaf term is `n³`; `f(n) = n²` is polynomially smaller, so case 1 of the master theorem gives `Θ(n³)`. Check by tree: level k has `8^k` nodes of cost `(n/2^k)²`, so level k costs `8^k · n²/4^k = n²·2^k`; summing k = 0…log₂n gives `n²(2^{log₂n+1} − 1) = Θ(n³)`.

*Marks:* `log_b a` (2), case identification (2), the tree check (3).

## Problem 8 — graph structure

**Question.** A dependency table has 9 packages and 9 edges, and every package is reachable from every other. Is it a tree? What is it?

**Solution.** No: a tree on 9 vertices has 8 edges. 9 edges with 9 vertices and strong connectivity means at least one cycle, so the graph contains a cycle (in fact, if connected and exactly one cycle, it is a unicyclic graph). The operational consequence: there is no valid build order, and the cycle must be named.

*Marks:* the n−1 rule (2), the conclusion (2), the consequence (2).

## Problem 9 — colouring

**Question.** Six jobs conflict as follows: (1,2), (2,3), (3,4), (4,5), (5,6), (6,1), (1,4). How many resources are needed at minimum?

**Solution.** Write the adjacency: 1:{2,4,6}, 2:{1,3}, 3:{2,4}, 4:{3,5,1}, 5:{4,6}, 6:{5,1}. Try a 2-colouring, since χ = 2 exactly when the graph is bipartite: put 1 in A. Then 2, 4 and 6 are in B. Vertex 3 is adjacent to 2 and 4 (both B), so 3 is in A. Vertex 5 is adjacent to 4 and 6 (both B), so 5 is in A. Every edge now joins A to B: A = {1, 3, 5}, B = {2, 4, 6}. Two resources suffice, and one does not because edges exist, so χ = 2.

The lesson is in how easily this goes wrong: reading edges one at a time suggests the 4-cycle 1–2–3–4–1 plus chord 1–4 forces a third colour, but the chord is exactly what the 2-colouring accommodates. Check bipartiteness directly with a BFS that alternates colours; a conflict edge is the only proof that χ > 2.

*Marks:* a valid 2-colouring (4), the lower bound "not 1" (2), the observation that bipartiteness is checkable directly (2).

## Problem 10 — amortised analysis

**Question.** An array grows by 10% when full (capacity `ceil(1.1·n)`). Is append still amortised O(1)?

**Solution.** Growth by a constant factor c > 1 copies at most `n(1 + 1/c + 1/c² + …) = n·c/(c−1)` elements over n appends, so the amortised cost is `c/(c−1)`, a constant (here 11). It is O(1) amortised, with a larger constant than doubling. Growth by +1 would be O(n) amortised, because the copies sum to `n²/2`.

*Marks:* the geometric sum (3), the constant (2), the contrast with +1 growth (2).

## Problem 11 — complexity class

**Question.** "Find the cheapest set of up to 12 of these 40 optional modules such that all prerequisites are met." Classify, and give a plan.

**Solution.** Choosing a subset with constraints is subset-sum/knapsack-flavoured: NP-hard in general. But `C(40,12) ≈ 5.6 × 10⁹` is too many; n = 40 with a budget constraint admits dynamic programming over (module, cost) if costs are integral and the budget is bounded — pseudo-polynomial. The honest plan: check whether the prerequisite graph makes it a tree (then DP is linear), otherwise use an ILP/CP-SAT solver, and state that exact optimality is solver-dependent.

*Marks:* classification (3), the DP condition (3), the deliverable (2).

## Problem 12 — a performance claim

**Question.** "This endpoint is O(1) because we cache it." What is wrong with the claim, and what would you write instead?

**Solution.** A cache hit is O(1) expected; a miss is the underlying cost; the hit rate depends on n, on the key distribution and on eviction, so the endpoint's average cost is `h·c_hit + (1−h)·c_miss`. The claim should be: "p50 2 ms with a 95% hit rate; p99 200 ms on misses; the cache is sized for 10,000 keys and hit rate falls when tenants exceed that".

*Marks:* the hit/miss split (2), the dependence of h on n (2), a concrete replacement claim (2).

---

## What the twelve have in common

Each asks for a **number, a reason, or a decision**, and the marks are attached to the reason. Three habits cover the paper: write the invariant or the recurrence before computing; say which *case* of a complexity claim you mean; and when a problem smells like a subset or a schedule, classify it before optimising it.

:::practice "Sit the paper before the exam"
Cover each solution above and write your own. Then mark it against the *marks* lines — not the final answer. Any problem where you lost marks for the reason rather than the number is the chapter to reread.
:::

:::resources
WATCH | Worked problems, with the reasoning shown — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+worked+problems+reasoning+shown | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
