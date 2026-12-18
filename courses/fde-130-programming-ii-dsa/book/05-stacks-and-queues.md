# Stacks, queues and deques

> Two containers, one difference — which end you take from — and between them they run undo, the back button, the parser and every breadth-first search in part four.

A stack and a queue are the simplest structures in the book and the ones you will use most. Both are "a sequence you take from", and both are defined by a single rule. Everything else follows from that rule, including which of Python's types you should actually use.

## The stack: last in, first out

A stack has two operations: `push(x)` puts x on top, `pop()` removes and returns the top. The last thing in is the first thing out.

```python
def is_balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack
```

Three lines of logic, and the stack is doing the only thing that makes nesting checkable: the most recently opened bracket must close first. A counter cannot do this, because `([)]` has balanced counts and is not balanced.

Python's `list` is the stack. `append` and `pop()` are both O(1) amortised, and the top is the end of the array, which is exactly where the array is cheap. Never implement a stack with `pop(0)`.

Stack applications you will meet again:

- **Undo** — each action pushes a command; undo pops and reverses it.
- **Call stack** — chapter 4's frames are a stack.
- **Depth-first search** — an explicit stack replaces recursion (chapter 14).
- **Expression parsing** — operators and operands pushed and reduced (a calculator lab).
- **Backtracking** — push a choice, recurse, pop to try the next.

## The queue: first in, first out

A queue has `enqueue(x)` at the back and `dequeue()` from the front. The first thing in is the first thing out. It is the structure of fairness and of anything processed in arrival order: print jobs, support tickets, request buffers, and the frontier of a breadth-first search.

In a list, `dequeue` is `pop(0)`, which is O(n) because every remaining pointer moves. In a loop over n items, that is O(n²). This is the single most common performance bug in beginner Python, and it does not look like a bug:

```python
queue = list_of_tasks
while queue:
    task = queue.pop(0)     # quadratic
    process(task)
```

Use `collections.deque`:

```python
from collections import deque

queue = deque(list_of_tasks)
while queue:
    task = queue.popleft()  # O(1)
    process(task)
```

`deque` is a doubly linked list of 64-item blocks. Appending and popping at either end is O(1); indexing in the middle is O(n); it is not a list replacement, it is a queue.

## The deque, fully

```python
from collections import deque

d = deque([1, 2, 3])
d.append(4)         # [1, 2, 3, 4]
d.appendleft(0)     # [0, 1, 2, 3, 4]
d.pop()             # 4
d.popleft()         # 0
d.rotate(1)         # [3, 1, 2]  — rotate right
d.extend([5, 6])
```

Its best hidden feature is `maxlen`:

```python
recent = deque(maxlen=3)
for x in range(6):
    recent.append(x)
list(recent)        # [3, 4, 5]
```

That is a sliding window with no bookkeeping. Log tailing, moving averages, "last five errors" — all one argument.

`deque` also gives O(1) `append` and `popleft` together, which is what a queue needs, and it is thread-safe for append/pop at the ends, which is why it is the standard answer for a simple producer/consumer buffer.

## Ring buffers, and why deques are built from them

A queue can also be implemented in a fixed array with two indices that wrap around:

```python
class Ring:
    def __init__(self, capacity):
        self.buf = [None] * capacity
        self.head = 0          # next to read
        self.tail = 0          # next to write
        self.size = 0

    def push(self, x):
        if self.size == len(self.buf):
            raise BufferError("full")
        self.buf[self.tail] = x
        self.tail = (self.tail + 1) % len(self.buf)
        self.size += 1

    def pop(self):
        if not self.size:
            raise IndexError("empty")
        x = self.buf[self.head]
        self.head = (self.head + 1) % len(self.buf)
        self.size -= 1
        return x
```

Every operation is O(1) with no allocation and no pointer chasing — which is why ring buffers are how audio, network stacks and log shippers buffer. `deque` uses the same idea at a larger grain: blocks of 64 pointers, with a doubly linked list of blocks, so it never copies on growth and never wastes more than one block at each end.

The `% len(self.buf)` is the wrap. Write it as `(i + 1) % n` and be careful with the full/empty distinction: with `head == tail` meaning both full and empty, you need a separate size or one wasted slot. This is the classic off-by-one of ring buffers, and Lab 3 tests it.

:::box amber "Queue or stack? Say which, in the name"
`process(tasks)` tells the reader nothing about order. `process_in_arrival_order(tasks)` or `process_most_recent_first(tasks)` does. Order is part of the contract, and the cheapest documentation is the function name.
:::

## Priority, briefly

A queue that always returns the smallest item rather than the oldest is a priority queue, and it is a heap (chapter 9). The interface is the same three verbs — push, peek, pop — and the difference is that "first" means "highest priority". When a ticket says "process errors before warnings", you have a priority queue, not a queue, and a `deque` will not do.

## Where each one appears in the labs

| Structure | Lab | What it does there |
|---|---|---|
| stack | 3 | brackets and a tiny expression evaluator |
| deque | 3 | sliding window over log lines |
| ring buffer | 3 | fixed-size recent-errors buffer |
| queue | 7 | BFS frontier over the service graph |
| heap | 6 | top-k slowest endpoints |
| priority queue | 7 | Dijkstra's frontier |

The pattern is that the structure is chosen by the *order the problem consumes items in*, not by the data's shape. Ask "what comes out next?" and the structure names itself.

:::practice "Pick the container"
For each, name the structure and the operation costs that matter.

1. Check that every `(` has a matching `)` in a 10 MB log.
2. Keep the last 200 requests for a debug dump.
3. Process webhook deliveries strictly in arrival order, 50,000 a day.
4. Undo the last 20 edits in an editor.
5. Always handle the highest-severity alert first.
6. Walk a directory tree depth-first and print paths.

Then: which of these would you implement with a `list`, and which would be a bug if you did?
:::

## What good looks like

Good code names the discipline it relies on: `stack` and `queue` variables are not called `items`, and a comment says what the pop order means. It uses `list` for stacks and `deque` for queues, and it knows that `maxlen` exists.

The habit: when a loop's correctness depends on the order items are removed, write that order down in the code — a name, a comment, a test that fails if you swap `pop` for `popleft`. Order bugs are silent for months and then produce a duplicate charge.

:::resources
WATCH | Stacks, queues and deques — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+stacks+queues+deques | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
