# Lab 4 — A hash table with open addressing and tombstones

**Time:** 5 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 16

## Goal

Build `hashmap.py`: a hash table with **linear probing** and **tombstones**, a fixed hash function,
an explicit load factor, and a resize rule. The tests look at the slots, so you cannot fake it with a
`dict` — the point of the lab is to see why deletion in an open-addressed table needs a third state.

This is the structure behind every Python `dict` and `set`, and the failure mode it prevents —
"the key is there but lookup says no" — is the one that takes a day to find in production.

## Required interface

```bash
python hashmap.py run <ops-file> [--capacity N]
python hashmap.py stats <ops-file> [--capacity N]
```

`--capacity` sets the initial capacity and defaults to 4. It must be a positive integer; otherwise
exit 65.

### `run`

Prints one JSON object per executed line:

```json
{"line": 1, "op": "put", "value": null, "size": 1, "capacity": 4, "probes": 1}
{"line": 2, "op": "get", "value": 7, "size": 1, "capacity": 4, "probes": 1}
```

`capacity` is the capacity **after** the operation, so a `put` that triggers a resize reports the
new capacity. `size` and `probes` are as defined below.

### Operations

| Line | Effect | `value` |
|---|---|---|
| `put <key> <int>` | insert or overwrite | `null` |
| `get <key>` | look up | the stored integer, or `null` if absent |
| `delete <key>` | remove, leaving a tombstone | the removed integer, or `null` |
| `size` | nothing changes | the number of live keys |
| `capacity` | nothing changes | the slot count |
| `dump` | nothing changes | the slots, in index order |

`dump` prints a list of length `capacity` where an empty slot is `null`, a tombstone is the string
`"tombstone"`, and an entry is `{"key": "a", "value": 7}`.

### `stats`

Runs the script without printing per-operation lines and then prints one object:

```json
{"size": 3, "capacity": 8, "tombstones": 1, "max_probes": 4}
```

## The algorithm, exactly

1. **Hash.** FNV-1a over the UTF-8 bytes of the key, 32-bit, then `% capacity`:

   ```python
   def fnv1a(key, capacity):
       h = 0x811C9DC5
       for byte in key.encode("utf-8"):
           h ^= byte
           h = (h * 0x01000193) & 0xFFFFFFFF
       return h % capacity
   ```

2. **Probe.** Linear: `(h + i) % capacity` for `i = 0, 1, 2, …`. `probes` is the number of slots
   examined, counting the final one.
3. **put.** Probe until an empty slot, a tombstone, or the key itself. If the key is found, overwrite
   its value and report the probes used. Otherwise insert at the first tombstone-or-empty slot
   encountered and increase `size` by one.
4. **get.** Probe until an empty slot (absent, return `null`), the key (return its value), or a
   tombstone (keep going).
5. **delete.** Probe as `get` does. On a hit, replace the entry with a tombstone, decrease `size`, and
   return the old value.
6. **Resize.** After a `put` inserts a new key, if `(size + tombstones) * 2 > capacity`, allocate
   `capacity * 2` slots, re-insert every live entry in dump order with the new capacity, and set
   tombstones to zero. Report the new capacity on that line.

The load factor threshold is **strictly greater than 0.5**. With capacity 4, the third insert takes
`size` to 3, `3 * 2 = 6 > 4`, so it resizes to 8.

## Why tombstones

If `delete` emptied the slot, a probe for a later key in the same cluster would stop at that hole and
report "absent" for a key that is present. The tombstone says "this was occupied; keep probing" and
is reusable by the next insert that passes through. The cost is that tombstones still occupy the
table until a resize clears them, which is why the resize condition counts them.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON lines on stdout |
| malformed line (arity, non-integer value) | 71 | `hashmap: line <n>: <reason>` on stderr |
| unknown op | 71 | `hashmap: line <n>: unknown op: <op>` on stderr |
| `--capacity` not a positive integer | 65 | one line on stderr |
| missing file | 65 | `hashmap: no such file: <path>` on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

A missing key is not an error: `get` and `delete` return `null` with exit 0. Stdout stays empty when
the exit code is not 0.

## Acceptance criteria

1. `put` then `get` returns the value; `get` of an absent key returns `null`.
2. `put` of an existing key overwrites and does not change `size`.
3. `delete` returns the old value, and a later `get` returns `null`.
4. `dump` shows `null` for empty slots, `"tombstone"` after a delete, and entries with keys.
5. Three inserts at capacity 4 resize to 8; a fourth insert stays at 8.
6. A key inserted after a delete into the same cluster is found by `get`.
7. `probes` is 1 for a key in its home slot and greater than 1 for a collision.
8. `stats` reports the final size, capacity, tombstone count and the largest probe count seen.
9. Two keys that hash to the same slot are both retrievable.
10. The structure has an explicit slot list of length `capacity` — no `dict` or `set` inside.

## How it is marked

| Criterion | Points |
|---|---|
| `put` / `get` / `delete` semantics and `size` bookkeeping | 25 |
| Tombstone behaviour: probe past it, reuse it, count it | 25 |
| Resize rule and rehash without losing entries | 20 |
| `probes` accuracy and `dump` slot shape | 15 |
| Errors and exit codes | 10 |
| Structure and naming | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Three slot states need three representations.** `None` for empty, a sentinel object for a
   tombstone, `(key, value)` for an entry. Using `None` for both empty and deleted is the bug the
   lab is about.
2. **Probe count is a counter inside the loop.** Increment on every slot examined, including the one
   that matches or is empty.
3. **Find the slot once.** Write `_locate(key)` returning `(index, found)` where `index` is the
   matching slot or the first reusable one. `put`, `get` and `delete` all use it, differing only in
   what they do with the result — and `probes` comes back with it.
4. **Rehash from the live entries, not the slots.** Build a list of `(key, value)` pairs in slot
   order, allocate the new list, and put each one back with the new capacity. Copying slots at the
   same indices is wrong: `h % 8` is not `h % 4`.
5. **Resize after inserting, not before.** Inserting into a full table first and resizing second
   means one insert has no free slot; check the condition after the size change.
6. **`stats` is the same pass with a different printer.** Reuse `run` and collect the counters; do not
   write a second parser.

## Fixtures

`fixtures/ops-collide.txt` is a 20-line script with deliberate collisions at capacity 4, two deletes
and a re-insert, so you can watch a tombstone be reused. `fixtures/keys.txt` lists 40 keys for the
load-factor experiment.

## The professional detail

Python's `dict` is a compact open-addressed table with a different scheme again (perturbation
probing, and a dense entry array with a sparse index), but the constraints are the same: a load
factor around two-thirds, a probe sequence that terminates, and a deletion strategy that never breaks
the probe chain. The `stats` command in this lab is the diagnostic you would add before choosing a
capacity for a hot table: probe counts, tombstone ratio, and whether a resize is due.
