# Relations, equivalence and order

> Two questions decide most data models: which records are "the same", and which records must come before others. Those are an equivalence relation and a partial order, and both have exact definitions.

A relation on a set is a rule that pairs elements. In code, a relation is a table of pairs: `(user_id, role_id)` for membership, `(module_id, prerequisite_id)` for dependencies, `(a, b)` for "a and b are duplicates". The mathematics of relations gives you names for the properties those tables happen to have, and the names tell you which algorithm is valid on them.

## The properties

A relation R on set S is:

- **reflexive** if `a R a` for every a: everything is related to itself.
- **symmetric** if `a R b` implies `b R a`.
- **antisymmetric** if `a R b` and `b R a` implies `a = b` — the only mutual pairs are self-pairs.
- **transitive** if `a R b` and `b R c` imply `a R c`.

Each is a one-line check on a pair table, which is what lab 3 asks you to implement. `is_reflexive` on a 10,000-row table is a loop; the interesting part is that the table may be a *graph* — an adjacency dict — and the properties become traversal questions.

## Equivalence: the mathematics of "same"

A relation that is reflexive, symmetric and transitive is an **equivalence relation**. It partitions the set into **equivalence classes**, where every element is related to exactly the members of its own class and nothing else.

Examples you have already implemented:

- equality: each element its own class;
- "same email, case-folded" for de-duplicating contacts;
- "same account" when three source systems use different ids and a mapping table;
- "same colour" on painted parts.

The partition is the useful object. Given pair data, **union–find** builds it in near-linear time:

```python
class DSU:
    def __init__(self, items):
        self.parent = {x: x for x in items}

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:      # path compression
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra
```

After unioning every duplicate pair, `find` gives the canonical id — which is why the merge step of a de-duplication pipeline is `group_by(dsu.find)` and not a pairwise comparison. It is also why the result does not depend on the order the pairs arrive: equivalence classes are a property of the relation, and union–find recovers them regardless of order.

:::box "Why de-duplication is an equivalence problem"
"We think these two are the same customer" is transitive whether you want it to be or not: if A is the same as B and B the same as C, then A, B and C are one class. A pipeline that merges pairwise without taking the transitive closure produces two records for the same person, and the customer sees the duplicate in a statement.
:::

## Partial orders: the mathematics of "before"

A relation that is reflexive, antisymmetric and transitive is a **partial order**. "Partial" is the important word: two elements may be incomparable, and that is not a defect — it is extra freedom.

- `≤` on numbers: total, every pair comparable.
- Subset on a power set: partial — `{1}` and `{2}` are incomparable.
- "A depends on B" on build targets: partial, and cycles are forbidden.
- "A is at least as senior as B" on roles: partial, if two roles are incomparable.

A partial order is exactly a DAG when you read `a R b` as an edge, plus the reflexive self-loops you ignore. The **topological sort** you wrote in FDE-130 lab 7 is the algorithm for producing a linear order consistent with a partial order — a schedule. When someone says "these migrations have to run in some order", the object they are describing is a partial order and the artefact they want is a linear extension of it.

The failure mode is a cycle: `a → b → c → a` is not antisymmetric, so it is not an order, and there is no schedule. Detecting it is a DFS with colours, and the error message should name the cycle, not just say "cycle detected".

## Closures

Sometimes a relation is nearly transitive and you want the rest. The **transitive closure** of R is the smallest transitive relation containing R: all pairs connected by a path.

```python
def transitive_closure(edges, nodes):
    reach = {n: set() for n in nodes}
    for a, b in edges:
        reach[a].add(b)
    changed = True
    while changed:                       # Floyd–Warshall style relaxation
        changed = False
        for a in nodes:
            for b in list(reach[a]):
                new = reach[b] - reach[a]
                if new:
                    reach[a] |= new
                    changed = True
    return reach
```

That is O(n³) in the worst case; the practical alternatives are BFS from each node (O(V·(V+E))) or repeated union–find when the relation is an equivalence. What matters is the concept: "can role A eventually reach resource B" is a reachability question, and access-control reviews are full of them.

The **reflexive** and **symmetric** closures are cheaper: add `(x, x)` for every x, and for each `(a, b)` add `(b, a)`. A symmetric closure of a DAG creates 2-cycles and destroys the order — a good reason to be explicit about direction in a permission table.

## Relations in the data model

When you design a table with a self-reference, you are choosing a relation:

| Self-reference | Properties | What it means | Algorithm |
|---|---|---|---|
| `duplicate_of` | equivalence | merge records | union–find |
| `depends_on` | partial order | schedule work | topological sort |
| `reports_to` | partial order (tree) | org hierarchy | DFS, LCA |
| `can_see` | arbitrary | permission check | reachability / index |

The design question is always which properties you are relying on, and whether the data actually satisfies them. A `reports_to` cycle is a data-entry bug that makes the org chart infinite; a `depends_on` cycle makes the deploy hang. Both are the same theorem: antisymmetry is a constraint on the data, and nothing enforces it unless you check.

:::practice "Same, before, and neither"
1. Implement `is_reflexive`, `is_symmetric`, `is_antisymmetric`, `is_transitive` on a set of pairs, and classify four relations: `{(1,1),(2,2)}`, `{(1,2),(2,1)}`, `{(1,2),(2,3),(1,3)}` plus self-pairs, and `{(1,2),(3,3)}`.
2. Use union–find to merge the pairs `(a,b), (c,d), (b,c), (e,f)` and list the classes. Then shuffle the input order and confirm the classes are identical.
3. Take a real dependency list (pip packages, docker build stages, your own modules) and topologically sort it. Find a cycle or argue there is none.
4. Prove that the equivalence classes of a relation partition the set: every element is in exactly one class. Which of the three properties is used in each half of the proof?
5. A permissions table stores `(role, resource, allow)`. Is `can_see` a relation with any of the four properties? What breaks if you assume transitivity?
:::

The two questions at the top of the chapter are worth asking out loud in any data-model review. If nobody can answer "which records are the same", the de-duplication will be wrong; if nobody can answer "what must come before what", the migration order is luck.

:::resources
WATCH | Relations, equivalence and order — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+relations+equivalence+order | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
