# Counting operations, and saying it in big-O

> Big-O is not a measure of speed. It is a promise about how the work grows, and it is the only promise that survives a change of laptop.

Chapter 1 counted operations for one function. This chapter turns that into a notation you can use in a design review, a code comment and a customer conversation, and it spends most of its time on the parts people get wrong: what is dropped, what is not, and why "O(n log n)" beats "O(n²)" only sometimes.

## The notation, without the ceremony

Write f(n) for the number of operations a function performs on input of size n. We say f is **O(g)** if there exist constants c and n₀ such that f(n) ≤ c·g(n) for all n ≥ n₀. In words: beyond some point, g is an upper bound up to a constant factor.

That definition contains the two habits:

- **Drop constants.** 3n + 7 is O(n). The 3 is a property of this machine and this interpreter; the n is a property of the algorithm.
- **Drop lower-order terms.** n² + 100n + 50 is O(n²), because for large n the n² dominates. At n = 10 the 100n term is the bigger one, which is why small inputs behave unlike the asymptote.

There are two related symbols worth knowing. **Θ(g)** means the bound is tight, both upper and lower: the work is proportional to g. **Ω(g)** is a lower bound: the work is at least g. In practice engineers say "O" when they mean Θ, and that is fine as long as nobody is arguing about a factor of two at the boundary.

:::box amber "The constant is real"
An O(n) algorithm with a huge constant loses to an O(n log n) algorithm with a small one until n is large. Python's built-in `sorted` is written in C and will beat your O(n) Python loop over 100,000 items every time. Complexity tells you what happens when the input grows; it does not tell you what happens at the input you have.
:::

## The growth table you should be able to reproduce

| n | log₂ n | n | n log₂ n | n² | 2ⁿ |
|---:|---:|---:|---:|---:|---:|
| 10 | 3 | 10 | 33 | 100 | 1,024 |
| 100 | 7 | 100 | 664 | 10,000 | 1.3×10³⁰ |
| 1,000 | 10 | 1,000 | 9,966 | 1,000,000 | — |
| 100,000 | 17 | 100,000 | 1.7 million | 10¹⁰ | — |

At a billion operations per second, n² for n = 100,000 is ten seconds — and that is the *optimistic* estimate, because Python operations are not a nanosecond each. In CPython a simple loop iteration with a comparison costs on the order of 50–100 nanoseconds, so the same n² is more like ten minutes. This is the table that explains the ticket in chapter 1: 4×10⁹ comparisons at ~150 ns each is ten minutes, and that is exactly what the support team saw.

## Logarithms: halving is cheap

A logarithm is the answer to "how many times can I halve n before I reach 1?". For n = 1,000,000 that is 20. This is why binary search over a sorted list of a million rows costs twenty comparisons, and why a balanced tree of a million nodes is twenty levels deep.

Two consequences appear repeatedly:

- **log n is almost constant.** Fewer than 64 halvings take you past the number of atoms in a data centre. An O(log n) step is effectively free.
- **A loop that halves its range is O(log n); a loop that halves the *work* on each side of a divide-and-conquer is O(n log n).** Chapter 11 makes the second one precise.

The most common wrong answer in interviews and in code review is calling something O(n log n) because it "sorts inside a loop". If you sort n items and then do one more pass, the cost is O(n log n), not O(n² log n). Multiplying by the loop count only counts when the loop actually repeats the sort.

## Best, worst, average — and which one to quote

The same code can have three costs. Linear search for a value in a list:

- **Best:** the value is first — 1 comparison.
- **Worst:** the value is absent — n comparisons.
- **Average:** assuming each position is equally likely and the value is present — (n+1)/2.

Quote the worst case unless you have a reason not to, because the worst case is what a customer experiences when their data is unusual. "Average O(1)" for a hash table is the standard exception: the average is what you get, and chapter 7 shows exactly when the worst case bites.

There is a fourth kind of statement that matters more than any of these in practice.

## Amortised: paying a big bill rarely

Consider appending to a Python list. Most appends are cheap: put the item at the end and increase the length counter. Occasionally the array is full, and the list allocates a bigger block and copies everything. That copy costs O(n).

So is `append` O(n)? No. Across n appends, the total copying work is bounded by a constant times n, because the array grows geometrically — CPython multiplies the allocated size by about 1.125 each time it runs out. Divide the total by the number of appends and the cost per append is O(1) **amortised**.

The word matters. It does not mean "usually fast, occasionally a spike and we hope you do not notice". It means a sequence of m operations costs O(m) in total, so you may plan as if each one is constant. Chapter 3 shows the growth policy and the arithmetic.

:::box green "Say it like this"
"Membership in a set is O(1) average, O(n) worst case." "List append is O(1) amortised." "This loop is quadratic in the number of rows because of the linear scan inside it." Three sentences, no hand-waving, and each one tells the reader what to do next.
:::

## Space is a cost too

Every structure trades memory for time, and the trade is worth stating.

| Structure | Extra space | What it buys |
|---|---|---|
| `set` of n items | about 32–60 bytes per item plus table | O(1) membership |
| sorted copy of a list | n pointers | binary search, ordered output |
| hash map with chaining | table plus one node per entry | simple deletes, arbitrary load |
| adjacency list for a graph | 2·edges ints | traversal without scanning a matrix |
| memo dictionary | one entry per solved subproblem | turns 2ⁿ into n |

A program that runs out of memory on a 4 GB laptop has the same kind of bug as one that runs for nine minutes: it chose a shape that does not fit the constraint. The labs in this course run under a memory ceiling on purpose.

## The measured version

Counting gives you the shape; timing confirms it. The pattern to use in every lab:

```python
import time

def timed(fn, values):
    for n in values:
        start = time.perf_counter()
        fn(n)
        print(f"{n:>8}  {time.perf_counter() - start:8.4f}s")
```

Call it with `[1000, 2000, 4000, 8000]`. If each doubling doubles the time, you have linear growth and a slope near 1 on a log-log plot. If it quadruples, you have quadratic growth — and if you believed your code was linear, you have found the shape bug before the customer did.

The exam asks you to do this from a table of timings, without running anything: five rows, four ratios, name the complexity and the line responsible. Practise reading ratios until it is automatic.

:::practice "Name the cost"
For each function, give the tightest Θ bound in terms of n, and say what the input size is.

```python
def a(xs):
    total = 0
    for x in xs:
        for y in xs:
            total += x * y
    return total

def b(xs):
    total = 0
    while len(xs) > 1:
        xs = xs[: len(xs) // 2]
        total += 1
    return total

def c(xs):
    return sorted(xs)[len(xs) // 2]

def d(xs, target):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo

def e(n):
    if n <= 1:
        return 1
    return e(n - 1) + e(n - 1)
```

`b` has a trap: slicing copies. `d` has a precondition — state it. `e` is the one to be afraid of.
:::

## What good looks like

Good engineers quote complexity with a qualifier — average, worst, amortised — and they quote it about the operation the customer performs, not the function they happened to write. They know that the constant factor can dominate at real sizes, so they measure at two inputs before believing their own analysis.

The habit to build in this chapter: every time you write a loop, write one line in your head — *n times, and each iteration costs ...* — and if the two multiply to something with a square in it, stop and look for the container that removes it.

:::resources
WATCH | Counting operations, and saying it in big-O — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+counting+operations+saying+big+o | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
