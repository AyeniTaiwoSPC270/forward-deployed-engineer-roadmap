# The quadratic sorts

> Insertion sort is O(n²), and Python's own `sorted` uses it. Understanding why is the difference between knowing a complexity table and knowing how the machine actually behaves.

Nobody ships a hand-written O(n²) sort for a large list. And yet insertion sort is inside Timsort, inside quicksort implementations as the base case, and inside almost every "sort this nearly-sorted data" job you will meet. This chapter covers the three quadratic sorts, what each one is good for, and the measurement that shows why the good one is good.

## Selection sort: the clearest, and the slowest

Find the smallest item, swap it to the front; repeat on the rest.

```python
def selection_sort(xs):
    for i in range(len(xs)):
        smallest = i
        for j in range(i + 1, len(xs)):
            if xs[j] < xs[smallest]:
                smallest = j
        xs[i], xs[smallest] = xs[smallest], xs[i]
```

- Comparisons: n(n−1)/2, always — it never learns anything from the data.
- Swaps: at most n−1, which is the lowest of any sort here. That matters when writing is expensive (flash memory, a remote API).
- Not stable: the swap can move an equal element past its twin.

You will not use it. It is the clearest possible O(n²) to count, which is why it opens the chapter.

## Bubble sort: the one to recognise and avoid

Repeatedly compare adjacent pairs and swap if out of order; stop when a pass makes no swaps.

```python
def bubble_sort(xs):
    n = len(xs)
    for end in range(n - 1, 0, -1):
        swapped = False
        for i in range(end):
            if xs[i] > xs[i + 1]:
                xs[i], xs[i + 1] = xs[i + 1], xs[i]
                swapped = True
        if not swapped:
            break
```

The early exit makes it O(n) on already-sorted input, which is the only interesting property it has. It is otherwise the worst of the three on real machines: O(n²) swaps, where selection sort has O(n), and a branch that is mispredicted about half the time on random data.

Bubble sort survives in teaching because it is easy to draw. It should not survive into a code review. If you see it, the question is "what is this protecting against that `sorted` does not?", and the answer is usually nothing.

## Insertion sort: the one that is actually good

Take each item and insert it into the sorted prefix by shifting larger items right.

```python
def insertion_sort(xs):
    for i in range(1, len(xs)):
        current = xs[i]
        j = i - 1
        while j >= 0 and xs[j] > current:
            xs[j + 1] = xs[j]
            j -= 1
        xs[j + 1] = current
```

Three properties make it the useful one:

1. **Adaptive.** On input that is already sorted, the inner loop never runs: O(n) comparisons, zero shifts.
2. **Nearly-sorted input is cheap.** Each element only moves past the elements it is out of order with, so the cost is O(n + inversions). A log file appended in order with a few late arrivals is nearly sorted, and insertion sort is close to linear on it.
3. **Stable and in-place.** Equal elements never cross, and it needs O(1) extra memory.

Its weakness is the shifting: each insertion moves up to i elements, so the worst case is O(n²) *writes*, which is expensive when elements are large structs. That is why the library version sorts pointers, and why Timsort switches to insertion sort only for short runs (32–64 elements), where the quadratic term is bounded by a small constant.

:::box green "Where the O(n²) hides"
`sorted()` is O(n log n), but its merge step calls insertion sort on runs of up to 64 elements. For n = 1,000,000 that is 15,000 tiny O(n²) sorts, each bounded by 4,096 operations — cheaper than the function-call overhead of a merge at that size. The asymptotically worse algorithm is the faster one at small n, and every good library knows it.
:::

## Counting, then measuring

For each sort, count comparisons and writes on the same input. The counts are the lesson; the timings confirm the constant factors.

```python
def counted_insertion(xs):
    comparisons = writes = 0
    for i in range(1, len(xs)):
        current, j = xs[i], i - 1
        while j >= 0:
            comparisons += 1
            if xs[j] <= current:
                break
            xs[j + 1] = xs[j]
            writes += 1
            j -= 1
        xs[j + 1] = current
        writes += 1
    return comparisons, writes
```

On 1,000 random integers: selection sort does 499,500 comparisons and ~1,000 swaps; insertion sort does about 250,000 comparisons and 250,000 writes; bubble sort does about 500,000 comparisons and 250,000 swaps. On sorted input: selection still 499,500, bubble and insertion about 1,000. On reversed input: all three about 500,000 comparisons, but selection still swaps only 1,000 times.

The table to remember:

| Sort | Best | Average | Worst | Writes | Stable | Adaptive |
|---|---|---|---|---|---|---|
| selection | n² | n² | n² | O(n) | no | no |
| bubble | n | n² | n² | O(n²) | yes | yes |
| insertion | n | n² | n² | O(n²) | yes | yes |

## Why they are still in the book

Because the two facts they teach recur everywhere:

**Asymptotics are for large n.** At n = 16, the O(n²) sort with no allocation beats the O(n log n) sort with recursion and a temporary array. Every serious library has a cutoff, and so should yours.

**The input distribution is part of the problem.** "Sort 100,000 rows" is not a complete specification. Are they nearly sorted? All equal? Adversarial? Insertion sort is linear on the first, and quicksort with a bad pivot is quadratic on the third. The best algorithm depends on what the data looks like, and that is a question you can ask the customer.

:::practice "Choose, with reasons"
1. 200 rows from a config file, read once at startup. Which sort, and does it matter?
2. 50,000 log lines, almost all in timestamp order, a handful appended late. Which sort, and why is it much better than n log n?
3. A microcontroller writing 500 sensor readings to flash, where each write wears the cell. Which of the three, and which cost dominates?
4. A list of 1,000,000 dicts, sorted by a string key. Why is `sorted(rows, key=...)` dramatically faster than any of these three even though the comparisons are the same?
5. A list is sorted except that its smallest element sits at the end. How many passes of bubble sort with the early exit before no swap occurs, and what does that tell you about what the early exit actually saves?
:::

## What good looks like

Good engineers do not write these sorts for production, but they can recognise the shape, count the operations, and explain why the library uses insertion sort for small runs. They ask about the input distribution before choosing an algorithm, and they know that "nearly sorted" is a property worth exploiting.

The habit: when a sort shows up in a profile, ask two questions — how big is n, and what does the data look like? The answer to the second is usually more useful than the answer to the first.

:::resources
WATCH | The quadratic sorts — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+quadratic+sorts | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
