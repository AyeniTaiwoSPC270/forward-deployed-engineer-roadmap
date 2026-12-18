# Graphs: representation, BFS and DFS

> Trees are graphs with rules. Drop the rules and two traversals still do almost everything: one finds the shortest path in hops, the other finds everything reachable.

A graph is a set of nodes and a set of edges. Services calling each other, packages depending on each other, people who worked together, pages linking to pages — all graphs, and all answerable with the two traversals in this chapter.

## Two representations

**Adjacency list** — a dict from node to a list of neighbours:

```python
graph = {
    "api": ["auth", "db"],
    "auth": ["db"],
    "db": [],
    "worker": ["db", "queue"],
    "queue": [],
}
```

Space is O(V + E), iteration over a node's neighbours is O(degree), and it is the representation to use for sparse graphs — which is almost all real graphs. Edge weights become tuples: `"api": [("auth", 20), ("db", 5)]`.

**Adjacency matrix** — a V×V list of booleans or weights. Space is O(V²), neighbour checks are O(1), and it is right when the graph is dense or when the question is "is there an edge from a to b" millions of times. For 100,000 services, a matrix is 10¹⁰ cells; it is not an option.

| | Adjacency list | Adjacency matrix |
|---|---|---|
| Space | O(V + E) | O(V²) |
| Neighbours of v | O(degree) | O(V) |
| Edge exists? | O(degree) | O(1) |
| Add edge | O(1) | O(1) |
| Good for | most graphs | dense graphs, repeated queries |

## BFS: shortest path in hops

Breadth-first search explores by distance: all nodes one edge away, then two, and so on. Because it visits in non-decreasing distance order, the first time it reaches a node is via a shortest path — in number of edges, not in weight.

```python
from collections import deque

def bfs(graph, start):
    dist = {start: 0}
    parent = {start: None}
    q = deque([start])
    while q:
        node = q.popleft()
        for neighbour in graph.get(node, ()):
            if neighbour in dist:        # visited
                continue
            dist[neighbour] = dist[node] + 1
            parent[neighbour] = node
            q.append(neighbour)
    return dist, parent
```

The three obligations of every traversal:

1. **Mark on enqueue, not on dequeue.** If you mark when popping, a node can be queued several times before it is first popped, which wastes work and can corrupt distances.
2. **Use a deque.** `list.pop(0)` makes the traversal O(V²).
3. **Handle disconnected graphs.** BFS from one start reaches one component; loop over all nodes to cover the graph.

The `parent` dict is the path: follow it backwards from the target. `dist` is the answer to "how many hops".

BFS applications: shortest number of calls between two services, minimum number of edits between two configurations (word ladder), the levels of a hierarchy, and reachability. Its cost is O(V + E) — every node and every edge once.

## DFS: everything reachable, and structure

Depth-first search goes as deep as possible before backing up. The recursive version is three lines; the iterative version uses a stack.

```python
def dfs(graph, node, seen=None):
    seen = set() if seen is None else seen
    seen.add(node)
    for neighbour in graph.get(node, ()):
        if neighbour not in seen:
            dfs(graph, neighbour, seen)
    return seen
```

DFS answers reachability, connectivity, and — with a little bookkeeping — cycle detection and topological order. It does not answer shortest paths: the first path it finds can be arbitrarily long.

The iterative version, which avoids the recursion limit on a 100,000-node graph:

```python
def dfs_iter(graph, start):
    seen, stack = set(), [start]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(n for n in graph.get(node, ()) if n not in seen)
    return seen
```

Note the difference in marking discipline: with a stack, checking on pop is necessary because the same node can be pushed by several parents. That check is O(1), so it costs nothing.

## The failure that produces a hang

The most common graph bug is not a wrong answer; it is a program that never terminates. A cycle plus a missing `visited` check means infinite traversal, and it appears the first time the graph has a back edge.

```python
def broken(graph, node):
    for neighbour in graph[node]:
        broken(graph, neighbour)     # no visited set
```

Every traversal in this chapter has a visited check. Write it before the neighbours, not after; the order is the difference between one visit and a loop.

The second most common is mutating the graph while iterating it — adding edges during BFS — which is the same class of bug as removing from a list while iterating it.

## Connected components, and union-find

"Which services are in the same failure domain?" is a components question: two nodes are connected if a path exists. BFS from every unvisited node labels each component:

```python
def components(graph):
    seen, labels = set(), {}
    for node in graph:
        if node in seen:
            continue
        group = bfs(graph, node)[0].keys()
        for n in group:
            labels[n] = node
        seen.update(group)
    return labels
```

O(V + E) total. **Union-find** (disjoint set union) is the alternative when edges arrive over time and you want to merge components incrementally: `find` with path compression and `union` by rank are effectively O(1) amortised, which is how Kruskal's algorithm and "are these two accounts the same person" systems work.

## Topological order

A directed acyclic graph (DAG) has an order in which every edge points forward: build dependencies, migration order, task scheduling. DFS produces one by appending a node after its descendants and reversing:

```python
def topo_sort(graph):
    order, seen, stack = [], set(), set()

    def visit(node):
        if node in seen:
            return
        if node in stack:
            raise ValueError(f"cycle at {node}")
        stack.add(node)
        for n in graph.get(node, ()):
            visit(n)
        stack.remove(node)
        seen.add(node)
        order.append(node)

    for node in graph:
        visit(node)
    return order[::-1]
```

The `stack` set is what detects a cycle: an edge back into a node currently being visited means there is no valid order. That is the check a package manager runs before installing, and the reason `pip` can tell you about a circular dependency instead of looping.

:::box amber "Recursion depth on real graphs"
A dependency graph 5,000 packages deep is unusual but a linked-list-shaped tree is not: any structure built from sorted inserts, or a chain of migrations, can be 10,000 nodes deep and linear. Iterative DFS with an explicit stack is not optional for tools that run on other people's data.
:::

:::practice "Traverse by hand"
Using `graph = {"a": ["b", "c"], "b": ["d"], "c": ["d", "e"], "d": [], "e": ["a"]}`:

1. Give the BFS order from `a` and the distance to each node. Why is `e` at distance 2 and not 1?
2. Give the DFS order (recursive) from `a`. Run it again with neighbours reversed — does the set of reachable nodes change?
3. Add a `visited` check to a broken traversal and explain, with the cycle `a → e → a`, exactly where the infinite loop occurs.
4. Compute the components of the graph after removing `e → a`. Which node changes component, and why?
5. Is this graph a DAG? What must you remove to make a topological order possible, and what is the order?
:::

## What good looks like

Good graph code always has a visited set, uses a deque for BFS and a stack for DFS, and says whether it is traversing directed or undirected edges. It covers disconnected input by looping over all nodes, and it uses an iterative traversal when the depth is data-dependent.

The habit: draw the graph, name the traversal, and write the visited check first. Every graph bug is one of those three steps, skipped.

:::resources
WATCH | Graphs: representation, BFS and DFS — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+graphs+representation+bfs+dfs | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
