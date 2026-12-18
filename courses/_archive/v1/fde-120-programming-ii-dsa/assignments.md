# FDE-120 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-120/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each assignment. Here it must also state the **time and space complexity** of every function you write, in your own words. Being able to say why is the whole point of this course.

🧪 Run the suite before submitting:

```bash
cd tests && pytest -v
```

---

## `A1` · Assignment — Arrays, strings, hash maps · 15 pts · set W13 · due W14 Sun

**Do this:** 8 problems in `solutions.py`, each a single function with a provided signature and docstring:

| # | Problem | Target |
|---|---|---|
| 1 | Reverse a list in place | O(n) time, O(1) space |
| 2 | Two-sum (indices) | O(n) |
| 3 | Group anagrams | O(n·k log k) |
| 4 | Most frequent k elements | O(n log k) |
| 5 | Valid parentheses | O(n) |
| 6 | Merge sorted lists | O(n+m) |
| 7 | First non-repeating character | O(n) |
| 8 | Compress runs (`"aaabb"` → `"a3b2"`) | O(n) |

**Requirements:** no `sorted()` where a heap is required; no O(n²) solution where the target says otherwise; each function has a one-line comment naming its complexity.

**Submit:** `A1/solutions.py`, `A1/NOTES.md`.

**Rubric (15):** 8 correctness (tests) · 4 complexity targets met · 3 `NOTES.md` with accurate complexity reasoning.

---

## `Q1` · Quiz — 10 pts · due W15

10 questions: Big-O of common operations, list vs dict vs set, when hashing beats sorting. In `quiz.md`.

---

## `A2` · Assignment — Recursion, sorting, searching · 15 pts · set W15 · due W16 Sun

**Do this:** 6 problems:
1. Binary search (iterative and recursive), with the boundary bug handled.
2. Merge sort from scratch.
3. Quicksort with a random pivot and a stated worst case.
4. Recursive directory walk returning total size (uses a real folder).
5. `flatten()` for arbitrarily nested lists.
6. Memoised Fibonacci + a timing comparison against the naive version.

**Submit:** `A2/solutions.py`, `A2/timings.md` (the Fibonacci comparison, with numbers and a sentence interpreting them), `A2/NOTES.md`.

**Rubric (15):** 7 correctness · 3 quicksort worst-case discussion is accurate · 5 tips/timings and `NOTES.md`.

---

## `Q2` · Quiz — 10 pts · due W17

10 questions: recursion depth, divide and conquer, stability, best/worst/average cases, when binary search applies.

---

## `A3` · Assignment — Trees, graphs, and the right structure · 15 pts · set W17 · due W18 Sun

**Do this:**
1. Implement a binary search tree with insert, search, in-order traversal, and height.
2. Implement BFS and DFS on an adjacency list; return a path between two nodes.
3. Topological sort (Kahn's algorithm) with cycle detection.
4. A "dependency resolver": given `{task: [deps]}`, return a valid execution order or raise on a cycle.
5. Dijkstra on a small weighted graph.

**Submit:** `A3/structures.py`, `A3/NOTES.md` with a table: operation → structure chosen → why.

**Rubric (15):** 8 correctness · 4 the choice table shows real reasoning, not textbook repetition · 3 `NOTES.md`.

---

## `P1` · Project — `linkcheck` v2 (the fast one) · 20 pts · set W18 · due W19 Sun

**Goal:** portfolio artefact **#2** — the same tool as `FDE-110`, rewritten with the right data structures, and measurably faster.

**Do this:** take `linkcheck` and:
1. Deduplicate URLs with a set before checking (and report duplicates found).
2. Use a work queue and a bounded worker pool (`concurrent.futures`) — respect a `--concurrency` flag.
3. Add per-domain rate limiting using a dict of timestamps/deques.
4. Cache results in a JSON file keyed by URL, with `--max-age` to expire.
5. Produce a summary sorted by response time (heap, not full sort, if you want the top 10 only).

**Benchmark:** run against the provided 500-URL fixture and record wall-clock time before and after in `BENCHMARK.md`, with the machine specs.

**Submit:** the project, `BENCHMARK.md`, `P1/NOTES.md`.

**Rubric (20):** 8 correctness and concurrency safety · 5 measured speedup with an honest benchmark · 4 rate limiting and caching correct · 3 README + `NOTES.md`.

**Anti-cheat:** a benchmark you cannot reproduce (no script, no command) scores zero on that row. Ship `bench.py`.

---

## `E1` · Exam — 15 pts · due W20

60 min, closed book, in `quiz.md` §Exam: complexity analysis of 4 snippets, one "choose the structure and justify" question, one short implementation (binary search or BFS) on paper.
