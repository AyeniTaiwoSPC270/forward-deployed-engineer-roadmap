# Divide and conquer: merge sort

> Split the problem in half, sort each half, merge the two sorted halves. Three lines of description, and the first algorithm in this book whose cost you can prove without counting individual steps.

Merge sort is the reference O(n log n) sort: predictable, stable, and the basis of Python's own `sorted`. This chapter derives its cost from the recursion tree, implements it, measures the extra memory, and then opens up Timsort — which is merge sort with two industrial-strength improvements.

## The algorithm

```python
def merge_sort(xs):
    if len(xs) <= 1:
        return xs
    mid = len(xs) // 2
    left = merge_sort(xs[:mid])
    right = merge_sort(xs[mid:])
    return merge(left, right)


def merge(a, b):
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:        # <= keeps it stable
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out
```

The `<=` is not cosmetic: on a tie, take from the left half, so equal elements keep their original relative order. Change it to `<` and the sort becomes unstable — the output is still sorted, so no test that only checks ordering will catch it. That is why stability needs a test with a decorated key, not a test with plain numbers.

## The recursion tree, and why it is n log n

Write T(n) for the cost on n elements. Splitting is O(1); merging two halves of total size n is O(n). So

```text
T(n) = 2·T(n/2) + c·n
```

Unroll it: at the top level one merge of size n costs cn. The next level has two merges of size n/2, costing cn total. Every level costs cn, and there are log₂ n levels before the pieces are size 1. Total: cn log₂ n, i.e. **O(n log n)** time.

That is the master theorem in one paragraph, and it is worth being able to draw:

```text
                [8 items]                cost n
        [4]                [4]           cost n
    [2]     [2]        [2]     [2]       cost n
  [1] [1] [1] [1]    [1] [1] [1] [1]     cost n
                                          ------
                                    n · log n
```

The recursion depth is log₂ n, so the stack is O(log n) frames — safe even for a million elements. The `out` list at each level is O(n) at the top and O(n) across each level, but only one level's lists are live at a time on the way up... except that the slices at every level are live until their merge completes, so peak memory is about 2n pointers plus the call stack. That is the price: merge sort is not in-place.

## Deriving the merge, and the three bugs

The merge is where implementations break, in three predictable ways:

1. **Forgetting the tail.** When one side runs out, the rest of the other side must be appended. Omit it and the output is short — no exception, just missing rows.
2. **Using `<` instead of `<=`.** Unstable, undetectable by ordering tests.
3. **Comparing the wrong index.** `a[i] <= a[j]` instead of `a[i] <= b[j]` happens, produces a plausible wrong order, and is caught by exactly one test: unequal halves where the boundary matters.

A test that catches all three compares the output to `sorted(xs)` **and** checks stability with a key:

```python
rows = [("a", 2), ("b", 1), ("c", 2)]
result = merge_sort(rows)     # by value only, in this simple version
assert [r[0] for r in result if r[1] == 2] == ["a", "c"]
```

That assertion is the one that fails when `<` replaces `<=`.

## Bottom-up, without recursion

Merge sort has an iterative form that merges runs of width 1, then 2, then 4, and so on:

```python
def merge_sort_bottom_up(xs):
    width = 1
    while width < len(xs):
        merged = []
        for start in range(0, len(xs), 2 * width):
            merged.extend(merge(xs[start:start + width],
                                xs[start + width:start + 2 * width]))
        xs = merged
        width *= 2
    return xs
```

Same complexity, no recursion limit, and the loop structure makes the "runs of width w" idea explicit. It is also how external merge sort works — sorting 50 GB on a 4 GB laptop by writing sorted runs to disk and merging them k-way with `heapq.merge` (chapter 9).

## Timsort: what Python actually runs

CPython's `sorted` is Timsort, designed by Tim Peters in 2002. It is merge sort with two observations about real data:

**Real data has runs.** Timsort scans for ascending runs (and strictly descending ones, which it reverses) and uses them as the initial pieces. Random data gives runs of length 2–3; a log file in timestamp order gives one run of n, and the sort is O(n).

**Merging must be balanced.** Naively merging runs left to right can make the merge tree as deep as n/2. Timsort maintains an invariant on the stack of run lengths (roughly, each run is longer than the sum of the next two) so the merge tree stays balanced, giving O(n log n) worst case.

It also uses **galloping**: when one run is consistently smaller, binary search finds how many elements to take at once, instead of comparing one at a time. That is why Timsort beats a textbook merge sort on partially ordered data by a large factor.

| Property | Merge sort | Timsort |
|---|---|---|
| Worst case | O(n log n) | O(n log n) |
| Best case | O(n log n) | O(n) |
| Stable | yes | yes |
| Extra memory | O(n) | O(n) worst |
| Detects runs | no | yes |

The lesson is not "implement Timsort". It is that the best algorithm for real data is usually the textbook algorithm plus two facts about the distribution — and that you should default to `sorted` for the same reason you default to `dict`: it is the version with the facts built in.

:::box amber "`sorted` is not a swap-in for a database"
Sorting a million rows in Python is fine. Sorting a hundred million is not, because the list plus the merge buffer is several gigabytes of objects. At that size the right answer is `ORDER BY` in the database, or a chunked external sort. Complexity says O(n log n); memory says "not on this laptop".
:::

:::practice "Merge by hand and by machine"
1. Merge `[1, 4, 7, 9]` and `[2, 3, 8]` on paper, writing the comparison at each step. How many comparisons?
2. Trace `merge_sort([5, 2, 8, 1, 9, 3])` and draw the recursion tree. Mark each merge call with its two inputs and output.
3. Implement `merge_sort` with a `key` parameter (decorate–sort–undecorate: sort `(key(x), i, x)` tuples by the first two fields, then strip). Why does the index in the middle field make it stable?
4. Time `sorted` vs your merge sort at 10,000 and 100,000 random ints. Give the ratio and explain it in terms of C loops and function calls.
5. Sort 1,000,000 rows where the first 999,000 are already in order. Compare the time of `sorted` with your merge sort. Which one notices, and why?
:::

## What good looks like

Good code calls `sorted` and does not reimplement it. When it does need a merge — k sorted streams, an external sort, a merge step inside a larger algorithm — it gets the tail append and the `<=` right, and it tests stability with duplicate keys.

The habit: any time you divide a problem in half and combine the results in linear time, write down `T(n) = 2T(n/2) + cn` and unroll it once. That derivation is the whole of this chapter, and it will reappear in chapter 12 and again in chapter 14.

:::resources
WATCH | Divide and conquer: merge sort — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+divide+conquer+merge+sort | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
