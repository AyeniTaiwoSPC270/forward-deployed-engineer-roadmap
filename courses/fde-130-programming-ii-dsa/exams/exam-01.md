# FDE-130 Examination

**Programming II: Data Structures & Algorithms · Term 1 · 2 hours · 100 marks · pass 70**

> Closed book. One side of A4 of your own notes is allowed. No browser, no interpreter, no
> autocomplete. Where a question asks for output, write it exactly. Where it asks for a cost, give
> the complexity *and* the input size it applies to.

**Name:** ______________________  **Date:** ____________  **Score:** ______ / 100

## Instructions

1. Answer in the spaces provided. Marks are for reasoning as well as the final value; where a
   question says "explain", a bare answer scores half.
2. Code must be valid Python 3.10+. You may use the standard library in answers unless a question
   says otherwise.
3. Time guide: A 15 min, B 30 min, C 25 min, D 30 min, E 20 min.
4. Section C snippets all pass a small test suite. The bug is in the edge case, not the happy path.

## Section A — Short answers (20 marks, 2 each)

**A1.** `x in xs` is O(n) for a list and O(1) on average for a set. Explain in one sentence what the
set trades for that speed.

**A2.** A function takes 120 ms on 10,000 rows. If its cost is O(n²), what do you expect on 20,000
rows? If it is O(n log n)?

**A3.** `list.append` is described as O(1) amortised rather than O(1). What does "amortised" add?

**A4.** State the precondition of binary search, and what happens to the answer if it is violated.

**A5.** A `dict` lookup is O(1) on average but O(n) in the worst case. Name the cause of the worst
case.

**A6.** In an open-addressed hash table, why does `delete` mark a tombstone instead of emptying the
slot?

**A7.** How many comparisons does merge sort make on an already-sorted list of 1,000 elements, to the
nearest order of magnitude, and why is it not zero?

**A8.** State one input for which quicksort is O(n²) when the pivot is the last element, and one
change that removes the problem for that input.

**A9.** BFS finds the path with the fewest edges. What does Dijkstra find instead, and what
assumption about the weights does it require?

**A10.** Name the two properties a problem must have for dynamic programming to apply.

## Section B — Reading code (30 marks, 10 each)

Write the exact output. If a line raises, write the exception type and the line that raised.

**B1 (10 marks).**

```python
def steps(n):
    total = 0
    for i in range(n):
        for j in range(i):
            total += 1
    return total

print(steps(5), steps(10))
```

**B2 (10 marks).**

```python
def place(xs, target):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo

data = [1, 3, 3, 5, 9]
print(place(data, 3), place(data, 4), place(data, 10), place(data, 0))
```

**B3 (10 marks).**

```python
import heapq

heap = []
for value in [5, 1, 9, 3, 7]:
    heapq.heappush(heap, value)

first = heapq.heappop(heap)
print(first, heap[0], len(heap))

heapq.heapreplace(heap, 0)
print(heap[0], len(heap), sorted(heap))
```

## Section C — Debugging (25 marks)

Each snippet is wrong in a way its existing tests do not catch. State the bug in one sentence, give
the corrected line(s), and name the case that exposes it.

**C1 (8 marks).**

```python
def contains(xs, target):
    lo, hi = 0, len(xs) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return True
        if xs[mid] < target:
            lo = mid
        else:
            hi = mid - 1
    return False

assert contains([1, 3, 5, 7], 5) is True
```

Two separate defects: one makes the function loop forever on some inputs, the other makes it return
`False` for a value that is present. Find both.

**C2 (8 marks).**

```python
def quicksort(xs):
    if len(xs) <= 1:
        return xs
    pivot = xs[0]
    less = [x for x in xs if x < pivot]
    more = [x for x in xs if x > pivot]
    return quicksort(less) + [pivot] + quicksort(more)
```

On `[3, 1, 2]` this is fine. On `[2, 1, 2]` it returns `[1, 2]`, and the second `2` has vanished.
State the output for `[2, 2, 2]`, explain why elements disappear, and give a fix of no more than
three lines that keeps duplicates.

**C3 (9 marks).**

```python
class Node:
    def __init__(self, value):
        self.value = value
        self.left = self.right = None

def delete(root, value):
    if root is None:
        return None
    if value < root.value:
        root.left = delete(root.left, value)
    elif value > root.value:
        root.right = delete(root.right, value)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        root = root.left          # two children
    return root
```

Inserting 5, 3, 8 and then calling `delete(root, 5)` loses a node. Say which one, what the in-order
traversal is instead of the expected `[3, 8]`, and give the correct two-child case in four lines.

## Section D — Writing code (30 marks)

**D1 (18 marks).** Write `top_k(stream, k)` where `stream` is any iterable of integers and `k` is an
integer. Return a list of the `k` largest values, in descending order, containing duplicates when the
input has them.

Rules:

- the function must keep at most `k + 1` values in memory at any time — you may not build a list of
  the whole stream and sort it;
- `k <= 0` returns `[]`;
- `k` larger than the number of items returns every item, sorted descending;
- an empty stream returns `[]`;
- the function must be O(n log k) time, where n is the number of items.

Marks: 6 for correctness on the normal case, 5 for the two edge cases, 4 for the memory bound being
genuinely respected, 3 for the docstring stating the cost.

**D2 (12 marks).** Write `first_missing(values)`, which takes a list of **distinct** non-negative
integers in ascending order and returns the smallest non-negative integer not present. It must run in
O(log n) time, so no set, no scan.

```python
assert first_missing([0, 1, 3]) == 2
assert first_missing([0, 1, 2, 3]) == 4
assert first_missing([1, 2, 3]) == 0
```

Marks: 6 for the binary search being correct on all three examples, 4 for stating the invariant in a
comment, 2 for the empty-list case.

## Section E — Judgement (10 marks)

**E1 (5 marks).** A customer's nightly script takes nine minutes on 180,000 payments matched against
40,000 invoices, with a nested loop. You have four hours. Name the first thing you measure, the fix
you would make first, and the two things you would *not* spend time on.

**E2 (5 marks).** You must add prefix completion over 800,000 product names, answering in under 20 ms.
Compare a trie, a sorted list with `bisect`, and a precomputed prefix table on the two axes that
decide it: query cost and memory. Recommend one for this size, in three sentences.

---

**End of paper.** Total: 100 marks. Pass: 70.
