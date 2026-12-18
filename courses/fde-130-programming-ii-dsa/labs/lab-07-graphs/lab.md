# Lab 7 — Graphs: hops, order, and the cheapest route

**Time:** 5 hours · **Weight:** 12% of the lab mark · **Due:** Saturday of week 17

## Goal

Build `paths.py`: a directed, weighted graph read from a file, with four commands over it —
breadth-first distances, depth-first order, Dijkstra's cheapest path, and a topological sort with
cycle detection. Every traversal is deterministic, which means the order you visit neighbours is part
of the specification and not an implementation detail.

The graph in the fixtures is a service topology: `api → auth` costs 20 ms, `api → db` costs 5 ms.
The last command is what a deploy tool runs, and the cycle error is what stops it hanging.

## Required interface

```bash
python paths.py bfs <start> <graph-file>
python paths.py dfs <start> <graph-file>
python paths.py dijkstra <start> <end> <graph-file>
python paths.py topo <graph-file>
```

### The graph file

One edge per line: `source target weight`. `weight` is a positive integer and may be omitted, in
which case it is `1`. Blank lines and `#` comments are skipped.

```
# service latency, milliseconds
api auth 20
api db 5
auth db 3
worker db 1
```

Nodes with no outgoing edges may appear implicitly, or on their own line as `node` with no target —
treat a single-token line as declaring a node with no edges.

Adjacency is **directed**: `api auth 20` means a call from `api` to `auth`. Every command builds its
adjacency lists **sorted by neighbour name**, which is what makes the output deterministic.

### Output

`bfs`:

```json
{"start": "api", "dist": {"api": 0, "auth": 1, "db": 1}, "order": ["api", "auth", "db"]}
```

- `dist` contains every node reachable from `start`, keyed in alphabetical order.
- `order` is the order nodes were dequeued, and uses the sorted-neighbour rule.

`dfs`:

```json
{"start": "api", "order": ["api", "auth", "db"]}
```

`order` is pre-order (node before its neighbours), depth-first, neighbour lists sorted.

`dijkstra`:

```json
{"start": "api", "end": "db", "cost": 5, "path": ["api", "db"]}
```

`cost` is the minimum total weight, `path` includes both endpoints. If `end` is unreachable:

```json
{"start": "api", "end": "isolated", "cost": null, "path": []}
```

`topo`:

```json
{"order": ["api", "auth", "db"]}
```

A topological order where every edge points forward. When several nodes are available, take them in
alphabetical order (Kahn's algorithm with a sorted ready-list), so the output is unique.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON on stdout |
| `start` or `end` not present in the graph | 66 | `paths: no such node: <name>` on stderr |
| malformed edge line (non-integer or non-positive weight, too many fields) | 71 | `paths: line <n>: <reason>` on stderr |
| `topo` on a graph with a cycle | 72 | `paths: cycle through: <node>` on stderr |
| missing file | 65 | `paths: no such file: <path>` on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

Stdout stays empty when the exit code is not 0. An empty graph file is valid: `bfs` on it exits 66
because the start node does not exist, and `topo` prints `{"order": []}`.

## Acceptance criteria

1. `bfs` distances are hop counts, ignoring weights: an edge of weight 20 counts as one hop.
2. `bfs` finds every node reachable through directed edges and nothing else.
3. `bfs` and `dfs` orders follow the sorted-neighbour rule exactly.
4. `dfs` order differs from `bfs` order on at least one fixture, in the way the algorithms differ.
5. `dijkstra` returns the cheapest path, not the one with fewest hops, when they differ.
6. `dijkstra` returns `cost: null, path: []` for an unreachable target.
7. `dijkstra` with start equal to end returns cost 0 and a single-node path.
8. `topo` orders every edge forward and breaks ties alphabetically.
9. `topo` exits 72 and names a node in the cycle for a cyclic graph.
10. A graph of 5,000 nodes and 20,000 edges answers `bfs` and `dijkstra` in under 3 seconds.

## How it is marked

| Criterion | Points |
|---|---|
| `bfs`: distances, reachability, deterministic order | 20 |
| `dfs`: pre-order, deterministic order | 15 |
| `dijkstra`: correct cost and path, unreachable, self | 25 |
| `topo`: Kahn with alphabetical tie-break, cycle detection | 20 |
| Errors: 66 / 71 / 72 / 65 | 15 |
| Structure: one loader, one traversal per function | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Build the adjacency once.** A `load(path)` returning `{node: [(neighbour, weight), ...]}` with
   sorted neighbour lists, and a node set that includes targets. Every command uses it; parsing three
   times is how the edge cases diverge.
2. **BFS marks on enqueue.** Record the distance when you push, not when you pop, or a node can be
   enqueued twice and its distance overwritten.
3. **DFS pre-order is "append on entry".** With a recursive walk over sorted neighbours, the order is
   exactly reproducible; the iterative version needs the neighbours pushed in reverse to match it.
4. **Dijkstra needs the stale check.** `heapq` has no decrease-key: push the improved distance and
   skip entries whose node is already settled. Without the `done` set, a node is processed twice.
5. **Ties in `dijkstra`.** Relax only on `nd < dist[n]`, strictly — "first path found wins" is then
   deterministic, and the tests rely on it.
6. **Kahn's algorithm for `topo`.** Compute in-degrees, keep the zero-in-degree nodes in a heap (or a
   sorted list), pop the alphabetically smallest, decrement its neighbours. If the output is shorter
   than the node count, the remainder is in a cycle: report the first node with a non-zero in-degree.

## Fixtures

| File | Contents |
|---|---|
| `fixtures/services.txt` | the latency graph above plus a disconnected component |
| `fixtures/shortcut.txt` | a graph where the cheapest path has more hops than a direct edge |
| `fixtures/dag.txt` | a build-dependency DAG with several valid orders |
| `fixtures/cyclic.txt` | the same DAG with one back edge, for the cycle error |
| `fixtures/big.txt` | 5,000 nodes, 20,000 edges, for the timing check |

## The professional detail

Two habits from this lab go straight into production. First, **ordering is part of the contract**: a
traversal that visits neighbours in hash order produces different output on different runs, and a
deploy plan that changes every time is not a plan. Second, **unreachable is a first-class answer**:
returning `null` with an empty path, rather than an empty path with a cost of zero, is the difference
between "no route" and "a route that costs nothing".
