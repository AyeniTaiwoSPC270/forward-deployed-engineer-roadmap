# Matrices, bitsets, and the algebra of graphs

> A graph is a matrix, matrix multiplication is path composition, and a bitset is a matrix row stored in a machine word. Three representations, one object.

You have met graphs as adjacency lists (FDE-130). This chapter adds the two representations that turn graph questions into arithmetic: the adjacency matrix, where multiplication composes paths, and the bitset, where a row of a boolean matrix is a single integer and set operations become single instructions. Both are what "vectorised" actually means.

## The adjacency matrix

For a graph on vertices `0 … n−1`, let `A[i][j] = 1` if there is an edge `i → j`, else 0. For a weighted graph, `A[i][j]` is the weight, with ∞ for no edge.

- `A` uses `n²` space. Fine for n ≤ a few thousand; hopeless for 10⁶.
- `A·A` has `(A²)[i][j] = Σ_k A[i][k]·A[k][j]`, which counts **walks of length 2** from i to j. In general, `(A^m)[i][j]` is the number of walks of length exactly m.
- Over the boolean semiring (replace `+` with `∨` and `·` with `∧`), `A^m` says **reachability in at most m steps**, and `A^{n−1}` is the transitive closure — because any simple path has at most n−1 edges.

That last fact is a theorem worth knowing: boolean matrix powers compute reachability, and the transitive closure is `A ∨ A² ∨ … ∨ A^{n−1}`. Warshall's algorithm is the same computation in `O(n³)` with a much better constant, and it is the DP version of this identity.

```python
def boolean_multiply(a, b, n):
    out = [[False] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            if a[i][k]:
                for j in range(n):
                    if b[k][j]:
                        out[i][j] = True
    return out
```

The loop order matters: skip early when `a[i][k]` is false, and the operation becomes fast on sparse matrices.

## Bitsets: a matrix row in one integer

A boolean row of 64 columns fits in a `uint64`. Python integers are arbitrary precision, so `1 << j` and bit operations give you rows of any width:

```python
adj = [0b1010, 0b0101]     # row i has bits for its neighbours
reach = 0b0011             # bitset of reached vertices

frontier = 1 << 0
seen = frontier
while frontier:
    nxt = 0
    while frontier:
        low = frontier & -frontier      # lowest set bit
        v = low.bit_length() - 1
        nxt |= adj[v]
        frontier ^= low
    frontier = nxt & ~seen
    seen |= frontier
```

Each row operation is one integer OR instead of a loop over neighbours, so BFS on 10⁵ vertices with dense rows runs tens of times faster than the list version. That is the entire trick behind bitset-based reachability and transitive closure in tools like `bitset` in C++ or `int` sets in Python.

Set operations on bitsets are also the fastest way to intersect large sets of ids: `a & b` on 10,000-bit integers is a handful of machine words, where `set(a) & set(b)` allocates and hashes. When you have millions of ids and repeated intersections, a bitset index (`roaring bitmap`) is the right structure.

## Matrix multiplication as a model

Beyond graphs, `C = A·B` with `C[i][j] = Σ_k A[i][k]·B[k][j]` is the model for any "combine via an intermediate" computation: joins (k is the join key), convolutions, Markov transitions, linear layers in a neural network. Recognising a join as a matrix product tells you that the cost is `n·m·k` in the worst case and that the join key's selectivity is what makes it cheap in practice.

The naive algorithm is `O(n³)`. Strassen gives `O(n^2.807)`, and the current best is around `O(n^2.37)` — none of which matters at n = 100. What matters is knowing that matrix multiplication is not "free" and that a query plan's join order is choosing the order of these products.

## Symmetry, eigenvalues, and the one fact you need

For an undirected graph, `A` is symmetric. Its eigenvalues are real, and the **spectral gap** (difference between the two largest) measures how well connected the graph is — the mathematical basis of PageRank and of "does this cluster have a bottleneck".

You do not need to compute eigenvalues. You need the vocabulary for two situations:

1. Someone says "the graph is well connected" — the eigenvalue gap is what that means, and a bottleneck is a small gap.
2. Someone proposes a spectral clustering — now you know it is eigendecomposition of a Laplacian, `O(n³)` for dense and iterative methods for sparse, and not a magic trick.

## Representing relations as matrices

A relation on a finite set is a boolean matrix: `R[i][j] = 1` iff `i R j`. The properties from chapter 5 become matrix statements:

| Property | Matrix condition |
|---|---|
| reflexive | diagonal all 1 |
| symmetric | `R = Rᵀ` |
| antisymmetric | `R ∧ Rᵀ` ⊆ diagonal |
| transitive | `R·R ⊆ R` (boolean) |

That is a compact way to test properties, and it is how a database can check a relation with a join: `SELECT` pairs in `R·R` that are not in `R` — if the result is empty, the relation is transitive. The maths and the SQL are the same statement, and knowing the matrix form is what lets you move between them.

:::practice "Rows, bits and reachability"
1. Write the adjacency matrix for a 4-cycle and compute `A²` by hand. Which entries are non-zero, and what do they mean?
2. Implement bitset BFS for a graph of 1,000 vertices (random edges) and compare its time with the adjacency-list BFS. Where does the speedup come from?
3. Prove that `A^{n−1}` (boolean) equals the transitive closure for a graph on n vertices.
4. Express "the relation is transitive" as a SQL query over a pairs table, using a self-join.
5. Given two sets of 100,000 ids, compare `len(set(a) & set(b))` with a bitset representation. When does the bitset use less memory?
:::

The matrix view is not academic decoration. It is the reason a graph database can answer "is there a path" with an index, the reason a join planner's cost model is a matrix product, and the reason a bitset index makes an intersection of a million ids take microseconds.

:::resources
WATCH | Matrices, bitsets, and the algebra of graphs — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+matrices+bitsets+algebra+graphs | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
