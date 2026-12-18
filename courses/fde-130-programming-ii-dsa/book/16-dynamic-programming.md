# Dynamic programming: overlapping subproblems

> Recursion with a memory. That is the whole idea, and it turns exponential into linear every time the subproblems repeat.

Fibonacci is the canonical example because the naive version is so obviously wasteful: `fib(40)` makes about 331 million calls to compute 40 numbers. The fix — remember what you already computed — is two lines. The skill is recognising when a problem has that structure, and writing the recurrence down correctly.

## The two conditions

Dynamic programming applies when a problem has:

1. **Optimal substructure.** The best answer for the whole is built from best answers for parts. Shortest path has it; longest path does not (the longest path through a node does not contain the longest path to that node).
2. **Overlapping subproblems.** The same subproblem appears many times. Merge sort splits into *distinct* halves, so it is divide-and-conquer, not DP. Fibonacci recomputes `fib(35)` thousands of times.

Write the recurrence first, in words, then in maths, then in code. If the recurrence has an `and` or a `max` over choices, it is a candidate.

## Fibonacci: three versions

```python
def fib_naive(n):
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)   # O(2^n)

from functools import cache

@cache
def fib_memo(n):
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)     # O(n) time, O(n) space

def fib_iter(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b                                          # O(n) time, O(1) space
    return a
```

Memoisation is top-down: keep the recursion, add a cache. Tabulation is bottom-up: fill a table from the smallest cases up. The third version is the second with the table squeezed to two variables — possible because each state depends on the previous two only.

The order to try them: write the naive recursion for clarity, add `@cache` to make it fast, then convert to bottom-up only if you need the space or the depth is a problem. Most interview answers stop at step two; production code often needs step three because recursion depth is data-dependent.

## The method, on a real problem

**Coin change:** given coin denominations and a target amount, the fewest coins that sum to the target, or −1.

State: `best[a]` = fewest coins to make amount `a`.
Recurrence: `best[a] = 1 + min(best[a - c] for c in coins if c <= a)`, with `best[0] = 0`.
Order: increasing `a`, because `a` depends on smaller amounts.
Answer: `best[target]`, or −1 if it is ∞.

```python
def coin_change(coins, target):
    INF = float("inf")
    best = [0] + [INF] * target
    for a in range(1, target + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a] = best[a - c] + 1
    return -1 if best[target] == INF else best[target]
```

Cost O(target × len(coins)). The order of the two loops is the difference between "fewest coins, order irrelevant" (this version) and "count the number of orderings" (swap them). That is a classic trap: same table, different loop order, different problem.

## Two dimensions: edit distance

Levenshtein distance — the number of insertions, deletions and substitutions to turn one string into another — is the DP every FDE meets, in fuzzy matching, deduplication and spell correction.

State: `d[i][j]` = distance between the first `i` characters of `a` and the first `j` of `b`.
Recurrence:

- if `a[i-1] == b[j-1]`: `d[i][j] = d[i-1][j-1]`
- otherwise: `1 + min(d[i-1][j], d[i][j-1], d[i-1][j-1])` — delete, insert, substitute.

Base cases: `d[i][0] = i`, `d[0][j] = j`.

```python
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            if a[i-1] == b[j-1]:
                cur[j] = prev[j-1]
            else:
                cur[j] = 1 + min(prev[j], cur[j-1], prev[j-1])
        prev = cur
    return prev[-1]
```

O(len(a) × len(b)) time, O(len(b)) space — the two-row optimisation, because row `i` depends only on row `i-1`. On strings of 10,000 characters that is 10⁸ cell updates, which is why real fuzzy matchers use `difflib`'s `SequenceMatcher`, trigram indexes or a BK-tree instead of the full table.

## Reading a DP table

The table is the explanation. For `edit_distance("kitten", "sitting")`:

|   |   | s | i | t | t | i | n | g |
|---|---|---|---|---|---|---|---|---|
|   | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| k | 1 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| i | 2 | 2 | 1 | 2 | 3 | 4 | 5 | 6 |
| t | 3 | 3 | 2 | 1 | 2 | 3 | 4 | 5 |
| t | 4 | 4 | 3 | 2 | 1 | 2 | 3 | 4 |
| e | 5 | 5 | 4 | 3 | 2 | 2 | 3 | 4 |
| n | 6 | 6 | 5 | 4 | 3 | 3 | 2 | 3 |

The answer is the bottom-right cell, 3. To see *which* edits, walk back from `(6, 7)`: diagonal when characters matched or a substitution was cheapest, left for an insertion, up for a deletion. The traceback is what turns a number into a diff.

## Recognising DP in the wild

- **"Minimum/maximum number of…"** with a choice at each step.
- **"Is it possible to…"** where a smaller instance decides a larger one.
- **Prefixes.** Anything defined on `a[:i]` and `b[:j]` is a two-dimensional table.
- **"How many ways…"** — counting is DP's home turf, and memoisation is often enough.

Non-signals: the input is unsorted and order matters (sort first and check), or the answer mentions a greedy rule that you can prove (see the next chapter, where greedy beats DP for two specific problems).

:::box green "The three-line DP checklist"
1. **State:** what does one cell mean, in English?
2. **Recurrence:** how does a cell depend on smaller cells, and in which directions?
3. **Base and order:** which cells are known without a recurrence, and can you fill the rest in an order that respects every dependency?
:::

:::practice "Fill the table"
1. Implement `coin_change` and test `([1, 5, 10, 25], 63) = 6`, `([2], 3) = -1`, `([], 0) = 0`.
2. Change the loop order in `coin_change` and explain, with a small example, what problem the new order solves.
3. Implement `edit_distance` and print the table for `("cat", "cut")`. Which cells differ from `("cat", "cats")`?
4. Longest common subsequence: write the recurrence and the base cases before writing code. Then implement it and check `("ABCBDAB", "BDCABA") = 4`.
5. The 0/1 knapsack: `best[i][w]` is the best value using the first `i` items with capacity `w`. Write the recurrence, then explain why looping `w` downwards in the one-dimensional version is required.
:::

## What good looks like

Good DP code names its state in a comment, fills the table in an order it can justify, and uses the two-row optimisation when the input is large. It knows that `@cache` changes a recursion's complexity without changing its depth.

The habit: write the recurrence on paper, in words, before typing. Every DP bug is a wrong recurrence or a fill order that reads a cell before it is computed — and both are visible in a five-row table.

:::resources
WATCH | Dynamic programming: overlapping subproblems — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+dynamic+programming+overlapping+subproblems | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
