# Lab 5 — Three sorts, counted

**Time:** 5 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 16

## Goal

Build `sorts.py`: insertion sort, merge sort and quicksort over records of `(value, tag)`, each one
instrumented with comparison and move counts, and each one required to agree with Python's `sorted`
on the values. The tags are how the lab tests **stability** — the property that decides whether a
sort is usable for "sort by date, keep the original order within a date".

You are not allowed to call `sorted` or `list.sort` anywhere in the implementations. The reference
is `sorted`, the thing you write is the sort.

## Required interface

```bash
python sorts.py insertion <file>
python sorts.py merge <file>
python sorts.py quick <file>
python sorts.py compare <file>
```

### The input file

One record per line: an integer, whitespace, a tag. A tag is a non-empty run of non-whitespace
characters. Blank lines and lines starting with `#` are skipped.

```
# month, transaction id
30 jan
10 mar
30 feb
10 jan
```

### The output

One JSON object per command, `compare` prints three (insertion, merge, quick, in that order):

```json
{"algo": "merge", "n": 4, "comparisons": 4, "moves": 8, "values": [10, 10, 30, 30],
 "tags": ["mar", "jan", "jan", "feb"]}
```

- `values` and `tags` are parallel lists in sorted order, ascending by value.
- `comparisons` counts every comparison of two record values made by the algorithm.
- `moves` counts every record written to a list (copies into a merge buffer, shifts in insertion
  sort, swaps in quicksort — a swap is two moves).
- `n` is the number of records, `0` for an empty input, and the sorted lists are then `[]`.

## The three algorithms, exactly

### `insertion` — must be stable

```python
for i in range(1, n):
    current = records[i]
    j = i - 1
    while j >= 0 and compare(records[j], current):   # records[j].value > current.value
        records[j + 1] = records[j]                   # one move
        j -= 1
    records[j + 1] = current                          # one move
```

The strict `>` is what makes it stable: a record never jumps over an equal one.

### `merge` — must be stable

Top-down merge sort, splitting at `len // 2`, merging with `<=` on the left record:

```python
while left and right:
    if left[0].value <= right[0].value:   # one comparison
        out.append(left.pop(0))           # one move
    else:
        out.append(right.pop(0))          # one move
out.extend(left)                          # one move per remaining item
out.extend(right)
```

`pop(0)` is O(n) and would make the merge quadratic if `left` and `right` were lists; implement the
merge with indices into slices, or with `collections.deque`, and count one move per element appended.

### `quick` — three-way, middle pivot

Sort in place with a Dutch-flag partition: `[< pivot] [== pivot] [> pivot]`, recursing only on the
strictly-less and strictly-greater parts. The pivot is the **value of the middle element** of the
range, `records[(lo + hi) // 2]`, read before partitioning. This variant is not stable and the tests
do not require it to be: only the `values` order is checked for `quick`, and equal values may appear
with their tags in any order.

Counting for `quick`: one comparison per element examined against the pivot; one move per element
written by a swap (two per swap). Selecting the pivot value is not a comparison and is not counted,
because it is a single index read, not a scan.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON on stdout |
| missing file | 65 | `sorts: no such file: <path>` on stderr |
| malformed line (missing tag, non-integer value) | 71 | `sorts: line <n>: <reason>` on stderr |
| unknown command, missing arguments | 2 | `argparse` usage on stderr |

Empty input is not an error: `{"algo": "merge", "n": 0, "comparisons": 0, "moves": 0, "values": [], "tags": []}`.
Stdout stays empty when the exit code is not 0.

## Acceptance criteria

1. All three algorithms produce non-decreasing `values` for every fixture, including duplicates,
   negatives, and a single element.
2. `insertion` and `merge` are stable: equal values keep their input order of tags, matching
   `sorted(records, key=value)` exactly.
3. `merge` on 100 sorted records makes fewer than `n·log2(n)` comparisons, and `quick` on 5,000
   sorted or reversed records makes fewer than `20n` — both are the balanced case, not the quadratic
   one.
4. `insertion` on reversed input makes exactly `n(n−1)/2` comparisons.
5. `insertion` on all-equal input makes `n − 1` comparisons — the `>` versus `>=` distinction.
6. `quick` sorts 5,000 random records in under 3 seconds, and sorted, reversed and all-equal input
   of 5,000 each sort without a `RecursionError` at the default recursion limit.
7. `moves` is at least `n − 1` for non-empty input in `insertion` (one move per placed record, no
   shifts when the input is already ordered) and at least `n` in `merge`; `quick` makes exactly 0
   moves on all-equal input, because the three-way partition has nothing to swap — that zero is the
   evidence the partition is three-way.
8. `compare` prints three JSON lines in the order insertion, merge, quick, agreeing on `values`.
9. No use of `sorted`, `.sort(`, `heapq` or `bisect` in the submission.

## How it is marked

| Criterion | Points |
|---|---|
| Insertion sort: correctness, stability, exact counts on the spec cases | 25 |
| Merge sort: correctness, stability, comparison bound, O(n log n) behaviour | 25 |
| Quicksort: three-way partition, median-of-three, no quadratic blow-up on sorted/equal input | 25 |
| Output shape and `compare` ordering | 10 |
| Errors and exit codes | 10 |
| Structure: one function per algorithm, counting through a helper | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Count where the comparison happens.** Every `if a.value < b.value` and every `while` condition
   that inspects a value is a comparison; increment a counter next to it. A counter that is off by
   one per element is normal on the first attempt — the acceptance criteria pin three exact cases.
2. **Stability is one operator.** `>` in insertion sort, `<=` in merge. Flip either and the tags come
   out wrong on duplicate values, which the fixtures make visible.
3. **`pop(0)` in a merge is the trap.** On 5,000 records it is still fast; on 500,000 it is minutes.
   Use indices: `i`, `j`, append `left[i]` or `right[j]` and advance.
4. **Dutch flag has three indices.** `lt` ends the less region, `gt` starts the greater region, `i`
   walks the unknown region; compare `records[i].value` to the pivot value, swap into the right
   region, and never recurse on the equal block. This is what makes all-equal input O(n).
5. **Read the pivot once.** `pivot = records[(lo + hi) // 2][0]` before the loop: if you read it
   inside the loop after elements have moved, the pivot changes mid-partition and the result is
   quietly wrong.
6. **Recursion depth.** Three-way quicksort on all-equal input does one partition and stops, so
   depth is 1; on sorted input with median-of-three it is balanced. Recursion limit only bites if you
   partition badly, which is exactly what the tests check.

## Fixtures

| File | Contents |
|---|---|
| `fixtures/records.txt` | 12 records with duplicates and a comment line |
| `fixtures/reversed.txt` | 100 records in descending order, for the insertion-sort count |
| `fixtures/equal.txt` | 50 records all with value 1, for stability and comparison counts |
| `fixtures/sorted5k.txt` | 5,000 records already in order, for the quicksort depth check |
| `fixtures/random5k.txt` | 5,000 shuffled records, for the timing check |

## The professional detail

The stability question is a requirements question, not a taste one: "most recent order first, then by
customer" is only achievable with a stable sort applied in the right sequence, or with a composite
key. The counting is the other half: a sort that is correct but quadratic passes a function test and
fails on the customer's 400,000-row export, so the counts in the output are what you check before
believing a sort is usable.
