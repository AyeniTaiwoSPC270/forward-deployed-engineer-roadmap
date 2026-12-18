# Sums and series: totalling a loop

> The cost of a loop is a sum. Most of the time you can evaluate it in one line, and then you know the answer without running anything.

A `for` loop is a sum; a nested loop is a double sum; a recursive call tree is a sum over levels. This chapter gives you the six sums that cover almost every cost analysis, the geometric series that explains amortised growth, and the logarithm identities you need to read a complexity claim.

## Sigma notation, briefly

`Σ_{i=1}^{n} f(i)` is `f(1) + f(2) + … + f(n)`. Sums are linear:

```
Σ (aᵢ + bᵢ) = Σ aᵢ + Σ bᵢ
Σ c·aᵢ = c·Σ aᵢ
Σ_{i=1}^{n} 1 = n
```

That linearity is what lets you count the body of a loop term by term: `Σ (3 comparisons + 2 assignments) = 3n + 2n`.

## The six sums

| Sum | Closed form | Where it appears |
|---|---|---|
| `Σ_{i=1}^{n} 1` | `n` | a single loop |
| `Σ_{i=1}^{n} i` | `n(n+1)/2` | nested loop with `j < i` |
| `Σ_{i=1}^{n} i²` | `n(n+1)(2n+1)/6` | triple nested loop |
| `Σ_{i=0}^{n} rⁱ` | `(r^{n+1} − 1)/(r − 1)` | doubling structures, trees |
| `Σ_{i=1}^{n} 1/i` | `Hₙ ≈ ln n + 0.577` | expected insertions, harmonic analysis |
| `Σ_{i=0}^{n} 2ⁱ` | `2^{n+1} − 1` | binary trees, subset enumeration |

Two of these account for most real analyses. The triangular sum `n(n+1)/2` is the cost of any `for i in range(n): for j in range(i)` loop — which is why "compare every pair" is quadratic with a constant of ½. The geometric sum with `r = 2` is why a doubling array costs `2n` copies in total: `n + n/2 + n/4 + … = 2n`.

## The geometric series, and amortisation

For `|r| < 1`, `Σ_{i=0}^{∞} rⁱ = 1/(1 − r)`. For `r = 1/2`, that is 2. For `r = 1/2` starting at `n`, `n + n/2 + n/4 + … = 2n`.

This is the whole amortised argument for a dynamic array: appends at sizes `1, 2, 4, …, n` copy `1 + 2 + 4 + … + n = 2n − 1` elements in total. Divide by n appends: 2 copies per append, constant. That is why "append is amortised O(1)" is a statement about a geometric series, not a hand-wave.

The same series explains why a binary tree with n leaves has fewer than 2n nodes, why a heap's internal levels cost less than its last, and why a 50%-growth array has a slightly larger constant (`3n` copies) but the same conclusion.

## Harmonic numbers, and the surprises

`Hₙ = 1 + 1/2 + 1/3 + … + 1/n ≈ ln n`. It grows, but extremely slowly: `H₁₀₀ ≈ 5.19`, `H₁,₀₀₀ ≈ 7.49`, `H₁₀⁶ ≈ 14.4`.

Where it appears:

- **Quicksort comparisons:** the expected number is about `2n ln n ≈ 1.39 n log₂ n`, which is why quicksort beats merge sort in practice despite the same asymptotics.
- **Hash table probing:** successful search under linear probing is about `½(1 + 1/(1−α))` probes, with the harmonic behaviour under chaining.
- **Coupon collector:** to see all n coupons takes about `n·Hₙ ≈ n ln n` draws — the reason "wait until every shard has been hit" takes longer than intuition.

The last one is worth internalising: collecting all 100 coupons takes about 519 draws, not 100. That is a 5× factor hiding behind a harmonic number, and it is the correct estimate for "how long until every customer has been migrated".

## Logarithms, and the identities you will use

`log_b n` is the exponent: `b^k = n`. Identities:

```
log(xy) = log x + log y
log(x/y) = log x − log y
log(x^k) = k log x
log_b n = log₂ n / log₂ b        (change of base)
log₂ n ≈ 3.32 · ln n
```

The base does not matter for complexity, because it changes the value by a constant — which is exactly why big-O ignores it. It matters when you compute: `log₂ 10⁶ ≈ 19.9`, `ln 10⁶ ≈ 13.8`, and a merge sort on a million elements does about 20 million comparisons, not 14 million.

`n log n` is the shape of every divide-and-conquer that does linear work per level. The number of levels is `log₂ n`; the work per level is n; multiply. That one sentence replaces a lot of memorisation.

## Sums over nested loops

```python
for i in range(n):
    for j in range(i):
        work()
```

The inner loop runs `i` times, so the total is `Σ i = n(n−1)/2`, about `n²/2` — quadratic, with a constant that matters at small n.

```python
i = 1
while i < n:
    for j in range(n):
        work()
    i *= 2
```

The outer loop runs `log₂ n` times, each doing n work: `n log n`. This is the pattern behind "for each level of the tree, process everything".

```python
for i in range(n):
    for j in range(i, n, 2):
```

The inner loop runs about `(n−i)/2` times: `Σ (n−i)/2 = n²/4`. Still quadratic, constant ¼. Counting the constant is worth it when you compare two quadratic approaches.

The general method: write the sum, substitute the closed form, keep the dominant term. If the sum has a variable bound, split into cases or bound it above by the full range — which is allowed, because big-O is an upper bound.

:::box green "Three sums to recognise instantly"
- `Σ i` → quadratic (pair loops).
- `Σ 2ⁱ` up to log n → linear (doubling structures): `2^{log n + 1} = 2n`.
- `Σ 1/i` up to n → `ln n` (harmonic): slow growth, coupon collector.
:::

:::practice "Evaluate before you optimise"
1. Compute `Σ_{i=1}^{100} i` and `Σ i²` by hand, then verify in Python.
2. `Σ_{i=0}^{20} 2ⁱ` — what is it, and how does it relate to the number of nodes in a complete binary tree of height 20?
3. Derive the total copying cost for an array that grows by 1.5× each time. Is it still Θ(n)?
4. Coupon collector: at 100 customers, how many draws to collect all, approximately? At 1,000?
5. A triple loop runs the innermost statement `Σ_{i<n} Σ_{j<i} j` times. Evaluate it and give the complexity.
:::

An evaluated sum is a prediction. It tells you what the loop will do at n = 10⁶ without waiting for the run, which is the only way to make a performance claim in a meeting.

:::resources
WATCH | Sums and series: totalling a loop — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+sums+series+totalling+loop | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
