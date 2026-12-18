# FDE-120 · Answer Key

---

## `Q1` (10 × 1)

1. Append O(1) amortised; `in` on a list O(n); dict lookup O(1) average; dict insert O(1) average; `sorted()` O(n log n).
2. A set is a hash table: membership is a hash lookup, O(1) average, versus a linear scan.
3. O(n) — the output grows with the input.
4. O(n²) worst case, O(n) typical. It is still O(n²) asymptotically; the 1% only changes constants. Say both and say which you'd quote to a colleague.
5. Lists are mutable, so their hash could change after insertion; tuples are immutable and hashable if their contents are.
6. ~10,000 vs ~1,000,000 operations — two orders of magnitude.
7. `sorted()` is a pure function usable on any iterable; `.sort()` is an in-place list method that saves memory.
8. A min-heap of size 10 — O(n log 10) = effectively O(n) time, O(1) extra space. (`heapq.nlargest`.)

## `Q2` (10 × 1)

1. Base: empty list → 0. Recursive: `xs[0] + total(xs[1:])`.
2. `RecursionError: maximum recursion depth exceeded`.
3. Sorted (or otherwise ordered) input, and random access by index.
4. Merge sort always splits evenly and merges in linear time; quicksort's pivot can be consistently bad (e.g. already-sorted input with a first-element pivot).
5. Equal elements keep their original relative order — matters when sorting by a secondary key after a primary one, or when the order encodes time.
6. Integer overflow in fixed-width types; fix with `low + (high - low) // 2`.
7. Small n (linear scan wins on constants), unsorted data, or streaming data you cannot re-read.
8. Caching results of subproblems. Suitable when the problem has **overlapping subproblems** and **optimal substructure**.

---

## `E1` (15)

### Part A (5)
1. O(n) time, O(n) space — one pass, one output list.
2. O(n²) time, O(n) space — `insert(0, ...)` shifts every element each time.
3. O(n²) time, O(1) space — nested loops with slicing (the slice itself adds O(n) per iteration, so a defender of O(n³) is also right if they say why). Accept O(n²) or O(n³) with the reasoning.

### Part B (5)
(a) Stream the file once, count matches — O(n), O(1) memory.
(b) A `Counter`/dict keyed by normalised message; keep a heap of the top 20 — O(n) memory in the number of distinct messages.
(c) If one pass is allowed, a set of seen request IDs, or just scan for the one ID and stop early; if repeated lookups, build an index (set or dict) once.
Award for naming the structure *and* the reason.

### Part C (5)
```python
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return (seen[target - n], i)
        seen[n] = i
    return None
```
3 = correct algorithm, O(n) · 1 = handles duplicates correctly (each index used once) · 1 = returns `None` for no solution and does not assume non-empty input.

**Total 15.** Below 10 → redo the week-18 problems before `P1`.
