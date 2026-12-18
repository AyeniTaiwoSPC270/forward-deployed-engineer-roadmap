# Lab 8 — Autocomplete: a trie, a distance, and a tie-break rule

**Time:** 6 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 18

## Goal

Build `autocomplete.py`, the capstone of this course: a search box backend that reads a weighted word
list, suggests completions for a prefix, and corrects a misspelling to the closest known word. The
two structures of the last three chapters meet here — a trie for prefix lookup, and Levenshtein
distance for correction — plus the ranking rules that decide what a user actually sees.

The same command is what you would ship as a small internal service: without a network, without a
dependency, and with its costs countable.

## Required interface

```bash
python autocomplete.py suggest <prefix> <words-file> [--limit N]
python autocomplete.py correct <word> <words-file> [--limit N] [--max-distance D]
python autocomplete.py bench <words-file>
```

`--limit` defaults to 5 and must be a positive integer. `--max-distance` defaults to 2 and must be a
non-negative integer.

### The words file

One entry per line: `word [count]`. `count` is a positive integer and defaults to `1`. Blank lines and
`#` comments are skipped. A word repeated on several lines has its counts **summed**. Words are
**lower-cased** on load, so `Router` and `router` are the same entry.

```
# product catalogue
router 40
routing 12
route 55
switch 30
```

### `suggest <prefix>`

Prints one JSON object:

```json
{"query": "rou", "limit": 5, "matches": [
  {"word": "route", "count": 55},
  {"word": "router", "count": 40},
  {"word": "routing", "count": 12}
]}
```

- Matches are words that **start with** the prefix, case-insensitively.
- Order: `count` descending, then word ascending — a total order, so the output is unique.
- At most `limit` matches; an empty prefix matches every word.
- No match is an empty list, exit 0.

### `correct <word>`

Prints one JSON object:

```json
{"query": "routr", "limit": 3, "max_distance": 2, "matches": [
  {"word": "router", "count": 40, "distance": 1},
  {"word": "route", "count": 55, "distance": 2}
]}
```

- Candidates are words whose Levenshtein distance to the query is at most `max_distance`.
- Order: distance ascending, then count descending, then word ascending.
- An exact match has distance 0 and is therefore first.
- At most `limit` matches.

### `bench <words-file>`

Prints one JSON object describing the index, so the structure is visible:

```json
{"words": 4, "nodes": 12, "max_depth": 7, "prefixes_indexed": 12}
```

- `words` is the number of distinct words after merging duplicates.
- `nodes` is the number of trie nodes, excluding the root.
- `max_depth` is the length of the longest word.
- `prefixes_indexed` is the number of distinct non-empty prefixes of all words.

## The algorithms

### Trie

A node is a dict of character → child, plus a `count` for the end of a word (0 when no word ends
there). Insert walks the characters; `suggest` walks the prefix, then enumerates the subtree. Do not
sort or scan the whole word list in `suggest` — the point is that the work is proportional to the
prefix length plus the matches.

### Levenshtein distance

Two-row dynamic programming, `d[i][j]` = edits to turn the first `i` characters of `a` into the first
`j` of `b`:

- `d[i][0] = d[0][j] = i, j`
- equal characters: `d[i][j] = d[i-1][j-1]`
- otherwise: `1 + min(d[i-1][j], d[i][j-1], d[i-1][j-1])`

Space is O(len(b)), time O(len(a) · len(b)). A word whose length differs from the query by more than
`max_distance` cannot be within the bound; skipping those comparisons is worth doing.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON on stdout |
| malformed line (non-integer or non-positive count, more than two fields) | 71 | `autocomplete: line <n>: <reason>` on stderr |
| missing file | 65 | `autocomplete: no such file: <path>` on stderr |
| `--limit` not positive, `--max-distance` negative or non-integer | 65 | one line on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

Stdout stays empty when the exit code is not 0. An empty words file is valid: `suggest` returns
`{"query": ..., "limit": ..., "matches": []}` and `bench` reports zeros.

## Acceptance criteria

1. `suggest` returns only words with the prefix, in count-descending/word-ascending order.
2. `suggest` respects `--limit`, including `--limit 1`.
3. An empty prefix returns the globally top-ranked words.
4. `correct` returns distance 0 for an exact word, then distance 1, then 2, in that order.
5. `correct` respects `--max-distance 0` (exact only) and `--max-distance 1`.
6. Ties at equal distance are broken by count, then alphabetically.
7. `bench` node counts are exact for a small, hand-checkable file — for words `ab`, `abc`, the trie
   has 3 nodes and `max_depth` 3.
8. Duplicate word lines are summed; mixed case is folded.
9. A catalogue of 50,000 words answers `suggest` and `correct` in under 3 seconds.
10. No third-party libraries; the trie and the distance are written in the submission.

## How it is marked

| Criterion | Points |
|---|---|
| `suggest`: prefix correctness, ranking, limit | 25 |
| `correct`: distance computation, ordering, `max_distance` | 25 |
| `bench`: exact node and depth counts | 15 |
| Loading: duplicate sums, case folding, comments | 10 |
| Errors: 71 / 65, clean stdout | 15 |
| Structure: `Trie` class, `edit_distance`, `main(argv)` | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Store the count at the terminal node.** A word can be a prefix of another (`route` and `router`),
   so the terminal marker is a count, not a boolean — 0 means "not a word end".
2. **Rank after collecting, not during.** Collect `(word, count)` from the subtree, then
   `sorted(matches, key=lambda m: (-m[1], m[0]))`, and slice to `limit`. Sorting the matches is fine;
   scanning the word list is not.
3. **Distances can be capped.** The standard optimisation: if `abs(len(a) - len(b)) > max_distance`,
   return `max_distance + 1` without computing. That is both correct and the main speed-up.
4. **Two rows, not a matrix, for the distance.** Keep `prev` and `cur`, swap at the end of each row.
   Allocating an `n × m` matrix for 50,000 words is how this lab runs out of memory.
5. **The tie-break is the test.** Two words at the same distance in insertion order will pass on one
   machine and fail on another; the sort key fixes the output, and the tests check it.
6. **`bench` is a traversal, not arithmetic.** Count nodes while inserting (increment once per newly
   created child), track the maximum depth, and collect prefixes into a set for
   `prefixes_indexed` — do not guess from word lengths.

## Fixtures

| File | Contents |
|---|---|
| `fixtures/words.txt` | 15 catalogue words with counts, one duplicate and one mixed-case entry |
| `fixtures/typos.txt` | queries with known corrections: a transposition, a deletion, an insertion |
| `fixtures/small.txt` | `ab`, `abc` and friends, for the exact `bench` counts |
| `fixtures/large.txt` | 50,000 generated words, for the timing check |

## The professional detail

Autocomplete looks like a toy and behaves like a production system: it is called on every keystroke,
it must return in milliseconds, and its ranking is a product decision that users notice immediately.
This lab gives you the three pieces that matter — an index whose cost depends on the prefix rather
than the corpus, a distance that tolerates typos without a model, and an explicit, testable ranking
rule. The fourth piece, which belongs to the next course, is measuring it under real traffic.
