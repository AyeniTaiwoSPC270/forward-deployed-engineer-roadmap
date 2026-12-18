# Appendix A — Reference

> Keep this at the desk. It is the part of the book you will use most once you have read the rest.

## A.1 Costs of Python operations

The number you want before writing the loop.

| Operation | Cost | Note |
|---|---|---|
| `xs[i]` list index | O(1) | |
| `xs.append(x)` | O(1) amortised | occasional O(n) realloc |
| `xs.insert(0, x)` | O(n) | shifts everything |
| `xs.pop()` | O(1) | |
| `xs.pop(0)` | O(n) | use `deque.popleft()` |
| `x in xs` (list) | O(n) | the most common quadratic |
| `x in s` (set) | O(1) avg | O(n) worst |
| `d[k]`, `d[k] = v` | O(1) avg | |
| `xs.sort()` | O(n log n) | Timsort, stable |
| `sorted(xs)` | O(n log n) | copy |
| `min/max/sum(xs)` | O(n) | |
| `xs[a:b]` slice | O(b−a) | copies |
| `len(xs)` | O(1) | |
| `xs1 + xs2` | O(n+m) | copies |
| `"".join(parts)` | O(total) | not O(n²), unlike `+=` in a loop |
| `heapq.heappush/pop` | O(log n) | |
| `heapq.heapify` | O(n) | |
| `bisect.bisect_left` | O(log n) | |
| `deque.append/popleft` | O(1) | both ends |
| `deque` index in middle | O(n) | it is a linked list of blocks |
| `dict.keys()` iteration | O(n) | |
| `set` union/intersection | O(len smaller) to O(sum) | |
| `str.startswith`, `in` (str) | O(len prefix) / O(n·m) | substring search is not O(1) |

## A.2 Structures, at a glance

| Structure | Python | Lookup | Insert | Delete | Ordered | Key cost |
|---|---|---|---|---|---|---|
| dynamic array | `list` | O(1) idx | O(1) end | O(n) front | insertion | contiguous |
| linked list | (hand-rolled) | O(n) | O(1) at node | O(1) at node | insertion | pointer per node |
| stack | `list` | — | O(1) | O(1) | LIFO | |
| queue | `deque` | — | O(1) | O(1) | FIFO | |
| hash map | `dict` | O(1) avg | O(1) avg | O(1) avg | insertion | ~60 B entry |
| hash set | `set` | O(1) avg | O(1) avg | O(1) avg | insertion | ~32 B entry |
| sorted array | `list` + `bisect` | O(log n) | O(n) shift | O(n) shift | sorted | contiguous |
| heap | `heapq` | O(1) min | O(log n) | O(log n) | partial | contiguous |
| BST (balanced) | (rarely; `sortedcontainers`) | O(log n) | O(log n) | O(log n) | sorted | pointer per node |
| trie | (hand-rolled) | O(len key) | O(len key) | O(len key) | prefix | large per node |

## A.3 Sorting

| Algorithm | Best | Average | Worst | Space | Stable |
|---|---|---|---|---|---|
| insertion | O(n) | O(n²) | O(n²) | O(1) | yes |
| selection | O(n²) | O(n²) | O(n²) | O(1) | no |
| bubble | O(n) | O(n²) | O(n²) | O(1) | yes |
| merge | O(n log n) | O(n log n) | O(n log n) | O(n) | yes |
| quicksort (3-way) | O(n log n) | O(n log n) | O(n²) | O(log n) | no |
| heapsort | O(n log n) | O(n log n) | O(n log n) | O(1) | no |
| Timsort (`sorted`) | O(n) | O(n log n) | O(n log n) | O(n) | yes |
| counting (integer keys) | O(n+k) | O(n+k) | O(n+k) | O(k) | yes |

```python
xs.sort(key=lambda r: (r["team"], -r["score"]))   # multi-key, mixed direction
sorted(rows, key=operator.itemgetter("date"))     # faster than a lambda
xs.sort(key=str.lower)                             # case-insensitive
sorted(items, key=lambda kv: kv[1], reverse=True)  # by value
```

## A.4 Searching

```python
import bisect

i = bisect.bisect_left(xs, t)        # first index >= t, len if none
j = bisect.bisect_right(xs, t)       # first index > t
count = j - i                         # occurrences of t
found = i < len(xs) and xs[i] == t

def first_true(lo, hi, pred):         # smallest x with pred(x)
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

## A.5 Graphs

```python
from collections import deque
import heapq

