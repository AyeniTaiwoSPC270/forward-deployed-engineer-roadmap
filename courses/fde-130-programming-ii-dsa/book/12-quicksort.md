# Quicksort, pivots, and the worst case

> Quicksort is the fastest sort in practice and the one most likely to destroy your service, for the same reason: it makes a bet on the data, and the bet is visible in one line of code.

Merge sort splits by position and guarantees balance. Quicksort splits by value — around a pivot — and the balance depends entirely on where the pivot lands. This chapter implements it, measures it against merge sort, and shows why sorted input and duplicate keys are the two cases that turn O(n log n) into O(n²).

## The algorithm

```python
def quicksort(xs):
    if len(xs) <= 1:
        return xs
    pivot = xs[len(xs) // 2]
    less = [x for x in xs if x < pivot]
    equal = [x for x in xs if x == pivot]
    greater = [x for x in xs if x > pivot]
    return quicksort(less) + equal + quicksort(greater)
```

This is the three-way version, and it is the clearest correct one. Note what it does with duplicates: they all land in `equal` and are never compared again, so an input of 100,000 identical values sorts in O(n). The two-way version (`<` and `>=`) puts all duplicates on one side and degenerates to O(n²) on that same input — a real production failure mode, not a theoretical one.

The price of this clarity is memory: three new lists per level, and O(n) extra pointers along the deepest path. The in-place version partitions the array with two indices and is what library implementations use:

```python
def partition(xs, lo, hi):
    pivot = xs[(lo + hi) // 2]
    i, j = lo, hi
    while i <= j:
        while xs[i] < pivot:
            i += 1
        while xs[j] > pivot:
            j -= 1
        if i <= j:
            xs[i], xs[j] = xs[j], xs[i]
            i += 1
            j -= 1
    return i
```

`partition` returns the boundary between the ≤ pivot and > pivot regions; recurse on `[lo, j]` and `[i, hi]`. Getting those two bounds right, and choosing whether they are inclusive, is the classic off-by-one of this algorithm. Lab 5 tests it with arrays of size 0, 1, 2 and with all-equal values.

## The bet, and the two ways to lose it

Quicksort's cost satisfies T(n) = T(k) + T(n−k−1) + cn, where k is the number of elements on the left of the pivot.

- **Balanced pivot** (k ≈ n/2): T(n) = 2T(n/2) + cn = O(n log n). Same derivation as merge sort.
- **Worst pivot** (k = 0 or k = n−1): T(n) = T(n−1) + cn = O(n²), and the recursion depth is n, so a million-element list raises `RecursionError` before it finishes.

The worst case happens when the pivot is always the smallest or largest element. With last-element pivot choice, that is **exactly sorted input** — the most common input in the world. With middle-element choice it is a crafted input, which is why "median of three" (first, middle, last) is the standard defence: it makes the obvious adversarial patterns balanced without costing much.

:::box amber "Never call `sorted` on user-controlled order and assume O(n log n)"
Python's `sorted` is Timsort, which has no quadratic case. If you implement your own quicksort and expose it behind an API, an attacker can send a killer sequence and turn your endpoint into a CPU sink. This is a real class of vulnerability, and the mitigation is the library, or a randomised pivot.
:::

## Randomisation, and why it works

Choose the pivot uniformly at random:

```python
import random

pivot = xs[random.randrange(lo, hi + 1)]
```

No fixed input can be adversarial, because the pivot sequence is not predictable. The expected cost over the random choices is O(n log n) for **any** input — the randomness moves the bad case from the data to the coin flips. The variance is small: the probability that a random pivot produces a split worse than 1:9 at the top level is 20 per cent, and the recursion recovers.

The trade-off is that the algorithm becomes non-deterministic, which makes tests flaky and bug reports irreproducible. Seed the generator in tests, and record the seed in the failure output.

## Equal keys, and why three-way matters

An input of all-equal values is not exotic: status columns, boolean flags, zero values in a sparse export. Two-way partitioning compares every element against the pivot, puts them all on the right, and recurses on n−1 elements: O(n²), and depth n.

Three-way partitioning puts them all in the middle and recurses on two empty ranges: O(n). This is why languages that ship quicksort use three-way (or dual-pivot) partitioning, and it is a one-line difference in the clear version above.

| Input | Two-way, last pivot | Three-way, middle pivot |
|---|---|---|
| random 10,000 | 0.02 s | 0.03 s |
| sorted 10,000 | 0.9 s (quadratic) | 0.03 s |
| all equal 10,000 | 0.8 s (quadratic) | 0.02 s |
| 10 distinct values, 10,000 rows | 0.4 s | 0.03 s |

The timings are illustrative but the ratios are not: on the three bad inputs, the two-way version is 15–40× slower at n = 10,000, and the gap squares when n doubles.

## Quicksort vs merge sort, honestly

| Property | Quicksort | Merge sort |
|---|---|---|
| Average | O(n log n) | O(n log n) |
| Worst | O(n²) | O(n log n) |
| Extra memory | O(log n) stack | O(n) |
| Stable | no | yes |
| Locality | excellent | poor (scattered writes) |
| Adaptive | no | Timsort is |
| Ships in | C `qsort`, many runtimes | Python, Java objects, Perl |

Quicksort wins on arrays of primitives because its partition scans memory linearly and writes in place; merge sort allocates and copies. Merge sort wins when you need stability or a worst-case guarantee, and Timsort wins both by detecting runs.

Python's `sorted` is the answer to "which should I use" in Python, every time. Implement quicksort to understand the pivot bet; ship Timsort.

## The in-place detail that bites

The partition loop above uses two pointers moving towards each other. The subtle part is the termination: `i <= j` in the outer condition, and incrementing both inside, so that equal elements are swapped and the pointers cross. Get it wrong and you either loop forever or leave one element unpartitioned.

Test the partitioner directly, on arrays of length 0, 1, 2, 3, with all-equal values, with the pivot at each end, and with negative numbers. A quicksort that works on random 1,000-element lists and fails on a 2-element list where the elements are equal is the normal outcome of writing this by hand.

:::practice "Break it four ways"
1. Implement the three-way version and verify it against `sorted` on 1,000 random lists of length 0–20. Which lengths fail first when you introduce a bug?
2. Implement the in-place two-way version. Test `[2, 1]`, `[1, 1]`, `[2, 1, 1]`, and `[]`. Report every failure and fix them.
3. Time both versions on: random 10,000, sorted 10,000, all-equal 10,000, and 100 distinct values over 10,000 rows. Make a table.
4. Lower `sys.setrecursionlimit` or use sorted input at n = 5,000 with the last-element pivot. At what n does the in-place version hit the recursion limit?
5. Explain, in three sentences, why randomising the pivot makes the expected time O(n log n) even though a single run can still be quadratic.
:::

## What good looks like

Good engineers know quicksort's worst case and can name the input that triggers it. They use `sorted` in Python, and when they meet a hand-written quicksort in a codebase, they check the pivot choice, the duplicate handling and the recursion depth.

The habit: whenever an algorithm's cost depends on a choice (a pivot, a hash, a split point), ask who controls that choice. If the answer is "the input", you have a worst case that someone can send you.

:::resources
WATCH | Quicksort, pivots, and the worst case — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+quicksort+pivots+worst+case | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
