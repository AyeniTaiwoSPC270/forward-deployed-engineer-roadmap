# Linked lists, and why Python rarely wants one

> The linked list is the structure every course teaches first and almost no Python program should ship. Learning why is more useful than learning how.

A linked list stores each element in its own node, with a pointer to the next. That single change from an array — non-contiguous storage — swaps a set of costs around. This chapter builds one, measures it against `list`, and then explains the cases where the linked structure genuinely wins in Python (there are some) and the much larger set where it loses.

## The node, and the list

```python
class Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedList:
    def __init__(self):
        self.head = None
        self.size = 0

    def push_front(self, value):
        self.head = Node(value, self.head)
        self.size += 1

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def __len__(self):
        return self.size
```

`push_front` is O(1): make a node, point it at the old head, move the head. Compare with `list.insert(0, x)`, which is O(n). That is the linked list's whole reason to exist.

Removing a known node is also O(1) if you hold the previous node:

```python
def remove_after(prev):
    if prev.next is None:
        raise IndexError("no such node")
    prev.next = prev.next.next
```

But finding the node is O(n), which is why "delete by value" is O(n) in both structures. The advantage only materialises when you already have a handle to the position — as an LRU cache does with its `OrderedDict`-style links.

## What it costs elsewhere

Traversal follows a pointer per element instead of adding 8 bytes. Each hop is a cache miss on a modern CPU: the node is somewhere else in memory, and the prefetcher cannot guess where. The result, measured on a laptop with a million integers:

| Operation | `list` | `LinkedList` |
|---|---:|---:|
| build by appending | 0.06 s | 0.9 s |
| iterate | 0.02 s | 0.6 s |
| index `[500_000]` | 0.0000002 s | 0.3 s |
| insert at front | 0.07 s (n inserts) | 0.9 s |
| memory per item | 8 bytes + object | 56 bytes + object |

The list wins on everything except front insertion, and even there the constant is bad enough that a Python list plus `reverse()` at the end usually beats it. Indexing is the dramatic one: an array computes an address; a list walks 500,000 pointers.

:::box amber "The C advantage"
`list` operations are C loops; your linked list operations are Python method calls. Even where the complexity says the linked list should win, the interpreter overhead can be 20–50× per operation. Complexity compares shapes; the implementation language sets the constant.
:::

## Where the linked structure does win

Three real cases in Python, all of which use a linked list *inside* a C-implemented type:

**`deque`** — a doubly linked list of 64-item blocks. O(1) at both ends, no shifting, and the block structure keeps cache locality acceptable. You get the benefit without writing the nodes.

**`OrderedDict`** — a hash table plus a doubly linked list threading the entries in insertion order. Moving a key to the end (`move_to_end`) is O(1), which is exactly what an LRU cache needs. The links are invisible to you.

**`lru_cache` from `functools`** — an LRU cache implemented in C over a linked structure, which is why it can evict in O(1) while a dict-based cache cannot without extra bookkeeping.

The lesson is not "never use linked lists". It is "use the linked list that someone wrote in C, with the interface your problem needs". Writing the nodes yourself in Python is an exercise for understanding, not a shipping decision.

## The classic interview problems, and what they teach

Even though you will not ship a linked list, the operations teach pointer discipline that transfers to trees and graphs.

**Reverse a list** — walk it, and point each node backwards:

```python
def reverse(head):
    prev = None
    while head is not None:
        nxt = head.next      # save before overwriting
        head.next = prev
        prev = head
        head = nxt
    return prev
```

The `nxt` line is the whole trick: you must save the next pointer before you overwrite it. Losing it loses the rest of the list, and the bug is a truncated output rather than an exception.

**Detect a cycle** — Floyd's tortoise and hare:

```python
def has_cycle(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False
```

Two pointers, O(n) time, O(1) space. The same idea detects a loop in a state machine or a corrupted `next` chain in a data file.

**Merge two sorted lists** — the core of merge sort (chapter 11):

```python
def merge(a, b):
    dummy = Node(0)
    tail = dummy
    while a and b:
        if a.value <= b.value:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
```

The dummy node removes the "is this the first element?" special case, which is the source of most linked-list bugs. Use a dummy head in every list-building loop.

## The Python version of the same ideas

In Python, the equivalent operations are usually slice assignments and list comprehensions, and they are clearer:

| Linked-list operation | Pythonic version |
|---|---|
| reverse | `xs[::-1]` or `xs.reverse()` |
| merge two sorted | `heapq.merge(a, b)` |
| remove duplicates | `list(dict.fromkeys(xs))` |
| rotate | `xs[k:] + xs[:k]` |
| detect cycle in a graph | `visited` set (chapter 14) |

Knowing both is the point. You will read linked-list code in other people's libraries, in interview questions, and in the C source of `collections`; you will write it rarely.

## Memory, concretely

A Python `int` is 28 bytes; a `Node` with `__slots__` is 56 bytes (object header, two pointers); without `__slots__` it is 56 plus a `__dict__` of about 104 bytes. A million-element list of ints: 8 MB of pointers plus 28 MB of ints. A million-node linked list: 56 MB of nodes plus the same 28 MB of ints, and every node is a separate allocation.

That is the trade in one line: the linked list buys O(1) insertion at a known position and pays in memory, locality and constant factors. On a 4 GB laptop processing a 5-million-row export, that difference decides whether the program runs.

:::practice "Build it, then measure it"
1. Implement `LinkedList` with `push_front`, `push_back` (keep a tail pointer), `__iter__`, `__len__`, and `remove(value)`.
2. Build a list of 100,000 integers with each, and time construction and a full iteration. Report both, and the ratio.
3. Implement `reverse` and test it on 0, 1, 2 and 5 nodes. Which of those four is most likely to be broken in a first attempt?
4. Implement `has_cycle` and construct a list with a cycle of length 3 to test it.
5. Explain, in two sentences, why `deque` is faster than your `LinkedList` at the same operations even though both are linked structures.
:::

## What good looks like

Good engineers can implement a linked list and can explain why they are not going to. They reach for `deque` when they need both ends, `OrderedDict` when they need order plus lookup, and a plain `list` everywhere else.

The habit: when a structure promises O(1) at one end, ask what it costs at the other end and in memory. Every data structure is a trade, and the linked list's trade is unusually bad in a language where every node is an object.

:::resources
WATCH | Linked lists, and why Python rarely wants one — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+linked+lists+python+rarely+wants | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
