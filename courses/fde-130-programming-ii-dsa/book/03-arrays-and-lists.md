# Arrays, and the list you already use

> A Python list is not a linked list and not a bag of objects. It is a resizable array of pointers, and every cost it has follows from that sentence.

You have used lists since your first program. This chapter opens one up: how the memory is laid out, what `append` actually does when it runs out of room, why `insert(0, x)` is slow, and why a list of 10 million small integers takes 80 MB when the integers themselves would take 280.

## Contiguous memory, and the arithmetic that makes indexing O(1)

An array is a block of memory holding values of the same size, one after another. If the block starts at address A and each slot is s bytes, the address of slot i is A + i·s. That is one multiplication and one addition — no scan, no search. This is the entire reason `items[i]` is O(1), and it is the reason arrays are the substrate under almost every other structure.

Python's list is this idea with one indirection. The list object holds:

- a pointer to a separately allocated block of **pointers** (8 bytes each on a 64-bit build);
- the number of slots currently allocated (`ob_size` in the C struct);
- the number of slots in use (`allocated`).

So `items[i]` is: load the block pointer, add i·8, load the pointer found there, follow it to the object. Two memory dereferences and some arithmetic. Still O(1), but every element is a separate heap object, which is why a list of a million ints is slower to traverse than a C array of a million ints by a factor of five or more.

```python
import sys

xs = [1, 2, 3]
sys.getsizeof(xs)              # 88 bytes: the list object itself
sys.getsizeof(xs[0])           # 28 bytes: one small int object
```

The 88 bytes hold the header and three pointers. The 28 bytes per integer are separate allocations, and they exist whether or not the list does. This is the memory model that makes Python pleasant and makes numeric work need `array` or NumPy.

## Growth: what happens when append runs out

The block has a fixed capacity. When it is full and you append, the list cannot extend in place — the memory after it may belong to something else. It allocates a new block, copies the old pointers across, frees the old block, and then writes the new item.

CPython's growth policy, from `listobject.c`, is:

```c
new_allocated = (size_t)newsize + (newsize >> 3) + (newsize < 9 ? 3 : 6);
```

In words: allocate room for the new size, plus an eighth of it, plus a small constant. So a list at 1,000 items that overflows allocates about 1,131 slots. That 1.125 factor is the whole trick: the number of copies over n appends is a geometric series that sums to a constant times n, not n².

| Appends so far | Capacity after resize |
|---:|---:|
| 4 | 8 |
| 8 | 15 |
| 16 | 24 |
| 1,000 | 1,131 |

If the policy were "+1 slot each time", every append would copy everything and building a list of n items would be O(n²) — which is exactly what happens in languages and in hand-written code that reallocates by one.

:::box amber "Amortised does not mean free"
A single append that triggers a resize on a list of 10 million items copies 80 MB of pointers. That is a real 20-millisecond pause, and if you are appending inside a latency-sensitive request handler it will show up in the p99. Amortised cost is for planning; the spike is still there.
:::

## Insert and delete: the cost of moving

Because the elements are contiguous, removing from the middle means shifting every later pointer down by one slot:

```python
xs = [10, 20, 30, 40]
xs.pop(1)        # [10, 30, 40]  — 30 and 40 each move
xs.insert(0, 5)  # [5, 10, 30, 40] — everything moves
```

- `append(x)` — O(1) amortised.
- `pop()` — O(1): remove the last pointer, decrement the size.
- `pop(0)` — O(n): shift n−1 pointers.
- `insert(0, x)` — O(n).
- `remove(x)` — O(n): find it, then shift.
- `x in xs` — O(n): scan.

This is why a list used as a queue is a bug. `while queue: task = queue.pop(0)` is quadratic in the number of tasks. Use `collections.deque`, which is a doubly linked list of fixed-size blocks and gives O(1) at both ends (chapter 5).

## Slicing copies, silently

```python
xs = list(range(1_000_000))
first = xs[:500_000]      # allocates 4 MB and copies 500,000 pointers
```

A slice is a new list. There is no view, no copy-on-write, and no warning. In a loop, slicing is a hidden O(n) per iteration:

```python
while xs:
    batch, xs = xs[:100], xs[100:]   # O(n) per batch, O(n²) total
```

That pattern appears in real code constantly. The fix is an index or an iterator:

```python
for start in range(0, len(xs), 100):
    batch = xs[start:start + 100]     # O(100) per batch
```

Even that copies, but only 100 pointers at a time. If you truly need a view over bytes, use `memoryview`; for lists there is no view, so index instead.

## The structures around the list

Three standard-library types answer the cases where a plain list is wrong.

**`array.array`** stores machine numbers contiguously, 4 or 8 bytes each, no per-element object. A million 32-bit ints is 4 MB instead of 36 MB, and iteration is much faster. It is the right type for a long numeric series you only read and append.

**`bytes` / `bytearray`** are arrays of bytes with slicing and searching implemented in C. Reading a binary protocol with `bytes.find` is orders of magnitude faster than a Python loop over the same data.

**`collections.deque`** is the double-ended queue: O(1) append and pop at both ends, O(n) in the middle, and a `maxlen` that drops from the far end automatically — a sliding window in one argument.

`list` remains the default for an ordered collection you build and then iterate. The professional move is recognising the three cases above before the profiler tells you.

## What the list does not promise

A list is ordered by insertion, and that order is stable: `sort()` is stable, and equal elements keep their relative order. But nothing about the list keeps it sorted, so binary search on a list you appended to is wrong unless you sorted after the last append. Chapter 13 makes this a rule.

Lists also do not promise that iteration is safe under mutation:

```python
for item in xs:
    if item < 0:
        xs.remove(item)    # skips elements, may miss some
```

Removing shifts later elements left while the iterator's index moves right, so the element after a removed one is never examined. Build a new list instead: `xs = [x for x in xs if x >= 0]`. This is not a complexity issue; it is a correctness issue, and it appears in code review more often than any other list bug.

:::practice "Budget the list"
A report builds `rows = []` and appends 2 million small dicts.

1. Estimate the memory for the list's pointer block alone, then for the dicts, then for the strings they share.
2. If each dict has 6 keys, why is a list of 6 parallel lists often smaller and faster? What do you lose?
3. Rewrite `while rows: batch = rows[:1000]; rows = rows[1000:]` so it is linear, and say what the old version cost in total.
4. Explain why `for r in rows: rows.remove(r)` is wrong even though `remove` is O(n) — the complexity is not the bug.
:::

## What good looks like

Good list code knows the four operations that are O(n) — insert at front, pop at front, membership, slice — and reaches for `deque`, `set` or an index when a loop would otherwise do them repeatedly. It never mutates a list while iterating it, and it does not build a large list by repeated slicing.

The habit: when you see `[i]` and `append`, think "contiguous pointers, cheap at the end, expensive anywhere else". That mental picture will explain almost every performance surprise you meet in Python.

:::resources
WATCH | Arrays, and the list you already use — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+arrays+list+already+use | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
