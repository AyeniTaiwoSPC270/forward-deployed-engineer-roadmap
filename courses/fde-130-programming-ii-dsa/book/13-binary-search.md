# Binary search, and the invariant that makes it work

> Binary search is ten lines long, and most implementations of it are wrong. The ones that are right are right because the author wrote down one sentence before typing.

The idea is a children's game: guess the middle, and half the possibilities disappear. The implementation is where people lose a day to `lo < hi` versus `lo <= hi` and `mid` versus `mid + 1`. This chapter gives you the invariant method, applies it to four variants, and then shows the standard library function you should use instead.

## The precondition, stated first

Binary search requires a **sorted** sequence and a **total order** on the elements. Everything else — the complexity, the correctness — is conditional on that. On an unsorted list the answer is not "slightly wrong"; it is arbitrary, and no test with random unsorted data will reliably catch it because sometimes the midpoint happens to match.

Sorted means non-decreasing: duplicates are allowed. That is what makes the variants in this chapter interesting.

## The invariant method

Write down what is true before and after every iteration, in terms of two indices:

> All elements before `lo` are strictly less than the target. All elements at or after `hi` are greater than or equal to the target.

Then the loop is: while `lo < hi`, take `mid = (lo + hi) // 2`, and decide which half `mid` belongs to. The invariant tells you exactly which assignment restores it:

```python
def lower_bound(xs, target):
    """First index i such that xs[i] >= target, or len(xs)."""
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1      # mid is before the boundary
        else:
            hi = mid          # mid is at or after it
    return lo
```

Three things to notice:

- `hi` starts at `len(xs)`, not `len(xs) - 1`, because the answer may be "past the end". The range is half-open: `[lo, hi)`.
- `mid + 1` on the left, `mid` on the right. Asymmetric on purpose: the left search excludes `mid`, the right includes it, so the range always shrinks.
- The loop ends when `lo == hi`, and that value is the answer by the invariant. No post-processing.

This is the only binary search you need to memorise, because every other variant is a small change to the comparison.

## Four variants from one template

| Want | Comparison | Start | Result |
|---|---|---|---|
| first index with `xs[i] >= t` | `xs[mid] < t` | `[0, n)` | `lo` |
| first index with `xs[i] > t` | `xs[mid] <= t` | `[0, n)` | `lo` |
| last index with `xs[i] < t` | `xs[mid] < t` | `[0, n)` | `lo - 1` |
| exact membership | `xs[mid] < t` then check | `[0, n)` | `lo < n and xs[lo] == t` |

Membership, done properly:

```python
def contains(xs, target):
    i = lower_bound(xs, target)
    return i < len(xs) and xs[i] == target
```

That is the honest form: binary search finds a *boundary*, and membership is a boundary plus one comparison. Implementations that return `True` from inside the loop are the ones that get duplicates and missing values wrong.

## The bisect module

Python has this, in C, in `bisect`:

```python
import bisect

xs = [1, 3, 3, 5, 7]
bisect.bisect_left(xs, 3)    # 1  — first index >= 3
bisect.bisect_right(xs, 3)   # 3  — first index > 3
bisect.bisect(xs, 4)         # 3  — alias for bisect_right
bisect.insort_left(xs, 4)    # inserts, keeping xs sorted (O(n) shift)
```

`bisect_left` and `bisect_right` are exactly the first two rows of the table. The difference between them is the count of duplicates: `right - left` is how many times the target occurs, found in O(log n).

`insort` is the interesting one for real work: it finds the position in O(log n) and then shifts the list, which is O(n). For a list of 10,000 sorted ids that is fine; for a million it is not, and the right answer is a heap, a balanced tree, or a database.

## Searching a rotated array, and other puzzles

The interview classic: a sorted array has been rotated, find the target in O(log n). The method is the invariant, not a new algorithm: at every step, one of the two halves is sorted; check whether the target lies inside the sorted half, and move accordingly.

```python
def search_rotated(xs, target):
    lo, hi = 0, len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[lo] <= xs[mid]:              # left half sorted
            if xs[lo] <= target < xs[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                               # right half sorted
            if xs[mid] < target <= xs[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```

Note that this one uses the inclusive `lo <= hi` form and returns from inside the loop, because it searches for one exact position rather than a boundary. Both forms are correct *if the invariant matches the loop condition*. Mixing them is where the bugs come from.

## Binary search on the answer

The most useful form is not searching an array at all. It is searching a **monotone predicate**: a function that is false, false, ..., false, true, true, ..., true, and you want the first true.

Example: a service can process at most X requests per second before p99 exceeds 500 ms. Latency is monotone in load, so binary search over the request rate finds the capacity in twenty measurements instead of a linear sweep. Same for: the smallest container size that holds these items, the minimum number of workers that clears the queue, the earliest timestamp at which a cumulative sum exceeds a budget.

```python
def first_true(lo, hi, predicate):
    """Smallest x in [lo, hi] with predicate(x) true; hi+1 if none."""
    while lo < hi:
        mid = (lo + hi) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

That is `lower_bound` with the array comparison replaced by a function call. If you understand one, you understand both, and this version solves problems that have no array at all.

:::box green "The three questions before you write it"
1. Is the sequence sorted, or is the predicate monotone? If not, binary search is invalid.
2. Is the range half-open `[lo, hi)` or closed `[lo, hi]`? Pick one and write it in a comment.
3. Does the answer possibly lie past the end? If so, `hi = n` and the result needs a bounds check.
:::

## Why mid = (lo + hi) // 2 is safe in Python

In C and Java, `(lo + hi) / 2` overflows for large indices, which was a famous bug in `java.util.Arrays.binarySearch` for nine years. Python integers are arbitrary precision, so it cannot overflow here. `mid = lo + (hi - lo) // 2` is still the portable form, and it is worth writing when you port code to another language.

The other classic: an infinite loop from `lo = mid` with `hi = mid` when the range has length 1. The `mid + 1` on one side is what guarantees progress. Every binary search bug is either a wrong invariant or a range that does not shrink; there are no other kinds.

:::practice "Four searches, one template"
1. Implement `lower_bound`, `upper_bound`, `count(xs, t)` and `contains(xs, t)` and test all four against `bisect` on 1,000 random sorted lists with duplicates.
2. Prove to yourself that the loop terminates: what is `hi - lo` before and after each branch?
3. `first_true(1, 10**6, lambda x: x*x >= 500_000)` — what does it return, and why is the answer not 707?
4. A rotated array `[6, 7, 9, 1, 3, 5]`: trace `search_rotated` for target 3, writing `lo`, `hi`, `mid` at each step.
5. You have 1,000 sorted CSV files, each with a timestamped first and last row. Describe how to find which file contains a given timestamp in O(log n) file reads.
:::

## What good looks like

Good code uses `bisect` rather than a hand-written loop, and when it does write the loop, it writes the invariant as a comment and tests the empty list, the single element, the value below all, the value above all, and duplicates.

The habit: binary search is not "look in the middle". It is "maintain a boundary". Say which boundary, in one sentence, and the ten lines write themselves.

:::resources
WATCH | Binary search, and the invariant that makes it work — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+binary+search+invariant+makes+work | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
