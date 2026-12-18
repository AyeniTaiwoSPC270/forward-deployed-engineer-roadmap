# Lab 3 — Stack, queue, and the ring buffer that overwrites

**Time:** 4 hours · **Weight:** 12% of the lab mark · **Due:** Saturday of week 15

## Goal

Build `buffers.py`, one tool with three buffer types behind one operation language: a LIFO stack, a
FIFO queue, and a fixed-capacity ring buffer that silently drops the oldest item when it fills. The
third is the one that ships: it is how a metric collector keeps "the last 1,000 samples" without
growing, and how a log tailer keeps the last N lines in constant memory.

The lab is also a lesson in cost. A queue built on `list.pop(0)` is correct and O(n) per dequeue; the
ring buffer is correct and O(1) per operation. The tests here check behaviour, and the report you
write at the end checks the claim.

## Required interface

```bash
python buffers.py stack <ops-file>
python buffers.py queue <ops-file>
python buffers.py ring <capacity> <ops-file>
```

Each command reads an op script and prints one JSON object per executed line:

```json
{"line": 1, "op": "push", "value": null, "size": 1}
{"line": 2, "op": "pop", "value": 42, "size": 0}
```

`size` is the number of items after the operation. Blank lines and `#` comments are skipped and
produce no output; `line` is the 1-based line number in the file.

### Operation vocabulary

| Mode | Lines | Meaning | `value` |
|---|---|---|---|
| `stack` | `push <v>` | push onto the top | `null` |
| | `pop` | remove and return the top | the item, or exit 70 when empty |
| | `peek` | read the top without removing | the item, or exit 70 |
| `queue` | `enqueue <v>` | add at the back | `null` |
| | `dequeue` | remove and return the front | the item, or exit 70 |
| | `peek` | read the front | the item, or exit 70 |
| `ring` | `put <v>` | write at the back; if full, overwrite the oldest | the overwritten item, or `null` |
| | `get` | remove and return the oldest | the item, or exit 70 |
| | `peek` | read the oldest | the item, or exit 70 |
| all | `dump` | nothing changes | the contents as a JSON list |
| all | `size` | nothing changes | the size |
| all | `cap` | nothing changes | the capacity (`-1` for stack and queue) |

`dump` order is the order in which a `pop`/`dequeue`/`get` would return items — top-first for a
stack, oldest-first for a queue and a ring.

`put` on a full ring is not an error and does not change the size: the oldest item disappears and
its value is reported as `value`. That is the whole contract of the structure, and it must be
visible in the output.

### `ring <capacity>` rules

- `capacity` must be a positive integer; otherwise exit 65.
- Items live in a backing list of exactly `capacity` slots, with a head index and a count. A ring
  implemented by appending to a list and slicing is not a ring; the tests will show it by holding
  the size constant while the capacity does not change.
- After `capacity` puts with no gets, `size == capacity`, and every further put returns the value it
  displaced.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON lines on stdout |
| `pop`/`dequeue`/`get`/`peek` on an empty buffer | 70 | `buffers: empty` on stderr, no stdout at all |
| malformed line (arity, non-integer value) | 71 | `buffers: line <n>: <reason>` on stderr |
| unknown op, or an op from another mode (`push` in `queue` mode) | 71 | `buffers: line <n>: unknown op: <op>` |
| `ring` capacity not a positive integer | 65 | one line on stderr |
| missing file | 65 | `buffers: no such file: <path>` on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

As in the last lab, stdout is buffered: a run that fails at line 9 prints nothing at all.

## Acceptance criteria

1. Stack: `push 1, push 2, dump` gives `[2, 1]`; `pop` returns 2 then 1; empty pop exits 70.
2. Queue: `enqueue 1, enqueue 2, dump` gives `[1, 2]`; `dequeue` returns 1 then 2; empty exits 70.
3. Ring of capacity 3: puts of 1, 2, 3 fill it; `put 4` returns 1 and `dump` is `[2, 3, 4]`.
4. Ring `size` never exceeds capacity, however many puts are made.
5. Ring `dump` after interleaved gets and puts is in oldest-first order — including after the head
   has wrapped past the end of the backing list.
6. `get` on an empty ring exits 70; `put` on an empty ring never does.
7. `peek` does not change the size in any mode.
8. A mode-specific op used in the wrong mode exits 71 and names the line.

## How it is marked

| Criterion | Points |
|---|---|
| Stack semantics and empty handling | 15 |
| Queue semantics and empty handling | 20 |
| Ring overwrite semantics and reported displaced value | 25 |
| Ring wrap-around order after interleaved operations | 20 |
| Errors: 70 / 71 / 65, buffered stdout | 15 |
| Structure: one class per buffer, `main(argv)` | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **`deque` for the queue.** `collections.deque.popleft()` is O(1); `list.pop(0)` is O(n) and is the
   single most common performance bug in beginner Python. The stack can be a `list`, because
   `append`/`pop` at the end are O(1).
2. **The ring is three numbers.** `_slots` (a list of fixed length), `_head` (index of the oldest),
   `_size` (count). The next write goes to `(_head + _size) % capacity`. Nothing is ever inserted or
   deleted, only overwritten.
3. **Wrap the write.** When `_size == capacity`, the write lands on `_head`, which is exactly the
   oldest item — return it as `value` and advance `head = (head + 1) % capacity`.
4. **`dump` is a loop, not a slice.** `[self._slots[(self._head + i) % cap] for i in range(size)]`
   is correct for every head position; slicing works only when the head is 0.
5. **One `main`, three classes.** Dispatch on the mode to a class with the same method names
   (`put`/`get`/`peek`/`dump`), or keep per-mode op tables. Duplicating the script reader three
   times is the thing the mark scheme penalises.
6. **Buffer the output.** Collect strings, print at the end, so a late error leaves stdout empty.

## Fixtures

`fixtures/ops-stack.txt`, `fixtures/ops-queue.txt` and `fixtures/ops-ring.txt` each exercise fills,
drains and a wrap. The ring fixture ends with a `dump` you can check by hand in ten seconds.

## The professional detail

The ring buffer is the structure you will use most often without calling it that: a rolling window of
latencies, a last-N-lines buffer, a bounded retry queue, a circular log. Its virtue is that memory is
fixed at construction and the oldest data leaves by itself — which is exactly the guarantee you want
when the alternative is a list that grows until the container dies.
