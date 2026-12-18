# Weighted shortest paths: Dijkstra

> BFS counts hops. Reality counts milliseconds, dollars, and retries. Put a number on each edge and BFS stops being correct — but it is one line away from the algorithm that is.

In the last chapter every edge cost the same. Real systems do not work that way: a call to a service in the same datacenter is 2 ms, across a region is 40 ms, across an ocean is 120 ms. This chapter adds weights, shows why BFS gives wrong answers, and builds Dijkstra's algorithm from a priority queue.

## Why BFS fails on weights

```python
graph = {
    "a": [("b", 1), ("c", 10)],
    "b": [("c", 1)],
    "c": [],
}
```

BFS from `a` reaches `c` in one hop and reports distance 1 — meaning "one edge". The cheapest path is `a → b → c`, cost 2 against a direct cost of 10. Two edges, but cheaper. Distance in hops and distance in weight are different questions, and BFS only answers the first.

Dijkstra answers the second: the minimum total weight from a start to every other node, provided all weights are non-negative.

## The algorithm, and the invariant

Keep a tentative distance for every node, initially ∞ except the start at 0. Repeatedly take the unvisited node with the smallest tentative distance, settle it, and relax its outgoing edges: if `dist[u] + w(u, v) < dist[v]`, improve `dist[v]`.

The invariant: **when a node is popped from the priority queue, its distance is final.** It holds because all weights are ≥ 0, so no path discovered later can be shorter than one already settled. That is exactly the assumption that non-negative weights protect, and exactly what breaks with a negative edge.

```python
import heapq

def dijkstra(graph, start):
    dist = {start: 0}
    parent = {start: None}
    pq = [(0, start)]
    done = set()
    while pq:
        d, node = heapq.heappop(pq)
        if node in done:
            continue                 # stale entry
        done.add(node)
        for neighbour, weight in graph.get(node, ()):
            nd = d + weight
            if nd < dist.get(neighbour, float("inf")):
                dist[neighbour] = nd
                parent[neighbour] = node
                heapq.heappush(pq, (nd, neighbour))
    return dist, parent
```

Four details carry the correctness:

- **Lazy deletion.** Python's `heapq` has no decrease-key, so pushing a better distance leaves a stale entry in the queue. The `done` set makes the pop of a stale entry a no-op. This is the idiomatic Python form and is what libraries do.
- **The tuple order matters.** `(distance, node)` compares distance first. If two distances tie, the node is compared — so nodes must be orderable. Use `(distance, counter, node)` when they are not.
- **`dist.get(neighbour, inf)`** rather than a pre-filled dict, so unreachable nodes never appear.
- **The cost is O((V + E) log V)** with a binary heap: each edge can push once, each pop is log V.

## A trace you can check by hand

```
graph = {
  "a": [("b", 2), ("c", 5)],
  "b": [("c", 1), ("d", 7)],
  "c": [("d", 2)],
  "d": [],
}
```

| Pop | dist[a] | dist[b] | dist[c] | dist[d] | Queue after |
|---|---|---|---|---|---|
| a (0) | 0 | 2 | 5 | ∞ | (2,b) (5,c) |
| b (2) | 0 | 2 | 3 | 9 | (3,c) (5,c) (9,d) |
| c (3) | 0 | 2 | 3 | 5 | (5,c) (5,d) (9,d) |
| c (5) stale | — | — | — | 5 | (5,d) (9,d) |
| d (5) | 0 | 2 | 3 | 5 | (9,d) stale, done |

Final distances: a 0, b 2, c 3, d 5. The direct `a → c` edge costs 5 and is beaten by `a → b → c` at 3. The stale `(5, c)` entry is the lazy-deletion artefact, and it is harmless.

## Paths, not just distances

`parent` reconstructs the route:

```python
def path(parent, target):
    if target not in parent:
        return None
    route = []
    while target is not None:
        route.append(target)
        target = parent[target]
    return route[::-1]
```

Return `None` for unreachable targets rather than an empty list — "no path" and "path is empty" are different answers, and callers will conflate them if you let them.

## Where Dijkstra is used for real

- **Routing.** Link-state routing protocols run Dijkstra over the topology.
- **Service dependency cost.** Cheapest deployment order, or the latency cost of a call chain, given measured per-hop latencies.
- **Cost-constrained planning.** Cheapest sequence of migrations when each step has a price and some steps unlock others.
- **Grid pathfinding** with terrain costs, which is Dijkstra on a grid with four or eight neighbours.

The related algorithms, so you can name them: **A\*** is Dijkstra with a heuristic that estimates the remaining distance and stops at the first pop of the target; it is faster when a good heuristic exists. **Bellman–Ford** handles negative edges in O(VE) and detects negative cycles. **Floyd–Warshall** computes all pairs in O(V³) and is right for small dense graphs where you need every pair.

:::box amber "Negative weights break the invariant, not just the answer"
With a negative edge, a node settled early can later be reached more cheaply. Dijkstra will not notice, and the output is wrong without any error. If your weights can be negative — refunds, credits, time-zone offsets that go backwards — the answer is Bellman–Ford, not a tweak to Dijkstra.
:::

## The data-set lesson

A deployed FDE builds a latency graph from traced calls, then asks "what is the slowest path from the gateway to the database". The answer is not a single slow call; it is the sum along a path of individually acceptable ones. That is Dijkstra over the median latency per edge, and it usually finds a chain nobody was looking at.

:::practice "Weight it"
1. Implement `dijkstra` and validate it against brute-force enumeration of all simple paths on 200 random graphs with up to 8 nodes. Do the answers ever differ? Why must they not?
2. Run BFS and Dijkstra on the same weighted graph and report the first case where they disagree.
3. Add `path()` and print the cheapest route in the trace above. Then set the `a → c` weight to 2 and re-run — what changes in the queue?
4. What happens if a node is pushed to the heap twice before either pop? Trace it with `a → b` weight 5, then `a → c → b` weight 1 + 1.
5. A graph has 50,000 nodes and 400,000 edges with whole-millisecond weights under 900. Would a bucket queue beat the binary heap here? Explain.
:::

## What good looks like

Good code uses `heapq` with a `done` set, names the non-negative-weight precondition in a comment, and returns paths as well as distances. It checks unreachability explicitly and never reports ∞ as a distance.

The habit: before choosing an algorithm, ask what one edge costs. Uniform → BFS. Non-negative weights → Dijkstra. Negative → Bellman–Ford. The rest is bookkeeping.

:::resources
WATCH | Weighted shortest paths: Dijkstra — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+weighted+shortest+paths+dijkstra | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
