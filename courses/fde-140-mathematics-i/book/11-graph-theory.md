# Graph theory: trees, connectivity, colouring

> Every dependency graph, permission graph, service map and org chart is the same object, and the same six theorems apply to all of them.

A **graph** is a set of vertices and a set of edges between them. Directed or undirected, weighted or not, labelled or not — the vocabulary changes, the theorems do not. FDE-130 taught you the algorithms (BFS, DFS, Dijkstra, topological sort); this chapter is the structure behind them: what makes a graph a tree, when a schedule exists, how many colours a conflict graph needs, and why some graphs cannot be drawn without crossings.

## Vocabulary that earns its keep

- **Degree** of a vertex: the number of incident edges. In a directed graph, in-degree and out-degree.
- **Path**: a sequence of edges; **simple** if no vertex repeats.
- **Cycle**: a path that returns to its start.
- **Connected**: a path between every pair (for directed: *strongly* connected).
- **Component**: a maximal connected subgraph.
- **Tree**: connected and acyclic. **Forest**: acyclic. **DAG**: directed and acyclic.
- **Bipartite**: vertices split into two sides with edges only between sides.
- **Planar**: drawable in the plane without crossing edges.

## The handshake lemma, and what degree counts

```
Σ deg(v) = 2|E|
```

Every edge contributes 2 to the degree sum. Consequences: the number of odd-degree vertices is always even; and if you have a list of "connections per node", the sum must be even or the data is corrupt. In a directed graph, `Σ in-deg = Σ out-deg = |E|`, which is the invariant that catches a permissions import that adds a role assignment without its reverse index.

## Trees, and the six equivalent definitions

For a graph with n vertices, the following are equivalent:

1. connected and acyclic;
2. connected with exactly n − 1 edges;
3. acyclic with exactly n − 1 edges;
4. exactly one simple path between every pair;
5. connected, and removing any edge disconnects it;
6. acyclic, and adding any edge creates a cycle.

Each is a different test, and each is used in practice: (2) for validation ("a tree on n nodes has n−1 edges"), (4) for routing, (5) for "which dependency is critical", (6) for cycle detection in a migration set.

The parent/child structure of a tree is what makes an **org chart** work: every node has exactly one parent (except the root), the depth is the path length, and the **lowest common ancestor** of two nodes is the nearest shared manager. If the data has a cycle in `reports_to`, it is not a tree, and every ancestor query will loop — which is why lab 3's relation classifier checks acyclicity before anything else.

:::box "A forest is a set of trees, and a DAG is not a tree"
"Acyclic" does not imply "tree": a DAG can have a node with two parents (`a → c`, `b → c`). Trees are DAGs with in-degree at most 1. Confusing the two is how a build system ends up running a step twice — the DAG is legitimate, but the code assumed a tree and stored a single `parent` pointer.
:::

## Connectivity and cuts

A **cut** partitions the vertices into two non-empty sets. The **size** of a cut is the number of edges crossing it. The minimum cut is the bottleneck: the smallest number of edges whose removal disconnects the graph. In a service map, that is the number of independent paths; in a permission graph, the smallest set of links that isolates a user from a resource; in a network, the capacity of a link set.

**Menger's theorem** ties cuts to paths: the maximum number of edge-disjoint paths between two vertices equals the minimum edge cut separating them. You do not need to compute it, but the statement is a useful review question — "how many independent ways can this request reach the database?" — and the answer is a number, not a feeling.

For directed graphs, **strongly connected components** (Tarjan, Kosaraju) are the maximal mutually reachable sets. Collapse each SCC to a single node and the result is a DAG; that is how you find the cyclic cluster in a dependency graph and report "these four packages are mutually dependent" instead of "cycle found".

## Bipartite graphs and 2-colouring

A graph is bipartite iff it has no odd cycle. Checking is a BFS that alternates colours; a conflict edge within a colour is an odd cycle.

This is the model for "split these items into two groups with no conflicts": reviewers and submissions (no reviewer reviews their own), tasks and machines (no task on a machine it cannot run), users and roles (no user gets two conflicting roles). If the conflict graph is bipartite, a split exists; if not, no split exists, and the odd cycle is the proof — which is far more useful in a ticket than "infeasible".

## Colouring

A **proper colouring** assigns colours so no edge has both ends the same. The minimum number is the **chromatic number** χ. Facts worth knowing:

- `χ ≤ Δ + 1` (greedy bound, Δ = max degree) — the guarantee your scheduler gets for free.
- `χ = 2` iff bipartite.
- Deciding whether `χ ≤ 3` is NP-complete (chapter 13), so in general no fast exact algorithm is known.
- Interval graphs (meetings, shifts on a timeline) have `χ` equal to the maximum overlap, and greedy by end time achieves it — which is why shift scheduling by "most constrained first" works and graph colouring in general does not.

The practical lesson: model the problem as colouring, then ask what *kind* of graph you have. Interval or chordal graphs are easy; arbitrary graphs are not, and a greedy heuristic with a stated bound is the honest deliverable.

## Euler and Hamilton

An **Eulerian path** uses every edge exactly once; it exists iff exactly 0 or 2 vertices have odd degree (and the graph is connected). An **Hamiltonian path** visits every vertex once; deciding whether one exists is NP-complete. Two problems that sound identical, one with a two-line test and one that has resisted forty years of effort. This pair is the best illustration in the book of why "it sounds like the same problem" is not an argument.

:::practice "Draw it before you code it"
1. Verify the handshake lemma on a graph of your own service dependencies. Is the degree sum even? If not, what does that mean about the data?
2. Take an org chart export with 200 rows and prove it is a tree using two of the six equivalent definitions. Then find the LCA of two employees by hand.
3. Model a reviewer-assignment problem as a bipartite graph. When does a valid assignment exist, and what does an odd cycle mean in that domain?
4. Five packages are mutually dependent. Describe what a strongly-connected-components algorithm reports, and how you would use it to break the cycle.
5. Explain why the greedy colouring bound `Δ+1` is a guarantee but not an optimum. Give a graph where greedy uses Δ+1 colours and χ is 2.
:::

The structural questions — is it a tree, is it acyclic, is it bipartite, is it planar — are cheap to answer and decide which algorithms are even applicable. Ask them before choosing an algorithm, and you will avoid most of the "why is this traversal looping" incidents.

:::resources
WATCH | Graph theory: trees, connectivity, colouring — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+graph+theory+trees+connectivity+colouring | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
