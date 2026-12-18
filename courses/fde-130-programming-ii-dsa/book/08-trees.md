# Trees, traversals, and the balance problem

> A sorted array gives you binary search and nothing else. A tree gives you search, insertion and deletion in the same budget — if the tree stays balanced, which is the entire difficulty.

Trees are everywhere in the work: a JSON document, a file system, an org chart, an HTML page, a dependency graph without cycles. This chapter builds a binary search tree, walks it four ways, breaks it with sorted input, and then looks at what the standard library gives you instead.

## The node and the invariant

```python
class Node:
    __slots__ = ("key", "value", "left", "right")

    def __init__(self, key, value=None):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
```

A **binary search tree** (BST) adds one rule: for every node, all keys in the left subtree are smaller, and all keys in the right subtree are larger. That rule is the whole value of the structure, because it tells you which half to ignore at every step.

```python
def search(node, key):
    while node is not None:
        if key == node.key:
            return node
        node = node.left if key < node.key else node.right
    return None
```

Each comparison discards half the remaining tree. If the tree has height h, search costs O(h) comparisons. If h is log₂ n, that is binary search with cheap insertion. If h is n, it is a linked list.

Insertion follows the same path and hangs the new node off the leaf where the search failed:

```python
def insert(root, key, value=None):
    if root is None:
        return Node(key, value)
    node = root
    while True:
        if key == node.key:
            node.value = value
            return root
        side = "left" if key < node.key else "right"
        child = getattr(node, side)
        if child is None:
            setattr(node, side, Node(key, value))
            return root
        node = child
```

## The height is the whole story

```python
keys = list(range(1, 1_000_001))
root = None
for k in keys:
    root = insert(root, k)
```

Every key is larger than the last, so every insert goes right. The "tree" is a chain a million nodes long. Search for 1,000,000 costs a million comparisons — the same as a list, with more memory and worse locality. This is the **degenerate** case, and it is not exotic: sorted input is what CSVs, exports and log files contain.

| Input order | Height | Search cost |
|---|---:|---|
| random, 1,000 nodes | ≈ 20 | O(log n) |
| random, 1,000,000 nodes | ≈ 40 | O(log n) |
| sorted, 1,000,000 nodes | 1,000,000 | O(n) |

Balanced trees fix this by restructuring during insertion: AVL trees keep the height difference between subtrees ≤ 1 with rotations; red-black trees relax that to a colour invariant and need fewer rotations. Both guarantee height ≤ 2·log₂(n+1), so search, insert and delete are all O(log n) **worst case**.

The rotations are the part that makes them hard to write correctly, and the reason you should not write one for production. But you should know what they cost: a rotation is O(1) and preserves the in-order sequence, which is why rebalancing does not corrupt the sorted order.

:::box amber "When a BST loses to a dict"
A hash table gives O(1) average lookup with no ordering. A BST gives O(log n) lookup *and* sorted iteration, range queries, and "the smallest key greater than x". If you do not need order, the dict wins on every axis. If you need order, the hash table cannot help at any size.
:::

## Four traversals, and what each is for

```python
def inorder(node, out=None):
    out = [] if out is None else out
    if node:
        inorder(node.left, out)
        out.append(node.key)
        inorder(node.right, out)
    return out
```

- **In-order** (left, node, right) visits keys in ascending order. On a BST this is a sorted listing for free, O(n). It is also how you validate a BST: the sequence must be strictly increasing.
- **Pre-order** (node, left, right) visits a parent before its children. Use it to copy a tree, or to serialise one so it can be rebuilt.
- **Post-order** (left, right, node) visits children first. Use it when a parent's answer depends on its children: directory sizes, expression evaluation, deleting a tree.
- **Level-order** (breadth-first, with a queue) visits by depth. Use it for "the closest match", rendering by level, or finding the minimum depth.

All four are O(n) time. The recursive ones use O(h) stack; the level-order one uses a queue of up to the widest level.

```python
from collections import deque

def level_order(root):
    if root is None:
        return []
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        out.append(node.key)
        if node.left:
            q.append(node.left)
        if node.right:
            q.append(node.right)
    return out
```

The BFS skeleton here — queue, pop, push children, mark visited — is the same one chapter 14 uses on graphs. Trees are graphs without cycles, and the traversal does not change.

## Deletion: the case analysis

Deleting from a BST has three cases, and only the third is interesting:

1. **Leaf** — remove it.
2. **One child** — splice the child into its place.
3. **Two children** — replace the key with its **in-order successor** (the smallest key in the right subtree), then delete the successor from the right subtree, which now falls into case 1 or 2.

```python
def _min(node):
    while node.left:
        node = node.left
    return node

def delete(node, key):
    if node is None:
        return None
    if key < node.key:
        node.left = delete(node.left, key)
    elif key > node.key:
        node.right = delete(node.right, key)
    else:
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left
        successor = _min(node.right)
        node.key, node.value = successor.key, successor.value
        node.right = delete(node.right, successor.key)
    return node
```

The recursive form is short and the iterative one is not; this is a case where recursion earns its place, because the "delete from the subtree and reattach" step is exactly what the call returns. Note that deletion can also unbalance a tree, and every self-balancing variant handles that with rotations on the way back up.

## Range queries, the reason to keep order

A BST answers "all keys between a and b" in O(log n + k) for k results, by pruning subtrees that cannot contain keys in range:

```python
def between(node, lo, hi, out):
    if node is None:
        return out
    if lo < node.key:
        between(node.left, lo, hi, out)
    if lo <= node.key <= hi:
        out.append(node.key)
    if node.key < hi:
        between(node.right, lo, hi, out)
    return out
```

Scanning a list for the same query is O(n). On a table with a million timestamped rows and a dashboard asking for one hour, that is the difference between a query and a timeout. This is why databases index with B-trees — the same idea with many keys per node to match disk blocks.

## What Python gives you

There is no balanced BST in the standard library. The options:

| Need | Use |
|---|---|
| sorted list, build once | `sorted()`, then `bisect` (chapter 13) |
| sorted keys with insert/delete | `bisect.insort` into a list — O(n) insert, fine to ~10k |
| priority by key | `heapq` (chapter 9) |
| ordered map, large | `sortedcontainers.SortedDict` (third party) or a database |
| hierarchy, no order | plain dicts and lists, or a `Node` class |
| prefix search | a trie (chapter 17) |

Knowing that the standard library has no balanced tree is part of the skill: it tells you that if you need one at scale, the answer is usually a database index rather than a hand-written AVL tree.

:::practice "Walk it by hand"
Insert 50, 30, 70, 20, 40, 60, 80, then 35.

1. Draw the tree. Give its height and the number of nodes.
2. Write the in-order, pre-order, post-order and level-order sequences.
3. Delete 30 and redraw. Which node replaced it, and why?
4. Now insert 10, 5, 1 in that order and describe the shape. What is the search cost for 80 now?
5. Which traversal would you use to compute the total size of every directory in a tree? Why not pre-order?
:::

## What good looks like

Good code uses a tree when it needs order plus updates, and a dict when it does not. It knows the height is the cost, so it does not build a BST from sorted input, and it uses a database or a library when it needs a balanced one at scale.

The habit: before choosing a tree, ask whether you need **order**. If you only need lookup, you want a hash table. If you need "the next key after this one", you want a tree, and you should use someone else's.

:::resources
WATCH | Trees, traversals, and the balance problem — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+trees+traversals+balance+problem | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
