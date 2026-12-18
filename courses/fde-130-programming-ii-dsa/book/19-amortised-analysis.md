# Amortised analysis: why the worst case is not the cost

> A list append in Python is O(1). Except when it is not: occasionally it copies the entire list. Both statements are true, and understanding how they coexist is the difference between trusting an implementation and guessing at it.

## The puzzle

`list.append` is documented as constant time. Grow a list to a million elements and the total time is proportional to a million, not to a million squared. Yet resizing a list means allocating a bigger block and copying every element, which is clearly O(n).

The resolution is that the expensive step happens **rarely**, and rarely enough that its cost, spread over all the cheap operations, is constant. That is amortised analysis: the average cost per operation over a sequence of operations, in the worst case over that sequence.

The distinction from average-case analysis matters. Average case is about random inputs. Amortised cost is a guarantee about any sequence, with no distribution assumed. It is stronger, and it is what lets you rely on `append`.

## The doubling argument

Suppose the list starts with capacity 1 and doubles when full. After n appends, the total copying work is

```
1 + 2 + 4 + 8 + ... + 2^k  =  2^(k+1) - 1  <  2n
```

where `n ≈ 2^k`. So n appends cost at most 2n copies, which is O(1) per append. The geometric series is the whole trick: each doubling costs as much as all previous doublings combined, so the total is dominated by the last one and bounded by twice it.

Now change the growth factor. If the list grows by 10 elements each time instead of doubling, the copies after n appends total

```
10 + 20 + 30 + ... + n  =  O(n²)
```

and appending becomes O(n) amortised. The implementation is one line different and the complexity class changes. This is why real implementations double (CPython uses roughly 1.125× for large lists, which is still geometric and still amortised O(1)).

| Growth | Cost of n appends | Amortised per append |
|---|---|---|
| +1 slot | O(n²) | O(n) |
| +10 slots | O(n²) | O(n) |
| ×2 | O(n) | O(1) |
| ×1.125 | O(n) | O(1) |

## The accounting methods

Two formal techniques, both worth knowing because they give different intuitions.

**Aggregate method.** Sum the true costs over n operations and divide. The doubling argument above is this method. Best when the pattern is simple and you can write the series.

**Accounting (token) method.** Charge each operation a fixed amortised cost, and let cheap operations save credit for the expensive one. An append costs 1 unit of real work, but you charge it 3: 1 for the insert, 1 saved for moving itself later, 1 saved for moving an element that has already been moved once. When the resize comes, the saved credit pays for it and the balance never goes negative. The proof obligation is exactly that: show the credit is never negative at any point.

**Potential method.** Define a potential function over the data structure's state; the amortised cost of an operation is its real cost plus the change in potential. For a doubling array, potential can be the number of elements beyond half capacity. Elegant, and overkill unless you are analysing something subtle.

For interviews and code review, the aggregate argument is usually enough. The potential method earns its keep on structures like splay trees and Fibonacci heaps, where the state is complicated and the aggregate sum is not obvious.

## Where it bites in real code

Amortised O(1) is a promise about long runs, not about latency. This has three practical consequences.

**A single append can be slow.** Appending to a list of 100 million elements may copy gigabytes and take a visible pause. If you are writing a server with a latency budget, an amortised guarantee can still violate it on the unlucky request. Preallocating with `[None] * n` removes the pauses when you know the size.

**Deleting from the front is expensive.** `list.pop(0)` shifts every remaining element, O(n) per call; a loop of n pops is O(n²). Use `collections.deque`, which is O(1) at both ends. This is the single most common accidental quadratic in Python.

**Hash tables rehash.** A dict grows when it passes a load factor, rehashing every key. Amortised O(1) inserts, an occasional O(n) pause, and the same advice: if you know the size, build it at once with a comprehension and avoid the intermediate resizes.

## The same idea elsewhere

Amortised analysis is not about arrays. It appears wherever work is batched or deferred.

- **`deque`** grows in blocks; appends at both ends are amortised O(1).
- **`str` concatenation in a loop** is O(n²) in the worst case because strings are immutable; `"".join(parts)` is O(n). Every Python beginner meets this.
- **Database indexes** pay an insertion cost and an occasional page split, amortised against many reads.
- **Log-structured storage** writes sequentially and compacts occasionally; the compaction is the resize.
- **Garbage collectors** do work in bursts, so a program with a flat allocation rate still has pauses.

In each case the question is the same: what is the expensive event, how often does it happen, and does its frequency shrink as the structure grows?

## Reading an implementation for its growth factor

You can check a container's growth policy in a minute:

```python
import sys
sizes = []
a = []
for i in range(100):
    a.append(i)
    sizes.append(sys.getsizeof(a))

print([(i, s) for i, s in enumerate(sizes) if i == 0 or s != sizes[i - 1]])
```

The jumps show the capacity sequence. If they are geometric, appends are amortised constant. If they are linear, they are not.

That habit — measure the implementation rather than trusting the table — is worth more than memorising complexity classes. Documentation describes the intended contract; the implementation tells you the constant factors, and the constants are what your users feel.

## The one-sentence test

For any operation you are about to put in a loop, ask: **what is the worst single call, and how often does it happen?** If the answer is "O(n), once every n calls", you are fine. If it is "O(n), every call", you have an accidental quadratic, and no amount of hardware will save you at scale.

:::practice "Prove the doubling, then break it"
1. Time 1,000,000 appends to a list. Then time 10,000 appends of 10 elements each to a list built with `+`. Compare.
2. Use `sys.getsizeof` to print the capacity jumps for a growing list. Identify the growth factor.
3. Build the same list with `[None] * n` and assign by index. Compare the time and explain the difference.
4. Remove the first element of a 100,000-element list in a loop; then do the same with `deque.popleft()`. Time both.
5. Concatenate 50,000 strings with `+=` and with `"".join`. Explain the ratio using the copy argument.
6. Write the aggregate proof for a structure that grows by 1.5× and state its amortised cost.
:::

:::resources
WATCH | Amortised analysis: why the worst case is not the cost — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+amortised+analysis+worst+case+cost | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can explain why doubling gives amortised O(1) using the geometric series.
- I know amortised cost is not a per-call latency guarantee.
- I can spot the three common accidental quadratics: pop(0), string concat, and repeated inserts without preallocation.
:::
