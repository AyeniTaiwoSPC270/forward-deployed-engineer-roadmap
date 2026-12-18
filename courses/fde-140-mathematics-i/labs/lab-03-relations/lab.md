# Lab 3 — Relations: is it the same, and what comes first?

**5 hours · 28 hidden tests · pass 70**

## Goal

Build `relations.py`, a tool that takes a finite set and a list of ordered pairs and answers the three questions a data model asks: **which properties does this relation have**, **what are its equivalence classes**, and **what order is consistent with it**?

The lab is a union–find implementation (classes), a closure computation, a Warshall-style relaxation, and Kahn's algorithm — all on data shaped like the permissions, dependencies and duplicate records you will meet in client work.

## Required interface

```
python relations.py <op> <input.json>
```

Input: `{"elements": ["a","b","c"], "pairs": [["a","b"],["b","c"]]}`. Elements are scalars, unique. Every pair member must be one of the elements. Pairs are directed; a self-pair is how reflexivity is recorded.

| `op` | Output |
|---|---|
| `classify` | `{"reflexive":bool,"symmetric":bool,"antisymmetric":bool,"transitive":bool,"equivalence":bool,"partial_order":bool}` |
| `classes` | `{"classes":[["a","b"],["c"]]}` — sorted, each class sorted; **requires an equivalence relation** |
| `closure` | `{"reflexive":[…],"symmetric":[…],"transitive":[…],"cardinality":n}` — three pair lists, sorted |
| `toposort` | `{"order":["a","b","c"]}` — alphabetical among ready nodes |

Pair lists are `[[a, b], …]` sorted by the left element, then the right. `classify` is honest about all four properties even when the relation is neither an equivalence relation nor a partial order.

`classes` exits **71** when the relation is not reflexive, symmetric and transitive, with the message containing `equivalence`. Merging records by a relation that is not transitive is how duplicates survive, so the tool refuses rather than guesses.

`toposort` exits **72** when there is a cycle, and the message must name the elements still holding in-degree — `error: cycle among: a, b`. Naming the cycle is the difference between a bug report and a puzzle.

## Rules

- Standard library only.
- `closure.transitive` includes self-pairs **only if they are reachable** (a cycle through a node gives it a self-pair; a DAG does not). The `reflexive` closure adds all self-pairs unconditionally.
- `toposort` ignores self-pairs — a self-loop would otherwise make every ordering a cycle, which is not what the data means.
- Exit codes: `0` ok, `64` usage, `65` bad input, `70` unknown op, `71` not an equivalence relation, `72` cycle.
- stdout carries one JSON object; all error text goes to stderr.

## Errors

| Condition | Exit |
|---|---|
| missing args | 64 |
| bad JSON, missing key, non-list, pair of wrong length, member outside `elements`, duplicate elements | 65 |
| unknown `op` | 70 |
| `classes` on a non-equivalence relation | 71 |
| `toposort` on a cyclic relation | 72 |

## Acceptance criteria

1. All four properties are correct independently, including the difference between symmetric and antisymmetric.
2. `equivalence` = reflexive ∧ symmetric ∧ transitive; `partial_order` = reflexive ∧ antisymmetric ∧ transitive.
3. Classes partition the set: every element in exactly one class, order-independent.
4. Closures are minimal: adding the self-pairs, the reverse pairs, or exactly the reachable pairs — nothing more.
5. Topological order respects every edge, and the failure names the stuck nodes.
6. Exit codes exact; stdout empty on failure.

## How it is marked

| Criterion | Marks |
|---|---|
| classification, including the cycle and transitive-failure cases (7 tests) | 25 |
| equivalence classes, partition, order independence, refusal (4 tests) | 20 |
| three closures, minimality, cardinality (6 tests) | 25 |
| topological order, determinism, cycle report (5 tests) | 20 |
| errors and exit codes (6 tests) | 10 |

## Hint ladder

1. **Properties are four loops.** Reflexive: every `(x, x)` present. Symmetric: `(b,a)` for every `(a,b)`. Antisymmetric: any `(a,b)` and `(b,a)` must have `a == b`. Transitive: for every `(a,b)` and `(b,c)`, `(a,c)` must be present. Write them separately; a combined loop gets the quantifiers wrong.
2. **Union–find.** Parent map, `find` with path compression, `union` by joining roots. Then group elements by root and sort.
3. **Transitive closure.** Repeat until no change: for each `(a,b)` in reach and `(b,c)` in reach, add `(a,c)`. That is the Warshall relaxation and it terminates because the reach set only grows.
4. **Kahn.** Compute in-degree over edges with `a != b`, seed a sorted ready list, pop the smallest, decrement neighbours, append newly-ready nodes and re-sort. If the output is shorter than `elements`, the remainder has in-degree > 0 — that is your cycle.
5. **Sorting.** Shared `sort_key` on `(type name, value)`, and a separate key for pairs. Mixed ints and strings are legal input; keep them apart.
6. **Cardinality.** For the closure it is `len(transitive)`, not the number of input pairs. The tests check 9 for a 3-cycle and 6 for a 3-chain with self-pairs.

## Fixtures

```
fixtures/equivalence.json   {a,b} and {c,d} classes, e alone
fixtures/order.json         a ≤ b ≤ c with the transitive a ≤ c
fixtures/not_reflexive.json symmetric but no self-pairs
fixtures/chain.json         a → b → c with self-pairs
fixtures/dag.json           a → b, a → c, b → d, c → d
fixtures/cycle.json         a ⇄ b
```

## Professional detail

De-duplication and migration ordering are the same lab with different nouns. A de-duplication pipeline that merges pairs without taking the transitive closure leaves duplicates behind — the equivalence classes are the merge groups, and union–find computes them regardless of input order. A migration plan is a linear extension of a partial order, and a cycle is not a bug in the algorithm but a fact about the data that has to be reported with names.

Notice the two refusals: `classes` will not run on a relation that is not an equivalence relation, and `toposort` will not invent an order for a cycle. Refusing with a precise reason is more useful than returning something plausible.
