# Heaps and priority queues

> A heap is a tree stored in an array, with one rule: every parent is smaller than its children. That rule is weak enough to maintain in O(log n) and strong enough to give you the minimum in O(1).

Sorting gives you everything in order, once, at O(n log n). A heap gives you the smallest item at any moment, at O(log n) per update — which is what a scheduler, a top-k report and Dijkstra actually need. This chapter builds one, uses `heapq`, and explains the two tricks that turn a max-heap into a min-heap and a heap into a top-k.

## The rule, and the array

A **min-heap** is a binary tree where every parent's key is ≤ its children's keys. It says nothing about left versus right, and nothing about the rest of the ordering — only that the root is the global minimum.

The tree is stored in a flat list, level by level, with no pointers:

```text
index:   0    1    2    3    4    5    6
value: [ 3,  5,  8, 10,  9, 12, 14]

            3
          /   \
         5     8
        / \   / \
      10   9 12 14
```

The arithmetic that replaces pointers:

- parent of i: `(i - 1) // 2`
- left child: `2*i + 1`
- right child: `2*i + 2`

That is the entire reason heaps are fast in practice: no node objects, no pointer chasing, one contiguous array with perfect locality.

## Push and pop

**Push** appends to the end and **sifts up**: while the new item is smaller than its parent, swap.

```python
def push(heap, item):
    heap.append(item)
    i = len(heap) - 1
    while i > 0:
        parent = (i - 1) // 2
        if heap[parent] <= heap[i]:
            break
        heap[parent], heap[i] = heap[i], heap[parent]
        i = parent
```

**Pop** returns the root, moves the last item to the root, and **sifts down**: swap with the smaller child until the rule holds.

```python
def pop(heap):
    if not heap:
        raise IndexError("pop from empty heap")
    top = heap[0]
    last = heap.pop()
    if heap:
        heap[0] = last
        i = 0
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            smallest = i
            if left < len(heap) and heap[left] < heap[smallest]:
                smallest = left
            if right < len(heap) and heap[right] < heap[smallest]:
                smallest = right
            if smallest == i:
                break
            heap[i], heap[smallest] = heap[smallest], heap[i]
            i = smallest
    return top
```

Both operations walk one root-to-leaf path, so both are O(log n). Peeking at the minimum is `heap[0]`, O(1). Building a heap from n items bottom-up is O(n), not O(n log n), because most nodes are near the leaves and sift down a short distance — a fact worth quoting when someone hands you 100,000 items and asks for a heap.

## heapq, and the two tricks

Python's `heapq` operates on a plain list, in place, and is implemented in C:

```python
import heapq

h = []
heapq.heappush(h, 5)
heapq.heappush(h, 3)
heapq.heappush(h, 8)
heapq.heappop(h)          # 3
h[0]                      # 5, without removing

heapq.heapify(list_of_items)          # O(n), in place
heapq.nsmallest(3, items)             # O(n log k), returns sorted
heapq.nlargest(3, items)
```

Three things to remember:

**It is a min-heap only.** For a max-heap, store negated numbers: `heappush(h, -priority)`. For arbitrary objects, push tuples `(priority, tiebreak, item)` — and make the tiebreak unique (a counter) if items are not comparable, or the comparison will fall through to the item and raise.

**The list is the heap.** `heapq` does not own the list; if you mutate it by hand, the invariant is broken and every later operation is undefined. Use the functions, not `h.sort()`.

**`heapify` is O(n).** Building by repeated `heappush` is O(n log n); `heapify` is linear and is the right way to start from a list you already have.

## Top-k: the pattern that pays for itself

"Give me the ten slowest endpoints out of two million requests" is a weekly ticket. Sorting two million rows costs O(n log n) and allocates a two-million-element sorted list. A heap of size k costs O(n log k) and k memory:

```python
import heapq

def slowest(rows, k):
    h = []                       # min-heap of (ms, path)
    for r in rows:
        item = (r["ms"], r["path"])
        if len(h) < k:
            heapq.heappush(h, item)
        elif item > h[0]:
            heapq.heapreplace(h, item)
    return sorted(h, reverse=True)
```

The heap holds the k largest seen so far; its root is the smallest of those, so it is the one to evict. `heapreplace` is one sift instead of a pop and a push. For k = 10, this is effectively a linear pass: 2 million comparisons, a handful of sifts.

`heapq.nlargest(k, rows, key=...)` does this for you, and is the right first answer. Write the loop once to understand it; ship the function.

## Merging sorted streams

`heapq.merge` takes several sorted iterables and yields one sorted stream, O(log k) per item and O(k) memory. It is the correct way to merge hourly log files, paginated API results or sorted shards without loading them all:

```python
import heapq

def merged(paths):
    files = [open(p, encoding="utf-8") for p in paths]
    try:
        yield from heapq.merge(*files, key=lambda line: line.split(",")[0])
    finally:
        for fh in files:
            fh.close()
```

That `finally` matters: an exception mid-iteration must close every file, and generators do not close themselves when abandoned.

:::box amber "Stability in a heap is not free"
A heap does not preserve insertion order among equal priorities. If two tasks have the same priority and the order matters, include a monotonically increasing counter in the tuple: `(priority, seq, task)`. Without it, the order is an implementation detail, and a test that depends on it will fail on a different Python build.
:::

## Scheduling, in twenty lines

A priority queue is the shape of every work queue with priorities:

```python
import heapq, itertools

class Scheduler:
    def __init__(self):
        self._q = []
        self._seq = itertools.count()

    def add(self, priority, job):
        heapq.heappush(self._q, (priority, next(self._seq), job))

    def next(self):
        if not self._q:
            raise LookupError("no jobs")
        return heapq.heappop(self._q)[2]
```

Smaller priority runs first; `next(self._seq)` guarantees that equal priorities run in arrival order. This is a stable priority queue in fifteen lines, and it is what the lab's service-dependency scheduler is built on.

Dijkstra (chapter 15) is the same structure with one addition: a `dist` array that makes stale queue entries skippable. When you pop a node whose recorded distance is already better than the one in the tuple, skip it. That is the difference between O((V+E) log V) and an exponential number of reprocessed nodes.

:::practice "Heap by hand"
Start with an empty min-heap and perform: push 7, 2, 9, 4, 1; pop; push 3; pop.

1. Draw the array after each operation and mark the sift path.
2. What are the contents after the final pop, as an array?
3. Convert the sequence to a max-heap by negation and give the first three pops.
4. For 1,000,000 items and k = 20, compare the memory of `sorted(rows)[:20]` with `heapq.nsmallest(20, rows)`.
5. Why is `heapify` O(n) while n pushes are O(n log n)? Argue with the height of the nodes.
:::

## What good looks like

Good code uses `heapq` rather than sorting when it only needs the extreme k, and it names the tiebreak so equal priorities are deterministic. It knows the heap is a list and treats the list as private.

The habit: when a ticket says "top N", "next task", "smallest so far" or "merge sorted streams", reach for a heap before reaching for `sorted`. The sort is the right answer only when you need all of the order, all at once.

:::resources
WATCH | Heaps and priority queues — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+heaps+priority+queues | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