def bfs(graph, start):
    dist, parent, q = {start: 0}, {start: None}, deque([start])
    while q:
        n = q.popleft()
        for m in graph.get(n, ()):
            if m not in dist:
                dist[m] = dist[n] + 1
                parent[m] = n
                q.append(m)
    return dist, parent

def dijkstra(graph, start):
    dist, pq, done = {start: 0}, [(0, start)], set()
    while pq:
        d, n = heapq.heappop(pq)
        if n in done:
            continue
        done.add(n)
        for m, w in graph.get(n, ()):
            if d + w < dist.get(m, float("inf")):
                dist[m] = d + w
                heapq.heappush(pq, (d + w, m))
    return dist
```

| Algorithm | Cost | Answers |
|---|---|---|
| BFS | O(V+E) | fewest hops, reachability, components |
| DFS | O(V+E) | reachability, cycles, topological order |
| Dijkstra | O((V+E) log V) | cheapest path, non-negative weights |
| Bellman–Ford | O(VE) | cheapest path, negative weights, detects negative cycles |
| Floyd–Warshall | O(V³) | all pairs |

## A.6 Recurrences you will meet

| Recurrence | Closed form | Example |
|---|---|---|
| T(n) = T(n−1) + c | O(n) | linear recursion, loop |
| T(n) = T(n−1) + cn | O(n²) | selection sort, worst quicksort |
| T(n) = 2T(n/2) + cn | O(n log n) | merge sort, balanced quicksort |
| T(n) = 2T(n/2) + c | O(n) | binary tree traversal |
| T(n) = T(n/2) + c | O(log n) | binary search |
| T(n) = 2T(n−1) + c | O(2ⁿ) | naive Fibonacci, subsets |

## A.7 Dynamic programming patterns

| Problem | State | Recurrence |
|---|---|---|
| Fibonacci | `f[n]` | `f[n-1] + f[n-2]` |
| coin change (min) | `best[a]` | `1 + min(best[a-c])` |
| knapsack 0/1 | `best[i][w]` | `max(skip, take)` |
| edit distance | `d[i][j]` | `1 + min(del, ins, sub)` |
| longest common subsequence | `lcs[i][j]` | match ? `1 + lcs[i-1][j-1]` : `max(...)` |
| longest increasing subsequence | `lis[i]` | `1 + max(lis[j] for j < i, xs[j] < xs[i])` |
| grid paths | `ways[i][j]` | `ways[i-1][j] + ways[i][j-1]` |

The three-row checklist: state in English, recurrence with directions, base cases and fill order.

## A.8 Measuring

```python
import time, cProfile, tracemalloc, sys

t0 = time.perf_counter()
work()
print(f"{(time.perf_counter() - t0) * 1000:.1f} ms")

cProfile.run("work()", sort="cumtime")

tracemalloc.start()
work()
print(f"peak {tracemalloc.get_traced_memory()[1] / 1e6:.1f} MB")

print(sys.getrecursionlimit())     # 1000 by default
```

Rules: measure before optimising, report n with every timing, run three times and take the median, and never compare two implementations on different machines or with different data without saying so.

## A.9 Complexity in one page

- Drop constants: O(2n) = O(n).
- Drop lower terms: O(n² + n) = O(n²).
- Nested loops multiply; sequential loops add.
- Halving the range each step is log n.
- Recursion depth is stack space; O(n) depth on 10⁶ items fails in Python.
- `if x in some_list` inside a loop is the single most common accidental O(n²).
- Space counts: a dict of 10⁶ entries is hundreds of megabytes.

## A.10 Vocabulary

| Term | Means |
|---|---|
| amortised | average per operation over a sequence, e.g. `list.append` |
| stable | equal elements keep their input order |
| in place | O(1) extra space (or O(log n) for recursion) |
| invariant | a statement true before and after every loop iteration |
| DAG | directed graph with no cycles |
| relaxation | improving a tentative distance in a shortest-path algorithm |
| memoisation | caching a function's results by arguments |
| tabulation | filling a DP table bottom-up |
| monotone predicate | false…false, true…true — binary searchable |
| load factor | entries ÷ buckets in a hash table |
