# FDE-130 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Award marks for reasoning, not only the final token. Where a question asks for a cost, require the
> complexity **and** its justification; a bare `O(n log n)` with no reason earns half. Accept any
> correct alternative that names the same mechanism.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** The set hashes each element into a bucket, so membership is one hash plus a probe rather
than a comparison with every element; it pays for that with memory (a bucket array with spare
capacity) and by giving up order. *1 for hashing/constant probes, 1 for the memory or order trade.*

**A2 (2).** Quadratic scales with the square: doubling n multiplies the time by four, so about 480 ms.
Linearithmic multiplies by a little over two — `2 · (log 20,000 / log 10,000) ≈ 2.15` — so about
260 ms. *1 each; accept 2.1–2.2× for the second.*

**A3 (2).** Most appends are O(1), but occasionally the backing array is full and everything is
copied, which is O(n); "amortised O(1)" means the total cost of n appends is O(n), so the average is
constant even though a single call can be expensive. *1 for the occasional copy, 1 for the total-cost
framing.*

**A4 (2).** The sequence must be sorted according to the same order the comparison uses. If it is
not, the halving decision is made on a false premise and the answer is arbitrary — sometimes right by
luck, never reliable. *1 for sorted, 1 for "arbitrary/unreliable, not merely wrong at the edges".*

**A5 (2).** Hash collisions: if many keys land in the same slot — a bad hash, an adversarial key set,
or a load factor near 1 — the probe sequence degenerates into a linear scan of a cluster, which is
O(n). *1 for collisions, 1 for the clustering/degenerate probing consequence.*

**A6 (2).** Emptying the slot would break every probe chain that passes through it: a later lookup
for a key placed after the hole would stop at the empty slot and report "absent" for a key that is
present. The tombstone says "keep probing" and is reusable by the next insert. *1 for the broken
chain, 1 for reuse.*

**A7 (2).** About 10,000 comparisons — `n·log₂n ≈ 1,000 × 10`, and each merge level makes roughly one
comparison per element. It is not zero because the algorithm has no way to know the halves are
already ordered without comparing them; it does not detect runs unless it is Timsort. *1 for the
order of magnitude, 1 for "it cannot know without comparing".*

**A8 (2).** Already-sorted (or reverse-sorted) input: every partition puts all remaining elements on
one side, so the depth is n and the cost is n². The fix is to choose the pivot by a rule the input
cannot control — middle element, median of three, or a random pivot. *1 for the input, 1 for the fix.*

**A9 (2).** Dijkstra finds the path with the smallest total **weight**. It requires all edge weights
to be non-negative, because its invariant is that a settled node's distance is final. *1 for weighted
cost, 1 for non-negative weights.*

**A10 (2).** Optimal substructure (the best answer is built from best answers to subproblems) and
overlapping subproblems (the same subproblem recurs, so caching or tabulation saves work). *1 each.*

## Section B — Reading code (30 marks, 10 each)

**B1 (10).**

```
10 45
```

`steps(n)` counts pairs `(i, j)` with `0 ≤ j < i < n`, which is `n(n−1)/2`: 10 for n = 5, 45 for
n = 10. *4 for the first value, 4 for the second, 2 for showing the closed form or the trace.*

**B2 (10).**

```
1 3 5 0
```

`place` is a lower bound: the first index whose value is ≥ the target, or `len(xs)` if none. For 3,
the first of the two 3s is at index 1. For 4, insertion point is 3 (before the 5). For 10, all
elements are smaller, so 5. For 0, the answer is 0. *2–3 marks per value; 10 only if all four are
right.*

**B3 (10).**

```
1 3 4
0 4 [0, 5, 7, 9]
```

After the pushes the heap array is a valid min-heap with 1 at the root. `heappop` returns 1 and
leaves 3 at the root with four items. `heapreplace(heap, 0)` pops the root (3) and pushes 0 in one
operation, so the root becomes 0 and the length stays 4; the remaining items are 5, 7, 9. *4 for the
first line, 6 for the second, with partial credit for the correct root and length.*

## Section C — Debugging (25 marks)

**C1 (8).**

- **Defect 1: `lo = mid` does not shrink the range.** When the target is above `xs[mid]` and the
  range has two elements, `mid` equals `lo` and the loop never moves. Example: `contains([1, 2], 2)`
  loops forever.
- **Defect 2: `while lo < hi` never examines a one-element range.** `contains([7], 7)`: `lo = hi = 0`,
  the loop body never runs, and the function returns `False` for a value that is present.

Corrected lines:

```python
while lo <= hi:
    mid = (lo + hi) // 2
    if xs[mid] == target:
        return True
    if xs[mid] < target:
        lo = mid + 1
    else:
        hi = mid - 1
```

