# Union-find: the structure for "are these connected?"

> One data structure answers a question that looks like it needs a graph traversal, in almost constant time, with twenty lines of code. It is the best effort-to-payoff ratio in this book.

## The question

You have a set of items and a stream of statements: "A is connected to B". After each statement, answer: "are X and Y in the same group?"

Real versions of this: are two accounts the same person (shared email, shared card)? Are two servers on the same network segment? Does adding this edge create a cycle? Are these two pixels part of the same region? Which users are in the same cohort after a series of merges?

You could rebuild a graph and run BFS each time. That is O(V + E) per query, and with a million merges it is unusable. Union-find does each merge and each query in effectively O(1).

## The idea: a forest of parents

Each element points to a parent. A group is a tree, and the **root** — the element that points to itself — is the group's identity. Two elements are connected if they have the same root.

```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.count = n            # number of groups

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False          # already connected: this edge is a cycle
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)
```

That is the whole structure. Two optimisations make it fast, and both are in those lines.

## Optimisation one: union by rank

If you always attach one tree under the other arbitrarily, you can build a chain of length n, and `find` becomes O(n). Union by rank attaches the shorter tree under the taller one, so the depth grows logarithmically.

`rank` is an upper bound on height, incremented only when two trees of equal rank merge. Alternatives: union by size, which stores the number of elements and is equally good and slightly more intuitive.

## Optimisation two: path compression

Every `find` walks from an element to its root. Along the way, point each visited node directly at the root. The next `find` for those nodes is one step. The version above uses **path halving** — point each node at its grandparent — which gets most of the benefit in a loop without recursion.

```python
def find(self, x):
    if self.parent[x] != x:
        self.parent[x] = self.find(self.parent[x])
    return self.parent[x]
```

The recursive version is clearer and risks a recursion limit on a pathological chain; the iterative halving version is what production code uses.

## The complexity, honestly

With both optimisations, m operations on n elements cost O(m α(n)), where α is the inverse Ackermann function. α(n) is at most 4 for any n that fits in the universe. It is not quite constant, and for every practical purpose it is constant.

Without union by rank, path compression alone gives O(m log n) amortised. Without path compression, union by rank alone gives O(m log n). Both together give the inverse Ackermann bound, which is one of the most surprising results in the field: a structure this simple is essentially optimal.

## Kruskal's algorithm, in six lines

The classic use: minimum spanning tree. Sort edges by weight; add an edge if it connects two different groups; otherwise skip it, because it would create a cycle.

```python
def kruskal(n, edges):                 # edges: (weight, u, v)
    uf = UnionFind(n)
    total = 0
    chosen = []
    for w, u, v in sorted(edges):
        if uf.union(u, v):
            total += w
            chosen.append((u, v, w))
            if len(chosen) == n - 1:
                break
    return total, chosen
```

The `union` returning `False` **is** the cycle check. No DFS, no visited set, no recursion. Sorting dominates at O(E log E), and the union-find part is effectively linear.

## Other places it appears

**Connected components in an undirected graph.** Union every edge; count distinct roots. Faster than BFS when edges arrive as a stream.

**Detecting a cycle in an undirected graph.** If `union` returns `False`, the edge closes a cycle. This is the cheapest cycle check there is.

**Accounts and identity resolution.** Merge records that share an email, a phone or a card fingerprint; at the end, each group is one person. This is exactly the deduplication problem in customer data platforms, and it is why an FDE should know this structure.

**Image segmentation.** Union adjacent pixels of similar colour; components are regions.

**Percolation and network reliability.** Add links one at a time; ask when two nodes become connected. Union-find answers in near-constant time, which makes simulation feasible.

**Compilers.** Unifying type variables in Hindley–Milner inference is a union-find over type expressions with extra bookkeeping.

## What union-find cannot do

It supports **merges**, not splits. Once two groups are joined, you cannot separate them without rebuilding. If you need deletions, the standard answers are a different structure (a link-cut tree, or an Euler tour tree) or rebuilding periodically — offline dynamic connectivity, which is a much harder problem.

It also does not tell you the path between two elements, only whether one exists. If you need the route, you need a graph and a traversal.

Knowing the boundary is part of knowing the tool. Union-find is the right answer to "same group?" and the wrong answer to "how do I get there?".

## Why this is worth the twenty lines

Most engineers meet union-find once in an interview and never again, because they never recognise the problem in the wild. The recognition cue is precise: **a stream of merges, with connectivity queries interleaved, and no need for deletion or paths.** When you see that shape — duplicate records, network segments, clustering by similarity — the alternative is usually an O(n²) pairwise comparison or a repeated traversal, and both will fall over on real data.

:::practice "Build it, then use it"
1. Implement `UnionFind` with union by rank and path halving. Test `connected` before and after a union.
2. Prove the cycle detection: given the edges of a triangle, show the third `union` returns `False`.
3. Run Kruskal on a 10-node graph. Draw the tree and verify the total weight by hand.
4. Use union-find to group 10,000 synthetic records by shared email. Compare the time with an O(n²) pairwise comparison.
5. Remove path compression and construct a chain that makes `find` slow. Print the depth before and after.
6. Explain in two sentences why union-find cannot support splitting a group.
:::

:::resources
WATCH | Union-find: the structure for "are these connected?" — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+union+find+structure+these+connected | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can implement union-find from memory in under ten minutes.
- I know both optimisations and what each one buys.
- I recognise the "stream of merges, connectivity queries" shape in real problems.
:::
