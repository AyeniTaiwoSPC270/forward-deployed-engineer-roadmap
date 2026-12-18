# Lab 1 — Set algebra, and an identity checker that can say no

**4 hours · 32 hidden tests · pass 70**

## Goal

Build `sets.py`, a command-line set calculator that performs the five set operations, reports subset and power set, and — this is the part that matters — **checks a claimed identity by searching for a counterexample**, over every pair of subsets of the input universe.

The identity checker is the point of the lab. Writing it is easy; writing it so that it reports `holds: false` on a plausible-looking wrong identity, with the pair of sets that breaks it, is the exercise. A checker that agrees with everything is worse than no checker.

## Required interface

```
python sets.py <op> <input.json> [identity-name]
```

`input.json` is an object with three lists of scalars:

```json
{"universe": ["a", "b", "c", "d"], "a": ["a", "b"], "b": ["b", "c"]}
```

Every member of `a` and `b` must be in `universe`. Duplicates in the input are meaningless and must collapse. Input order is irrelevant; output order must be **deterministic**: sort values by type name, then by value (`1, 2, 3, 10` stays numeric).

Operations:

| `op` | stdout |
|---|---|
| `union` | `{"op":"union","result":[…]}` — `a ∪ b` |
| `intersection` | `a ∩ b` |
| `difference` | `a \ b`, directional |
| `symmetric` | `a △ b` |
| `complement` | `universe \ a` |
| `subset` | `{"op":"subset","result":true|false}` — is `a ⊆ b` |
| `powerset` | `{"op":"powerset","cardinality":n,"result":[[…],…]}` — all subsets of the **universe**, sorted by length then contents |
| `identity` | `{"op":"identity","name":…,"holds":bool,"counterexample":null|{"a":…,"b":…,"lhs":…,"rhs":…}}` |

Identity names, and the pairs of expressions they compare:

| Name | Left | Right |
|---|---|---|
| `de_morgan_union` | `U \ (A ∪ B)` | `(U \ A) ∩ (U \ B)` |
| `de_morgan_intersection` | `U \ (A ∩ B)` | `(U \ A) ∪ (U \ B)` |
| `difference_via_complement` | `A \ B` | `A ∩ (U \ B)` |
| `symmetric_definition` | `A △ B` | `(A \ B) ∪ (B \ A)` |
| `absorption_union` | `A ∪ (A ∩ B)` | `A` |
| `absorption_intersection` | `A ∩ (A ∪ B)` | `A` |
| `wrong_de_morgan` | `U \ (A ∪ B)` | `(U \ A) ∪ (U \ B)` |
| `wrong_difference` | `A \ B` | `B \ A` |

The last two are wrong on purpose. Your checker must return `holds: false` with a witness where `lhs != rhs`, and the witness's sets must both be subsets of the universe.

**One JSON object per run on stdout, nothing else on stdout.**

## Rules

- Standard library only. `itertools` is allowed and expected.
- The universe may be empty (`[]`), in which case `powerset` returns `[[]]` and `cardinality` 1.
- The identity search enumerates **pairs of subsets**, so it is `(2^|U|)²` comparisons. That is fine for `|U| ≤ 6`; do not try to be clever.
- Exit codes are part of the contract: `0` success, `64` wrong usage, `65` bad input, `70` unknown operation or identity.
- Errors go to stderr as a single line starting `error:`. stdout must stay clean on failure.

## Errors

| Condition | Exit | Example |
|---|---|---|
| missing arguments | 64 | `python sets.py union` |
| unreadable file, invalid JSON, non-object, missing key, non-list, nested member | 65 | `{"universe": ["a"], "a": ["z"], "b": []}` — `z` outside the universe |
| unknown `op`, unknown identity name | 70 | `python sets.py explode input.json` |

Do not raise a traceback for any of these. A customer running a data audit sees `error: "a" has members outside the universe` and knows what to fix; a traceback is a support ticket.

## Acceptance criteria

1. The five operations and `subset` return the mathematically correct sets, deterministically sorted.
2. `powerset` is over the **universe**, not over `a` or `b`, and its `cardinality` equals `2^|U|`.
3. All six true identities return `holds: true`; both wrong identities return `holds: false` with a valid witness.
4. Duplicates collapse and input order never changes the output.
5. Every error code in the table is exact, and stdout is empty on error.
6. Output is a single line of JSON per invocation.

## How it is marked

| Criterion | Marks |
|---|---|
| operations correct and deterministic (12 tests) | 30 |
| powerset, cardinality, empty universe (3 tests) | 10 |
| identity checker: true identities, false identities, valid witness (6 tests) | 30 |
| exit codes and stderr discipline (7 tests) | 20 |
| no crashes, no stray stdout, normalisation under reorder (4 tests) | 10 |

Partial credit is per test. A checker that returns `holds: true` for both wrong identities fails the 30-mark block regardless of everything else, because a checker that cannot say no is not a checker.

## Hint ladder

1. **Sorting.** `sorted({"a", "b"})` works for strings and fails to be numeric for `"10"` versus `"2"`. Sort by `(type(v).__name__, v)`; the tests check `[1,2,3,4]`.
2. **Powerset.** `for r in range(len(U)+1): for combo in combinations(sorted(U), r)`. Do not use bit masks unless the universe is guaranteed to be indexable — it is not, because it is a set.
3. **Identity search.** Iterate over the powerset twice, compare the two expressions, and return on the first mismatch. The witness must contain the values, not the sets, so a test can compare JSON.
4. **Helpers.** Write `norm(values) -> list` once, and have every emit use it. The sorting bugs in submissions are almost always a missing `norm` on one branch.
5. **Complements.** `U \ (A ∪ B)` is `universe - (a | b)`. Writing `(a | b) - universe` is the mistake the `wrong_de_morgan` case is designed to expose.
6. **Exit codes.** Use one `fail(code, message)` that prints to stderr and raises `SystemExit`. Wrapping `main` in `try/except` and returning 1 on any exception is the anti-pattern; each condition has a specified code.

## Fixtures

```
fixtures/universe.json   {"universe": ["a","b","c","d"], "a": ["a","b"], "b": ["b","c"]}
fixtures/disjoint.json   {"universe": ["x","y","z"],       "a": ["x"],       "b": ["y","z"]}
fixtures/numbers.json    {"universe": [1,2,3,4,5],         "a": [1,2,3],     "b": [3,4]}
```

Use them for development. The hidden tests also build their own inputs in temporary directories — including the empty universe and a set with duplicates — so do not hard-code fixture paths or fixture sizes.

## Professional detail

The reason this lab is a command-line tool with exit codes and JSON, rather than a function with asserts, is that you will write this shape again: a **checker** that runs in CI, reports machine-readable results, and distinguishes "the claim is false" (exit 0, `holds: false`) from "I could not run the check" (exit 65). That distinction is the difference between a pipeline that reports a real problem and one that fails for an unrelated reason and gets ignored.

The second professional detail is the counterexample. A report that says "identity does not hold" is an argument; a report that says "with `a = {a, b}` and `b = {b}`, the left side is `{d}` and the right is `{}`" is a proof. Always emit the witness.
