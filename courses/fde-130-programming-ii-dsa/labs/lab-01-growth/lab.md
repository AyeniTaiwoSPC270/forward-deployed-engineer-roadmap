# Lab 1 — Measuring growth instead of guessing

**Time:** 4 hours · **Weight:** 12% of the lab mark · **Due:** Saturday of week 14

## Goal

Build `growth.py`, a tool that counts the operations of six fixed algorithms and classifies their
growth by measuring the counts at increasing input sizes. This is the lab behind every answer you
will give on a performance ticket: not "it feels slow", but "steps grew 4× when n doubled; that is
quadratic".

The six cases are specifications, not suggestions. You write them exactly as described, so that the
step counts are reproducible on any machine, and then you classify them from numbers alone.

## Required interface

```bash
python growth.py count <case> <n>
python growth.py classify <case>
python growth.py table <case>
```

### `count <case> <n>`

Runs the named case at size `n`, counts steps, and prints one JSON object on one line:

```json
{"case": "linear_scan", "n": 400, "steps": 400}
```

### `classify <case>`

Runs the case at a sequence of sizes you choose, measures how the count grows, and prints exactly
one of:

```
constant
logarithmic
linear
quadratic
exponential
```

### `table <case>`

Prints four rows — header plus sizes 100, 200, 400, 800 — as JSON lines:

```json
{"case": "pair_scan", "n": 100, "steps": 4950, "ratio": null}
{"case": "pair_scan", "n": 200, "steps": 19900, "ratio": 4.02}
{"case": "pair_scan", "n": 400, "steps": 79800, "ratio": 4.01}
{"case": "pair_scan", "n": 800, "steps": 319600, "ratio": 4.01}
```

`ratio` is `steps / steps at the previous size` rounded to two decimals, and `null` for the first
row. `fib_naive` uses the sizes 10, 12, 14, 16 instead of 100–800: the counts are exponential, so
the table uses the sizes that keep the run under a second.

## The six cases

Every case increments a step counter once per operation, and only where the table says. The
counter is a `Ticker` object with a `.tick()` method; the specification below states exactly which
line ticks.

| Case | Specification | Steps |
|---|---|---|
| `constant` | take `n` as an argument and do nothing but tick ten times | always 10 |
| `linear_scan` | loop `i` over `range(n)`, ticking each iteration; return the total | `n` |
| `binary_search` | lower-bound search (`lo, hi = 0, n`; while `lo < hi`) for `n`, which is never present; tick once per loop iteration | the number of halvings: `floor(log2(n + 1))` |
| `pair_scan` | `for i in range(n): for j in range(i + 1, n): tick()` | `n(n−1)/2` |
| `bubble` | bubble sort a reversed list `[n, n−1, …, 1]`; tick once per comparison; no early exit | `n(n−1)/2` |
| `fib_naive` | recursive Fibonacci `fib(n)` with `tick()` on every call | `2·fib(n+1) − 1` |

`fib_naive` must be genuinely recursive — writing a loop gives the right answer and the wrong
lesson. `n` above 30 is forbidden; raise a `ValueError` internally and exit 65.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | JSON on stdout |
| unknown case | 64 | `growth: unknown case: <case>` on stderr |
| `n` negative, not an integer, or `fib_naive` with `n > 30` | 65 | one line on stderr |
| missing arguments | 2 | `argparse` usage on stderr |

## Output rules

- One JSON object per line, keys in the order `case`, `n`, `steps` (and `ratio` last in `table`).
- Nothing on stdout when the exit code is not 0.
- `classify` prints the class and nothing else — no counts, no explanation.

## Acceptance criteria

1. `count constant 999` prints `"steps": 10`.
2. `count linear_scan 400`, `count pair_scan 400` and `count bubble 400` match the table exactly.
3. `count fib_naive 0` prints 1, `count fib_naive 10` prints 177, `count fib_naive 12` prints 465.
4. `count binary_search` gives 1, 1, 2, 2, 3, 3, 4 for n = 1, 2, 3, 4, 7, 8, 15, and 9 for
   n = 1000 — the number of halvings, `floor(log2(n + 1))`.
5. `classify` returns the right word for all six cases: constant, logarithmic, linear, quadratic,
   exponential, and quadratic for `bubble`.
6. No wall-clock time is used to classify anything; the decision is made from step counts only.
7. `table` prints exactly four JSON lines with `ratio: null` first.
8. `argparse`, no global mutable state, `main(argv)` returns an int.

## How it is marked

| Criterion | Points |
|---|---|
| Three counting cases exactly right (`linear_scan`, `pair_scan`, `binary_search`) | 20 |
| `bubble` and `fib_naive` correct, including the n ≤ 30 guard | 20 |
| `classify` correct for all six cases | 25 |
| `table` shape, ratios and size policy | 15 |
| Exit codes and stdout discipline | 10 |
| Structure and naming | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v` from the lab directory.

## Hint ladder

1. **Counting is not timing.** `time.perf_counter()` varies by machine and by what else is running;
   a tick is a number you can assert on. That is why every case is specified by its tick placement.
2. **`fib_naive` calls: draw the tree.** `fib(3)` calls `fib(2)` and `fib(1)`; `fib(2)` calls
   `fib(1)` and `fib(0)`. Five calls. The closed form is `2·fib(n+1) − 1`, and checking your counter
   against it for n = 0–12 is the fastest way to trust it.
3. **Classify by slope, not by absolute counts.** `slope = log(steps(4n)/steps(n)) / log 4` gives
   0 for constant, ~0.1 for logarithmic, 1 for linear, 2 for quadratic, and above 3 for exponential.
   Absolute counts tell you nothing about the class; only the way they grow does.
4. **Use more than two sizes.** Two sizes cannot distinguish a constant offset from a slower growth;
   three doublings and the log-log slope are stable.
5. **Pick sizes that keep the run short.** `pair_scan` at 8,000 is 32 million ticks — fine; at 80,000
   it is 3.2 billion — not fine. Choose the largest sizes under a few million steps.
6. **Slope form.** `slope = log(steps(4n)/steps(n)) / log(4)` gives 0 for constant, ~0.05 for
   logarithmic at these sizes, 1 for linear and 2 for quadratic. Exponential is whatever is above 3,
   and also has an enormous ratio.

## Fixtures

`fixtures/sizes.txt` lists the sizes used by `table` for the polynomial cases, one per line. Read it
or hard-code the same numbers; the tests check the output, not the source.

## The professional detail

The reason this lab forbids timing is the reason performance reviews go wrong: two engineers measure
the same function on different laptops, get 40 ms and 90 ms, and argue about the machine. Counting
operations is machine-independent, and the growth rate is what decides whether the next 10× of data
fits. Time the machine once, at the end, to convert steps to seconds — never to decide the complexity.
