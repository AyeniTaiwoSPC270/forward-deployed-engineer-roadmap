# P, NP, and the problems to stop optimising

> Some problems have fast algorithms, some have fast checkers and no known fast algorithm, and some cannot be solved at all. Knowing which one you are looking at is worth more than a week of optimisation.

Chapter 12 was about the cost of one algorithm. This chapter is about the cost of the *problem*: whether any algorithm can do better, and what to do when the honest answer is "probably not".

## Decision problems and the three classes

To compare problems, restrict to **decision problems** — questions with a yes/no answer — because any optimisation problem can be turned into one ("is there a route shorter than 100 km?").

- **P:** problems solvable in polynomial time, `O(n^k)`. Sorting, shortest path, matching, linear programming (surprisingly), primality (AKS, and in practice Miller–Rabin).
- **NP:** problems whose *yes* answers can be **verified** in polynomial time, given a certificate. Every problem in P is in NP (the certificate is ignored). Whether P = NP is the most famous open question in computer science, and the overwhelming belief is that they differ.
- **NP-complete:** the hardest problems in NP, in the sense that every problem in NP reduces to them in polynomial time. If any NP-complete problem has a polynomial algorithm, P = NP, and every one of them does.

The asymmetry to remember: a *no* answer to an NP problem has no short certificate in general, which is why "prove this schedule is impossible" is harder than "here is a schedule".

## The famous NP-complete problems

You will meet these in client work under other names:

| Problem | Looks like | Actually |
|---|---|---|
| subset sum | "can we hit the target with these invoices?" | NP-complete |
| travelling salesman (decision form) | "is there a route under 500 km?" | NP-complete |
| graph colouring (3 colours) | "can we schedule with 3 rooms?" | NP-complete |
| SAT | "are these constraints consistent?" | NP-complete (first ever proven) |
| Hamiltonian path | "visit every node once" | NP-complete |
| bin packing | "do these fit in 20 containers?" | NP-complete |
| clique / independent set | "is there a group of 5 mutually compatible?" | NP-complete |
| knapsack (decision form) | "value ≥ 1000 within weight?" | NP-complete |

Note how many are "scheduling", "packing", "assigning" — the vocabulary of operations work. Most NP-complete problems are easy to *state* and that is exactly why they get scheduled into a two-week sprint by someone who has not heard of them.

## Reductions, in one paragraph

A reduction from problem A to problem B is a polynomial-time transformation that turns instances of A into instances of B, preserving the answer. If A reduces to B and A is hard, then B is at least as hard — because a fast B would give a fast A. NP-completeness is proved by reducing a known NP-complete problem (historically SAT) to your problem. Cook and Levin did SAT in 1971; Karp did 21 more in 1972, and the tree has grown since.

For engineering, you do not need to construct reductions. You need to *recognise the shape*: a finite set, a constraint that couples elements, and a yes/no question about a selection. "Choose a subset of these 40 migrations such that no two conflict and all run under 10 minutes" is subset-sum-flavoured, and the honest plan is a heuristic plus a stated bound, not an exact solver with a timeout.

## What to do instead of an exact algorithm

When a problem is NP-complete, the deliverable is one of these, named explicitly:

1. **Exact for small n**, with a bound. `2^n` is fine for n = 20 (a million), hopeless at n = 40. Say the bound in the ticket.
2. **Approximation with a guarantee.** Vertex cover: a maximal matching gives a 2-approximation, provably. Bin packing: first-fit-decreasing is within 11/9 of optimal plus a constant.
3. **Heuristic with no guarantee**, validated on real data. This is legitimate if labelled as such.
4. **Change the problem.** Relax a constraint, allow a wait, split into independent subproblems, or buy a solver (SAT, CP-SAT, MIP) that has decades of engineering inside it.

The failure mode is the silent exact solver: code that enumerates combinations, works on the 12-item test fixture, and hangs on the customer's 60 items. That is not a performance bug; it is a complexity class discovered in production.

## Undecidability, and the limit of the limit

Beyond NP there are problems that **cannot** be solved by any algorithm: the halting problem (Turing, 1936) and, by reduction, deciding whether two programs are equivalent, whether a given line is reachable, and whether a type checker will terminate. Rice's theorem generalises: every non-trivial semantic property of programs is undecidable.

This is why static analysis is conservative: a linter that never has false positives must miss real bugs (it must reject some correct programs), and one that never misses bugs must reject some correct ones. Every tool in that space picks a side, and knowing which side tells you how to read its output.

## What is tractable in practice

"It's polynomial" is a category, not a promise. `O(n³)` on n = 10⁴ is 10¹² operations — hours. The practical categories:

- **Linear-ish** (`n`, `n log n`): any n you will meet.
- **Quadratic:** 10⁴ comfortable, 10⁵ painful, 10⁶ no.
- **Cubic:** 10³ fine, 10⁴ marginal, 10⁵ no.
- **Exponential:** 20–25 for brute force (10⁶–10⁷), unless you have structure.
- **NP-hard with structure:** often easy on real instances. SAT solvers handle millions of clauses because industrial instances are not adversarial.

:::box "The question that saves the sprint"
Before building an optimiser, ask: is the problem a special case with structure (interval, tree, planar, small n, totally unimodular)? If yes, there may be a polynomial algorithm — interval scheduling, shortest path, matching, min-cut. If no, choose approximation or a solver, and write down which one and why.
:::

:::practice "Classify before you code"
1. For each, say whether it is in P, NP-complete, or unknown, and why: shortest path; longest path in a DAG; longest path in a general graph; 2-colouring; 3-colouring; subset sum; sorting; primality.
2. Explain why "longest path in a DAG" is easy while "longest path in a general graph" is hard. What does the DAG give you?
3. A customer wants "the cheapest set of 30 upgrades that satisfies all compatibility rules". What is the shape, what would you build for n = 25, and what at n = 200?
4. Give the 2-approximation argument for vertex cover via maximal matching, in three sentences.
5. A linter reports a false positive. Explain, using undecidability, why "just make it sound and complete" is not an option.
:::

The professional skill is not solving NP-hard problems. It is recognising one early enough to say "exact is not available; here is the approximation, its guarantee, and what it costs", before the demo.

:::resources
WATCH | P, NP, and the problems to stop optimising — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+p+np+problems+stop+optimising | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
