# Programming II: Data Structures & Problem Solving

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 4 (96 hours) |
| **Weeks** | 17–24 · 15 Mar – 9 May 2027 |
| **Prerequisites** | FDE-110 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

FDE interviews are not LeetCode-hard, but every loop has one live-coding round and one "why is this slow?" question. More importantly, real deployments die on complexity: the O(n²) join that worked with 5,000 rows and times out at 5 million. This course builds the reflex of asking *what does this cost as data grows* — with Python, on your own machine, measuring.

The target is **~60 problems**, not 300. Patterns over volume.

## Learning outcomes

1. Read Big-O for loops, nesting and library calls, and measure real timings with `timeit`.
2. Choose the right structure for the job: list, dict, set, deque, heap, tree.
3. Recognise and apply the 8 interview patterns: hashing, two pointers, sliding window, stack, binary search, recursion, BFS/DFS, sorting.
4. Write recursive solutions and convert them to iterative when recursion depth is a risk.
5. Explain a trade-off out loud in 60 seconds with a concrete number in it.
6. Implement a linked list, stack and binary search tree from scratch once — so library behaviour is never magic.

## Weekly plan

| Week | Pattern / topic | Practice (free) | Deliverable |
|---|---|---|---|
| **13** | Big-O, arrays, `timeit`, measuring | NeetCode "Big-O" video · VisuAlgo (visualgo.net) | — |
| **14** | Hashing: dicts/sets, counting, dedupe | NeetCode roadmap **Arrays & Hashing** (6 problems) | `A1` |
| **15** | Two pointers, sliding window | NeetCode **Two Pointers** (5) · **Sliding Window** (4) | `Q1` |
| **16** | Stacks, queues, `deque`, monotonic stack | NeetCode **Stack** (5) | `A2` |
| **17** | Binary search (including "search on answer") | NeetCode **Binary Search** (5) | `Q2` |
| **18** | Sorting, heaps, `heapq`, custom keys | NeetCode **Heap / Priority Queue** (4) | `A3` |
| **19** | Recursion, linked lists, trees, BFS/DFS | NeetCode **Linked List** (4) · **Trees** (6) | `P1` |
| **20** | Review, exam, weak-pattern repair | Redo every problem you failed | `E1` |

**Deload week:** week 17 (6 hours, redo old problems only).

**Problem log:** one row per problem — date, pattern, time taken, solved alone (Y/N), the one insight. By week 20 the log is your DSA revision material and part of `P1`.

## Method: the 25-minute rule for problems

1. **0–5 min:** restate the problem in your own words, write 2 examples including an edge case.
2. **5–15 min:** attempt alone. Write pseudocode first.
3. **15–25 min:** still stuck? Read **only the first hint**.
4. **Past 25 min:** read the solution, then **close it and rewrite from memory**. The rewrite, not the reading, is the learning.
5. **Always:** record the pattern name, not the problem name.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 15 | W14 | W14 Sun | 6 hashing problems + a written complexity note per solution |
| `Q1` | Quiz | 10 | W15 | W15 Fri | 10 complexity + pattern-identification questions |
| `A2` | Assignment | 15 | W16 | W16 Sun | Implement `Stack`, `Queue`, and a bracket validator from scratch |
| `Q2` | Quiz | 10 | W17 | W17 Fri | 8 questions on binary search boundaries and invariants |
| `A3` | Assignment | 15 | W18 | W18 Sun | Top-K stream analyser using `heapq`, with benchmark |
| `P1` | Project | 20 | W16 | W19 Sun | **`linkcheck`** — crawl a list of URLs, detect broken links concurrently, report |
| `E1` | Exam | 15 | W20 | W20 Fri | 90 min, 5 problems, no AI, pattern chosen by you |
| | | **100** | | | |

## Auto-graded tests

`tests/` grades `A2` (data structures) and `P1` (`linkcheck` against a local fixture server — tests run offline).

```bash
pytest tests/ -v
```

## Passing criteria

- ≥70/100, **and**
- `A2` ≥ 11/15 (hand-written structures are the anti-magic gate), **and**
- problem log has ≥ 45 entries with insights, not just names.

## Portfolio artefact

**`linkcheck`** — concurrent URL checker with a clean report. It is the first artefact that looks like engineering rather than coursework: concurrency, error handling, a CLI, tests.

## Where this shows up later

| Pattern | Reappears in |
|---|---|
| Hashing / counting | FDE-410 data profiling, FDE-430 dedupe before embedding |
| Sliding window | FDE-430 chunking and context windows |
| Heaps / top-K | FDE-360 prioritising incidents, FDE-450 cost reports |
| Trees / BFS | FDE-330 dependency graphs, FDE-440 solution design |
| Complexity | Every "why is the query slow" customer conversation |

## Next

`FDE-140 Technical Communication & Support Writing` — week 25.
