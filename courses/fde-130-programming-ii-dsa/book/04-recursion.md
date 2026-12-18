# Recursion, and the cost of a call

> A recursive function is a contract with a smaller version of itself. Get the contract wrong and you get a stack trace; get it right and half of this book becomes easier.

Every structure in part two is defined recursively — a tree is a value with subtrees, a list is a head and a tail — and every algorithm in part four is naturally written as "solve the smaller problem, then combine". Recursion is not a trick for elegance. It is the notation in which those definitions are readable.

## The shape

```python
def factorial(n):
    if n <= 1:          # base case
        return 1
    return n * factorial(n - 1)   # smaller problem, then combine
```

Three parts, always:

1. **A base case** that returns without recursing.
2. **A smaller argument** that moves towards the base case.
3. **A combination** of the recursive result with the current value.

Missing any one of them gives a different bug. No base case: `RecursionError`. Argument that does not shrink: `RecursionError`. Wrong combination: a plausible wrong number, which is worse.

Python's default limit is 1,000 frames:

```python
import sys
sys.getrecursionlimit()      # 1000
```

Each call is a frame object on the C stack; 1,000 is conservative because the C stack is small and a segfault is not a nice error. You can raise the limit, but on a 4 GB laptop the useful move is usually to convert deep recursion into a loop.

## What a call costs

A function call in Python is not free. It allocates a frame, binds arguments, saves the return address, and on return tears the frame down. Measured on a typical laptop, a trivial recursive call costs on the order of 100–200 nanoseconds — roughly the same as a few loop iterations.

That constant matters when recursion runs n times: `sum_list` written recursively over 100,000 elements is both slower than a loop and guaranteed to hit the limit. Recursion earns its cost when the *structure* is recursive and the depth is logarithmic, as in merge sort or a balanced tree walk.

```python
def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node.left), depth(node.right))
```

Depth here is the height of the tree, not the number of nodes. On a balanced tree of a million nodes that is 20 frames — cheap. On a degenerate tree, it is a million frames, and the function fails on exactly the input that matters (chapter 8).

:::box amber "Recursion depth is a data property"
The limit is not a property of your function. It is a property of the input. A tree walk that works on the test fixture and fails on the customer's linked-list-shaped data is not a bug in the base case; it is a structure choice. Say so in review.
:::

## The call stack, drawn

For `factorial(4)`:

```text
factorial(4)
  factorial(3)
    factorial(2)
      factorial(1)  -> 1
    <- 2 * 1 = 2
  <- 3 * 2 = 6
<- 4 * 6 = 24
```

The stack grows to depth n, then unwinds. The maximum depth is the maximum amount of pending work, and it is the number to quote when someone asks whether the function is safe. Space complexity of this recursion is O(n), even though the arithmetic is trivial.

This is the first place where time and space complexity come apart: `factorial` is O(n) time *and* O(n) space. An iterative version is O(n) time and O(1) space. Same answers, different constraints.

## Naive recursion that explodes

The Fibonacci definition is the textbook example of recursion going wrong:

```python
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

`fib(35)` takes about three seconds and performs roughly 30 million calls. The count satisfies T(n) = T(n−1) + T(n−2) + 1, which grows like φⁿ — exponential. The reason is not that recursion is slow; it is that the same subproblem is solved again and again: `fib(30)` is computed by the `fib(31)` branch and again by the `fib(32)` branch, and so on down.

Count the distinct subproblems: there are only n of them, `fib(0)` through `fib(n−1)`. The naive version does exponential work to fill a table of size n. Chapter 16 turns that observation into dynamic programming; the fix here is one line:

```python
from functools import cache

@cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

Now each subproblem is computed once and looked up thereafter: O(n) time, O(n) space for the cache and the stack. This is the single most valuable transformation in the book, and it applies far beyond Fibonacci.

## Designing a recursive function

The mistake beginners make is trying to trace the recursion in their head. Do not. Write the function as if the recursive call already works, and check three things:

1. **Contract.** What does `f(x)` return, in one sentence? For `depth(node)`: the number of levels below this node.
2. **Base case.** What is the smallest input, and what does the contract say about it? For a missing node: zero levels.
3. **Trust the call.** Assume `f(smaller)` satisfies the contract. Then show that combining it satisfies the contract for `x`.

For `depth`: if left and right depths are correct, the deeper one plus one is the depth of this node. Done. No tracing needed. This is sometimes called the recursive leap of faith, and it is the only method that scales past trivial examples.

The failure mode to watch for is a "smaller" argument that is not smaller in all cases — passing the same list after appending to it, or recursing on a subarray that can be the whole array when the pivot is the minimum. Quicksort's worst case (chapter 12) is exactly this.

## Recursion over sequences

Two patterns cover most list recursion:

```python
def total(xs):
    if not xs:
        return 0
    return xs[0] + total(xs[1:])     # O(n²): the slice copies
```

This is correct and quadratic, because `xs[1:]` allocates. The fix is an index:

```python
def total(xs, i=0):
    if i == len(xs):
        return 0
    return xs[i] + total(xs, i + 1)  # O(n) time, O(n) stack
```

And in Python, the answer is usually neither: `sum(xs)` is a C loop. Recursion over a sequence is worth writing once to understand it, and worth replacing with a loop or a builtin in production.

Where recursion genuinely wins is when the data is a tree or a divide-and-conquer split, because the alternative — an explicit stack — is more code and more ways to be wrong. Chapter 14's DFS is that trade-off in the open.

:::practice "Three recursive functions, one bug"
Write each, state its base case and its space cost, and say which one will fail on an input of 10,000 elements and why.

1. `count_nodes(node)` — number of nodes in a binary tree.
2. `flatten(nested)` — turn `[1, [2, [3, 4]], 5]` into `[1, 2, 3, 4, 5]`.
3. `power(base, exp)` — using `power(b, e) = power(b, e//2)²` for even e, and one multiplication for odd.

For 3, count the number of multiplications for e = 1,000 and compare with the naive loop. Then explain what `@cache` would and would not improve in 1.
:::

## What good looks like

Good recursive code has a base case that the reader can see in the first three lines, a docstring that states the contract, and a comment when the argument's shrinkage is not obvious. It knows its depth in terms of the *data*, not the code, and it converts to iteration when the data can be deep.

The habit: before writing the recursion, say the contract out loud — "given a node, return the number of levels below it". If you cannot say it in one sentence, the recursion will not be readable either.

:::resources
WATCH | Recursion, and the cost of a call — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+recursion+cost+call | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
