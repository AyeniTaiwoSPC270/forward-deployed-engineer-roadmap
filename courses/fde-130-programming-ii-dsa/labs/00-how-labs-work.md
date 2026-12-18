# How this lab manual works

> Eight labs, one per week, each judged by tests you cannot argue with and by counts you cannot fake.

## The shape of a lab

```
lab-05-sorts/
  lab.md            the specification, the rubric and a hint ladder
  solution/         the reference answer
  tests/            the hidden acceptance tests
  fixtures/         input files the tests and you both use
  submission/       you create this; it is what gets marked
```

Every lab is a command-line tool with a written contract: the file to create, the arguments, the
JSON on stdout, and the exit codes. That is the same amount of information a customer gives you on a
Monday and rather more than a ticket usually contains.

There is no `starter/` in this lab manual. You have written Python for nine weeks; the interface is
enough.

## The loop

```bash
cd lab-05-sorts
mkdir -p submission
# write submission/sorts.py
python -m pytest tests/ -v
```

Read `lab.md` first, `tests/` never — until you have used the hint ladder twice and can say out loud
what you think the failing assertion wants. The tests are the contract; reading them first turns the
lab into transcription.

Copy `solution/` only after your tests are green, or after an hour of being genuinely stuck. Then
diff it against yours and write one sentence on what the reference does differently. In this course
that sentence is usually about counting, not about correctness: both versions sort, only one of them
knows what it cost.

## The order

| Lab | What you build | The skill it proves | Hours |
|---|---|---|---|
| 1 — Growth | count the steps of six algorithms, classify their growth | measuring instead of guessing | 4 |
| 2 — Dynamic array | a vector with explicit capacity, doubling and halving | amortised cost, resize rules | 4 |
| 3 — Buffers | stack, queue and a ring buffer that overwrites | the right container for the access pattern | 4 |
| 4 — Hashmap | open addressing, linear probing, tombstones, load factor | why deletion needs a third state | 5 |
| 5 — Sorts | insertion, merge and three-way quicksort, instrumented | stability, comparison counts, worst cases | 5 |
| 6 — Trees | BST with a real delete, and a size-k heap | the three delete cases and streaming top-k | 5 |
| 7 — Graphs | BFS, DFS, Dijkstra, topological sort, cycle detection | traversal with deterministic order | 5 |
| 8 — Autocomplete | a trie, Levenshtein distance, ranking rules | two structures and a product decision | 6 |

Labs 2, 4 and 6 build a structure; labs 1, 5 and 7 measure or traverse one; lab 3 is the lesson about
choosing; lab 8 is the capstone where the choice has to be justified. By lab 8 the loop — read the
contract, count the cost, write the tests' expectations down by hand, then code — should be automatic.

## Marking

Each lab is marked out of 100 by the hidden tests plus the rubric in its `lab.md`; the pass mark is
70. Labs are 40% of the course mark. The tests check behaviour — stdout, files, exit codes, and in
several labs exact counts — never the shape of your code, so a different design that meets the
contract passes.

Exact counts are deliberately part of the contract in labs 1, 2, 4 and 5. They are the only way a
test can see whether you counted where the specification said, rather than adding an approximate
counter and hoping.

## What "done" means

Not "the tests pass". Done means:

1. tests pass on a clean `submission/` with no stray files;
2. you can state the complexity of every operation in the tool you built, with the input size it was
   measured at;
3. you deleted `submission/` and rebuilt it from your notes once;
4. you can name the failure the lab was designed to catch — a quadratic scan, an off-by-one in a
   probe, an unstable sort, a lost subtree, a traversal without a visited set — and say what it would
   look like in production.