*4 for each defect named with the case that exposes it, 4 for a correction that fixes both (the
`lo = mid + 1` alone fixes only the hang; the `<=` alone still loops).*

**C2 (8).**

`quicksort([2, 1, 2])` returns `[1, 2]`; `quicksort([2, 2, 2])` returns `[2]`. The pivot is not
excluded from the comprehensions, and the comparisons are strict (`<`, `>`), so every element equal
to the pivot — including the pivot itself — is dropped by both lists. Only the single `[pivot]` in
the middle survives.

Fix:

```python
less = [x for x in xs if x < pivot]
equal = [x for x in xs if x == pivot]
more = [x for x in xs if x > pivot]
return quicksort(less) + equal + quicksort(more)
```

*3 for the two outputs, 3 for the explanation (pivot dropped because comparisons are strict), 2 for
a fix that keeps duplicates.*

**C3 (9).**

The node lost is 8, the right subtree of the deleted node. In-order gives `[3]` instead of
`[3, 8]`: `root = root.left` replaces the node with its left child and never reattaches the right
subtree.

Correct two-child case:

```python
successor = root.right
while successor.left is not None:
    successor = successor.left
root.value = successor.value
root.right = delete(root.right, successor.value)
```

*3 for naming 8, 3 for `[3]`, 3 for a correction that uses the successor (or the predecessor) and
deletes it from the appropriate subtree.*

## Section D — Writing code (30 marks)

**D1 (18).**

```python
import heapq


def top_k(stream, k):
    """Return the k largest values in descending order.

    O(n log k) time and O(k) space: a min-heap of at most k values is kept,
    so memory does not grow with the stream.
    """
    if k <= 0:
        return []
    heap = []
    for value in stream:
        if len(heap) < k:
            heapq.heappush(heap, value)
        elif value > heap[0]:
            heapq.heapreplace(heap, value)
    return sorted(heap, reverse=True)
```

- Normal case: 6 marks. The heap must be a **min**-heap so the smallest of the current best k sits at
  the root and can be evicted; a max-heap of size k keeps the wrong k.
- Edge cases: 5 marks — 3 for `k <= 0`, 2 for `k > n` (returns everything sorted).
- Memory bound: 4 marks. Reading `list(stream)` or `sorted(stream)` anywhere is 0 for this criterion
  even if the answers are right.
- Docstring stating O(n log k) and O(k): 3 marks.

A slower but acceptable variant pushes everything and pops `n − k` times: O(n log n), which loses the
memory-bound marks only if it materialises the stream; state the deduction.

**D2 (12).**

```python
def first_missing(values):
    """Smallest non-negative integer not in a sorted, duplicate-free list. O(log n)."""
    # Invariant: values[i] == i for every i < lo, and values[i] > i for every i >= hi.
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if values[mid] == mid:
            lo = mid + 1          # this position is covered
        else:
            hi = mid              # the first gap is at or before mid
    return lo
```

The invariant is the mark: in a complete prefix `0, 1, 2, …, k−1` the value at index `i` equals `i`,
so the first index where that fails is exactly the missing number. *6 for correct answers on the three
examples, 4 for the invariant written down, 2 for `[]` returning 0 — which the code does without a
special case.*

## Section E — Judgement (10 marks)

**E1 (5).** Measure first with a profiler (`cProfile`, `cumtime`) and count the real `n`: 180,000
× 40,000 ≈ 7.2 × 10⁹ comparisons, which is a quadratic, not a slow machine. Fix the algorithm: build
a dict from invoice id to invoice once, then one pass over payments — O(n + m). *2 for profiling, 2
for the dict/index fix, 1 for quantifying the cost.*

Do not spend time on micro-optimisations inside the inner loop (caching attributes, hoisting `len`),
and do not propose "run it on a bigger machine" — neither changes the growth. *1 mark for naming
either, 1 for the other.*

**E2 (5).** A trie answers in time proportional to the prefix plus the number of matches but costs
hundreds of megabytes at 800,000 names in Python; a sorted list with `bisect` costs O(log n) plus a
short slice, uses the existing strings, and is cache-friendly; a precomputed prefix table is O(1) at
query time and small, but only contains the prefixes someone generated. At 20 ms for 800,000 names,
the sorted list (or a static prefix table for the top 10 per prefix) is enough; build the trie only if
measurements show the extra 10 ms matters. *2 for the cost comparison, 2 for memory, 1 for a
recommendation with a reason.*

---

**End of model answers.** Distribution of marks: A 20, B 30, C 25, D 30, E 10. Pass 70.
