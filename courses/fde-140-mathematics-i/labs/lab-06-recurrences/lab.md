# Lab 6 — Recurrences: solve it, then expand it

**5 hours · 28 hidden tests · pass 70**

## Goal

Build `recurrences.py`, which reads the recurrence `T(n) = a·T(n/b) + n^p` with `T(1) = 1`, classifies it by the master theorem, computes the exact cost for a given n, and prints the per-level work of the recursion tree.

The lab is deliberately narrow: one recurrence shape, exact integer costs, and a classification that has to agree with the arithmetic. It is the tool you use to answer "what happens at ten times the data" without running the code.

## Required interface

```
python recurrences.py <op> <input.json>
```

Every input has `"a"` (integer ≥ 1), `"b"` (integer ≥ 2), `"power"` (number ≥ 0). That is `f(n) = n^power`; `power` may be fractional.

| `op` | Extra input | Output |
|---|---|---|
| `solve` | — | `{"d": log_b a, "case": 1|2|3, "complexity": "…", "a":…, "b":…, "power":…}` |
| `table` | `"n"` (integer ≥ 1) | `{"n":…, "value": T(n), "depth": 0|…}` |
| `levels` | `"levels"` (integer 1…20) | `{"n": b^levels, "costs":[…], "leaves": a^levels, "total": …}` |

`solve` compares `p` with `d = log_b a`: `p < d` → case 1, complexity `n^d`; `p == d` → case 2, `n^d log n`; `p > d` → case 3, `n^p`. Format `d` with up to three decimals and no trailing zeros: `1`, `2`, `0.5`, `1.585`.

`table` uses the recurrence exactly, with integer division: `T(n) = a·T(n // b) + round(n^power)` for `n > 1`, `T(1) = 1`. `depth` is the number of divisions by `b` before reaching 1.

`levels` is the tree for `n = b^levels`: `costs[i]` is the work at level `i` (`a^i · (n / b^i)^power`), `leaves` is `a^levels` (each leaf costing 1), and `total = sum(costs) + leaves`. `total` must equal `table`'s `value` for the same n — the tests check it.

## Rules

- Standard library only.
- Case 2 needs a tolerance: `log_2 4 == 2` exactly, but `log_2 8 == 3.0000000000000004` in floating point. Compare with an epsilon, and still report the corrected `d`.
- `power` may be `0` (constant combine work) and may be fractional (`0.5` for a square-root combine).
- `levels` is capped at 20 to keep the integers printable; more is a refusal, not a hang.
- Exit codes: `0` ok, `64` usage, `65` bad input, `70` unknown op.
- Booleans are not numbers or integers for this contract.

## Errors

| Condition | Exit |
|---|---|
| missing args | 64 |
| `a < 1`, `b < 2`, negative or non-numeric `power`, missing `n`, `n < 1`, `levels` outside 1…20, non-integer where an integer is required | 65 |
| unknown `op` | 70 |

## Acceptance criteria

1. Merge sort `(2,2,1)` is case 2, complexity `n^1 log n`, `d == 1.0`.
2. `(4,2,1)` is case 1 → `n^2`; `(2,2,2)` is case 3 → `n^2`; `(8,2,2)` is case 1 → `n^3`.
3. `(2,4,0)` reports `d == 0.5`, case 1, complexity `n^0.5`.
4. Exact costs: `T(16) = 80` with depth 4 for merge sort; `T(10) = 36` (floor division); `(1,2,0,n=8) → 15`.
5. Levels: `(2,2,1,3)` gives costs `[8,8,8]`, leaves 8, total 32, matching `table` at n = 8.
6. Every exit code exact; stdout empty on error.

## How it is marked

| Criterion | Marks |
|---|---|
| classification, all three cases, fractional exponents (7 tests) | 30 |
| exact costs, base case, floor division, growth (6 tests) | 25 |
| levels, total, leaves, agreement with `table` (5 tests) | 25 |
| validation and exit codes (10 tests) | 20 |

## Hint ladder

1. **Compute `d` in log space.** `math.log(a, b)` is `log_b a`; compare against `power` with `abs(...) <= 1e-9` for case 2, not `==`.
2. **Formatting.** `f"{x:.3f}".rstrip("0").rstrip(".")` gives `1`, `0.5`, `1.585`. Without the strip, `n^0.500` fails the string comparison.
3. **Exact cost.** Recursion is fine for n up to a few thousand; each level divides by `b`, so the depth is `log_b n`. Round `n ** power` with `int(round(...))` — a float `3.999999` must become 4, not 3.
4. **Depth.** Count divisions with a loop, not with `math.log`, which is off by one at exact powers in floating point.
5. **Levels.** Node count at level `i` is `a^i`; the subproblem size is `n // b^i`; do not recompute `n` at each level from the previous size with integer division — it drifts. Compute both from `i`.
6. **Total.** Add the leaves. A tree of 3 levels with a=2 has 8 leaves, each costing 1 — leaving them out gives 24 instead of 32, and the `table` cross-check catches it.

## Fixtures

```
fixtures/merge.json   {"a":2,"b":2,"power":1}
fixtures/quad.json    {"a":4,"b":2,"power":1}
fixtures/combine.json {"a":2,"b":2,"power":2}
fixtures/cost16.json  {"a":2,"b":2,"power":1,"n":16}
fixtures/levels.json  {"a":2,"b":2,"power":1,"levels":3}
```

## Professional detail

The deliverable is a sentence you can put in a design review: "the recursion is `a=2, b=2, f(n)=n`, so `Θ(n log n)`; at 10⁶ rows that is about 20 million steps". The lab makes that sentence checkable — the classification, the constant from the exact table, and the per-level shape all agree, or the report is wrong.

The cross-check between `table` and `levels` is the professional habit worth keeping: two computations of the same quantity, one recursive and one closed-form, agreeing. When they disagree, the bug is in your understanding of the recurrence, not in the machine.
