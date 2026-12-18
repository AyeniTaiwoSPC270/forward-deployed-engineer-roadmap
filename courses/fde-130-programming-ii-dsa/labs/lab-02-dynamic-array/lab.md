# Lab 2 — The dynamic array, with its capacity on show

**Time:** 4 hours · **Weight:** 12% of the lab mark · **Due:** Saturday of week 15

## Goal

Build `vec.py`, a vector with an explicit capacity that grows by doubling and shrinks by halving,
plus a command-line runner that executes a script of operations and reports the capacity after each
one. Then prove the amortised claim with numbers: n pushes cost O(n) total, because there are only
log₂ n reallocations.

Most engineers use `list` without knowing it has a capacity, that `append` occasionally copies
everything, or that `insert(0, x)` shifts the whole array. This lab makes all three visible in the
output.

## Required interface

```bash
python vec.py run <ops-file>
python vec.py growth <n>
```

### `run <ops-file>`

Reads one operation per line, executes them in order, and prints one JSON object per executed line:

```json
{"line": 1, "op": "push", "value": null, "len": 1, "cap": 1}
{"line": 2, "op": "push", "value": null, "len": 2, "cap": 2}
{"line": 3, "op": "get", "value": 10, "len": 2, "cap": 2}
```

Blank lines and lines starting with `#` are skipped and produce no output; `line` is the 1-based
line number in the file, so skipped lines leave gaps.

### Operations

| Line | Effect | `value` in the output |
|---|---|---|
| `push <v>` | append `v` (an integer) | `null` |
| `pop` | remove and return the last element | the removed integer |
| `get <i>` | read index `i` | the element |
| `set <i> <v>` | replace index `i` with `v` | `null` |
| `insert <i> <v>` | insert `v` so it ends up at index `i` | `null` |
| `delete <i>` | remove index `i`, shifting later elements left | `null` |
| `find <v>` | first index holding `v`, or `-1` | the index |
| `len` | nothing | the current length |
| `cap` | nothing | the current capacity |
| `items` | nothing | the contents as a JSON list |

### `growth <n>`

Pushes `0, 1, …, n−1` and prints one JSON object:

```json
{"n": 1000, "pushes": 1000, "reallocations": 10, "capacity": 1024}
```

`reallocations` counts every capacity change, and `capacity` is the final one.

## Capacity rules

These are the specification. Do not use `list.append` and infer the capacity; keep your own
`_data` list of length `capacity` with a separate `_length`, and copy on resize.

1. Start at `capacity = 1`, `length = 0`.
2. **Grow:** after an append or insert, if `length == capacity`, set `capacity *= 2` and copy the
   elements into a new backing list. Count one reallocation.
3. **Shrink:** after a pop or delete, if `capacity > 1` and `length * 4 <= capacity`, set
   `capacity = max(1, capacity // 2)` and copy. Count one reallocation.
4. Capacity never drops below 1.
5. Indices are 0-based. `insert` allows `0 <= i <= length`; `get`, `set` and `delete` require
   `0 <= i < length`.

The shrink rule is deliberately lazy (a quarter full, not half): shrinking at half would make
push/pop at the boundary reallocate on every operation, which is the classic O(n) per operation bug.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON lines on stdout |
| index out of range, or `pop` on an empty vector | 70 | `vec: index out of range: <i>` (or `vec: empty`) on stderr, no stdout |
| malformed line (wrong arity, non-integer argument) | 71 | `vec: line <n>: <reason>` on stderr, no stdout |
| unknown operation | 71 | `vec: line <n>: unknown op: <op>` on stderr, no stdout |
| missing file, or `growth` with negative `n` | 65 | one line on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

A failing run stops at the first error: nothing is printed to stdout for the whole run, even for
operations that succeeded before the failure. Buffer the output and flush at the end.

## Acceptance criteria

1. Pushing 1,000 values gives `reallocations: 10` and `capacity: 1024`.
2. Pushing 1,024 values gives 10 reallocations and capacity 1,024; the 1,025th push makes it 11.
3. `insert 0 x` on a vector of length 5 puts `x` first, preserves order, and grows when full.
4. `delete 0` shifts everything left; the capacity follows rule 3.
5. `find` returns the first index, `-1` when absent, and works after deletes.
6. `pop` on empty, `get` past the end and `get -1` all exit 70 with no stdout.
7. A malformed line reports its line number and exits 71.
8. The elements are stored in a backing list of length `cap` — the `items` output never shows empty
   slots, but internal capacity is always consistent with `len` and `cap`.

## How it is marked

| Criterion | Points |
|---|---|
| Capacity rules exact: doubling, quarter-full halving, floor of 1 | 25 |
| push/pop/get/set correct | 20 |
| insert/delete shifting and bounds | 20 |
| find, len, cap, items output shape | 15 |
| Error handling: 70, 71, 65, buffered stdout | 15 |
| Structure: a `Vector` class, `main(argv)` | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Two numbers, not one.** `_length` is how many elements exist; `_capacity` is how many slots the
   backing list has. Every bug in this lab comes from using one where the other belongs.
2. **Copy, do not append.** On resize, build `new = [None] * new_capacity`, copy `_data[:length]`
   in, and assign. Appending to the old list is how people accidentally keep a Python `list`'s own
   growth policy instead of yours.
3. **`insert` shifts right, and the direction matters.** Go from the last element down to the
   insertion point: `_data[i + 1] = _data[i]` for `i` descending. Going up overwrites values you
   have not moved yet — the same mistake `delete` makes if it shifts down going up.
4. **Shrink after removal, never before.** Checking `length * 4 <= capacity` before the delete uses
   the old length and halves one operation too early.
5. **Buffer the output.** Collect JSON strings in a list and print at the end; that is the
   mechanical way to satisfy "nothing on stdout when it fails".
6. **`growth` is the proof.** `ceil(log2(n))` reallocations for n pushes, so the total copy work is
   `1 + 2 + 4 + … + n ≈ 2n`. Print the two numbers and the complexity claim is testable.

## Fixtures

`fixtures/ops-basic.txt` is a 14-line script with a comment, a blank line, a delete, an insert at
index 0 and a shrink, so you can check line numbers and capacity in one run.

## The professional detail

The amortised argument is the one to be able to reproduce on a whiteboard: pushing n items costs n
writes plus the copy work of `1 + 2 + 4 + … + n/2 + n < 2n` writes, so O(n) total, O(1) amortised —
even though a single push can cost O(n). The same reasoning is why `list.append` is the right way to
build a list and `xs = xs + [x]` inside a loop is O(n²) with a copy per step.
