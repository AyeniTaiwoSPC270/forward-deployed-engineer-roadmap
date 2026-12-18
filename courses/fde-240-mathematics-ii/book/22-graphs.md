# Graphs: systems as nodes and edges

> Dependencies, call graphs, org charts, data lineages, social networks — once a problem is a graph, a small set of algorithms answers questions that look impossible in a table.

## The vocabulary, precisely

A graph is a set of **nodes** (vertices) and **edges** connecting them. Edges may be **directed** (a call goes one way), **weighted** (a cost or latency), and may form **cycles** (A calls B calls A).

```python
def build_graph(edges):
    g = {}
    for a, b in edges:
        g.setdefault(a, []).append(b)
        g.setdefault(b, [])
    return g
```

Getting the direction right is half the work. "Service A depends on B" is an edge A → B; traversing it forwards answers "what does A need?", backwards answers "what breaks if B dies?".

## Traversal: BFS and DFS

**Breadth-first** visits in order of distance. It finds shortest paths in unweighted graphs and answers "how far is this?".

```python
from collections import deque

def bfs(g, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        node = q.popleft()
        for nxt in g[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                q.append(nxt)
    return dist
```

**Depth-first** goes as deep as possible. It finds cycles, topological order, and connected components.

Both are O(V + E). If a graph algorithm feels slow, the usual cause is a list used as a set for visited nodes.

## Topological order

A directed acyclic graph (DAG) has a linear order where every edge points forward. That order is the deployment order of services, the execution order of a build, the migration order of tables.

```python
def topo_sort(g):
    indeg = {n: 0 for n in g}
    for n in g:
        for m in g[n]:
            indeg[m] += 1
    q = deque([n for n in g if indeg[n] == 0])
    order = []
    while q:
        n = q.popleft()
        order.append(n)
        for m in g[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                q.append(m)
    if len(order) != len(g):
        raise ValueError("cycle detected")
    return order
```

Kahn's algorithm, and the length check is the important part: fewer nodes than the graph means a cycle, and a cycle in a dependency graph is a deployment that can never complete. Naming the cycle is the useful error; "topological sort failed" is not.

## Shortest paths

**Dijkstra** for non-negative weights, with a heap:

```python
import heapq

def dijkstra(g, weights, src):
    dist = {n: float("inf") for n in g}
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, n = heapq.heappop(pq)
        if d > dist[n]:
            continue
        for m in g[n]:
            nd = d + weights[(n, m)]
            if nd < dist[m]:
                dist[m] = nd
                heapq.heappush(pq, (nd, m))
    return dist
```

Use it for routing, for finding the cheapest dependency chain, for latency budgets across a call graph. Negative weights require Bellman–Ford; all-pairs on small graphs is Floyd–Warshall.

## Centrality: what matters

Four measures, each answering a different question.

**Degree**: how many connections. Simple, and good enough for "most used".

**Betweenness**: how many shortest paths pass through this node. High betweenness means a bottleneck — remove it and the graph splits. For a service graph, that is the component whose failure has the widest blast radius.

**Closeness**: average distance to everything else. High closeness means well positioned.

**PageRank**: importance by the importance of your neighbours; the eigenvector of the transition matrix. Useful for ranking in a dependency graph where some nodes are depended on by important nodes.

The betweenness insight is the practical one: your architecture's risk is not the service with the most traffic, it is the one on the most paths.

## Beyond the basics

**Minimum spanning tree** for connecting components at least cost — network layout, clustering.

**Max flow / min cut** for capacity and for the reliability question "what is the smallest set of edges whose removal disconnects A from B?" That set is the answer to "what is our single point of failure, stated precisely".

**Community detection** (Louvain, label propagation) for finding modules in a large graph. For a microservice graph, communities often reveal the boundaries the architecture *should* have, as opposed to the ones it has.

**Strongly connected components** (Tarjan, Kosaraju) for finding cycles at a coarser level. Every SCC with more than one node is a group of services that can only be deployed together, which is a fact worth knowing before the release.

## Graphs in the FDE's work

**Dependency mapping.** Build the graph from service manifests or from traces; find cycles, bottlenecks and orphans. This is a one-day script that produces a diagram nobody had.

**Blast radius.** Reverse edges from the failing service, BFS two hops; the set you reach is what to check. An incident runbook generated from a graph beats one written from memory.

**Data lineage.** Table → table edges; the impact of a schema change is a forward traversal. "Changing this column breaks 14 dashboards" is the sentence that prevents an outage.

**Access analysis.** Users → roles → resources; the shortest path from an intern to production is an audit finding.

**Cost attribution.** Nodes as services, edges as traffic; the min cut often reveals where a shared resource should have been split.

## When not to use a graph

If the question is a lookup by key, use a hash map. If it is an aggregate over rows, use a table. Graphs earn their complexity when the *relationships* are the question, and when the traversal is the answer. For everything else they are a slower database with a steeper learning curve.

:::practice "Map a real dependency graph"
1. Write ten edges representing services you know. Build the graph, run BFS from the entry point, and print the layers.
2. Run topological sort. Add an edge that creates a cycle and confirm the error.
3. Implement Dijkstra with latency weights. Find the slowest path from the edge to the database.
4. Compute degree and betweenness (brute force is fine on ten nodes). Identify the bottleneck and compare with your intuition.
5. Reverse the graph and list everything that breaks if the smallest service fails.
6. Write the three-sentence finding: the bottleneck, the blast radius, and the one change you would make.
:::

:::resources
WATCH | Graphs: systems as nodes and edges — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+graphs+systems+nodes+edges | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I state edge direction explicitly before writing any traversal.
- I use a set for visited nodes, and I check for cycles in dependency graphs.
- I look for the bottleneck by betweenness, not by traffic.
:::
