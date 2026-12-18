# Lab 6 — A binary search tree, and a heap for the top ten

**Time:** 5 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 17

## Goal

Build `trees.py` with two structures and one lesson: an unbalanced BST that is fast on random data
and degenerate on sorted data, and a heap that answers "the ten slowest requests" in one pass over
any amount of input using ten slots of memory.

The BST needs a correct `delete`, which is the operation most people get wrong: three cases, and one
of them requires finding the successor.

## Required interface

```bash
python trees.py bst <ops-file>
python trees.py topk <k> <values-file>
```

### `bst <ops-file>`

Prints one JSON object per executed line:

```json
{"line": 1, "op": "insert", "value": null, "size": 1, "height": 0, "probes": 1}
{"line": 3, "op": "search", "value": true, "size": 2, "height": 1, "probes": 2}
```

`height` is the number of **edges** on the longest root-to-leaf path: an empty tree is `-1`, a single
node is `0`. `probes` is the number of nodes visited by `insert`, `search` or `delete`.

### BST operations

| Line | Effect | `value` |
|---|---|---|
| `insert <int>` | insert; duplicates are ignored | `null` |
| `search <int>` | look up | `true` or `false` |
| `delete <int>` | remove | `true` if removed, `false` if absent |
| `min` | smallest value | the value, or `null` when empty |
| `max` | largest value | the value, or `null` when empty |
| `inorder` | in-order traversal | the values as a JSON list, ascending |
| `height` | nothing changes | the height |
| `size` | nothing changes | the node count |

`delete` follows the standard three cases:

1. **No children** — remove the node.
2. **One child** — replace the node with its child.
3. **Two children** — replace the node's value with the **successor** (the smallest value in its
   right subtree) and delete the successor from the right subtree.

Duplicates are ignored on insert: the tree contains each value at most once, so `size` is the number
of distinct values.

### `topk <k> <values-file>`

Reads one integer per line (blank lines and `#` comments skipped) and prints:

```json
{"k": 3, "n": 12, "values": [95, 81, 40]}
```

`values` is the k largest integers in **descending** order, containing duplicates when the input has
them (the three largest *entries*, not the three largest distinct values). If `n < k`, all of them.
The implementation must keep at most `k` values in memory at a time — a heap of size k, not a sorted
list of the input.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON lines on stdout |
| malformed op line (arity, non-integer) | 71 | `trees: line <n>: <reason>` on stderr |
| unknown op | 71 | `trees: line <n>: unknown op: <op>` on stderr |
| missing file | 65 | `trees: no such file: <path>` on stderr |
| `k` not a positive integer | 65 | one line on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

Empty input is fine: `bst` with an empty script prints nothing and exits 0; `topk` with an empty
file prints `{"k": k, "n": 0, "values": []}`. Stdout stays empty when the exit code is not 0.

## Acceptance criteria

1. `insert` of an existing value does not change `size`.
2. `inorder` is ascending for every fixture, including after deletes.
3. `search` returns `true`/`false` correctly after inserts and deletes.
4. `delete` handles leaf, one-child and two-child nodes; after deleting the root of a tree with two
   children, `inorder` is still correct and `size` decreases by one.
5. `height` is `-1` for empty, `0` for one node, and 4 for the chain built from 1, 2, 3, 4, 5
   inserted in that order.
6. Inserting 1,000 random distinct values and then searching all of them finds every one.
7. `topk` returns the k largest entries in descending order, duplicates included.
8. `topk` with `k` larger than the number of values returns all of them, sorted.
9. `topk` with `k = 1` returns the single maximum; a file of 100,000 values is handled in under
   3 seconds.
10. No use of `sorted` or `.sort(` inside `topk`.

## How it is marked

| Criterion | Points |
|---|---|
| BST insert / search / duplicate handling | 20 |
| BST delete: all three cases, including the successor | 25 |
| Traversal, height, size, min, max | 20 |
| `topk` correctness with duplicates and `k > n` | 20 |
| Errors and exit codes | 10 |
| Structure: a `Node`/`BST` pair, `main(argv)` | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Write `_insert` as a recursive function returning the subtree.** `node.left = insert(node.left,
   value)` is shorter and less error-prone than parent pointers, and it makes the delete cases
   symmetrical.
2. **Height is a post-order computation.** `1 + max(height(left), height(right))`, with `-1` for
   `None`, gives edges directly. Do not store it and forget to update it on delete.
3. **The two-child delete is the successor.** Find the minimum of the right subtree, copy its value
   into the node, then delete that minimum from the right subtree — which by construction has no left
   child, so it is the easy case.
4. **Probes before mutation.** Count nodes visited while descending; for the successor case that
   includes the extra descent. `search` on a missing value counts the leaf where it stopped.
5. **`topk` is a min-heap of size k.** Push until full; after that, compare with `heap[0]` and
   `heapreplace` when the new value is larger. Finish with `sorted(heap, reverse=True)` — that is a
   sort of k items, not of the input, and it is allowed.
6. **The BST lesson is in the tests.** Inserting 1..5 in order gives height 4 and 5 probes per
   search — this is what makes an unbalanced BST unusable for sorted input, and why the standard
   library uses a hash table or a balanced tree instead.

## Fixtures

| File | Contents |
|---|---|
| `fixtures/ops-bst.txt` | inserts, searches, a two-child delete of the root, `inorder` |
| `fixtures/sorted.txt` | 1,000 values in ascending order, for the degenerate-tree discussion |
| `fixtures/random.txt` | 1,000 shuffled distinct values, for the search-all check |
| `fixtures/topk.txt` | 40 values with duplicates, for the `topk` cases |
| `fixtures/large.txt` | 100,000 values, for the timing check |

## The professional detail

The two structures here are the two answers to "keep a set" and "keep the biggest few". The BST is
what you get if you need ordered traversal and range queries, and its failure on sorted input is the
reason production databases use B-trees and balanced trees rather than plain BSTs. The size-k heap is
what you reach for when the input is a stream — request latencies, scores, prices — and memory is the
constraint: one pass, k slots, no sorting the world.
