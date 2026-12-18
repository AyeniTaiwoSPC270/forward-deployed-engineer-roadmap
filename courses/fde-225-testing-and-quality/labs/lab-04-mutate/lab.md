# Lab 4 — A mutation engine

**6 hours · 19 hidden tests · pass 70**

## Goal

Build `mutate.py`, a one-file mutation tester: parse a module, produce a deterministic list of single-fault mutants, and report a mutation score. This is the mechanism behind `mutmut` and `pitest`, reduced to the part you can hold in your head.

## Required interface

```
python mutate.py <input.json>
```

Two modes, chosen by the keys present.

**Mutate** — input `{"source": "<python source>"}`:

```json
{
  "count": 3,
  "mutants": [
    {"id": "m-001", "operator": "compare_lt_to_le", "line": 2, "column": 8,
     "source": "def f(x):\n    if x <= 10:\n        return 1\n"}
  ]
}
```

- `mutants` is sorted by `(line, column, operator)`; ids are `m-001`, `m-002`, … in that order.
- Each `source` is the whole module with exactly one mutation, and must compile.
- `line` and `column` are the location of the mutated node in the **original** source.
- Deterministic: the same input yields byte-identical output.

**Score** — input `{"killed": 8, "total": 10}`:

```json
{"score": 0.8, "killed": 8, "total": 10, "verdict": "weak"}
```

`verdict` is `"strong"` for score ≥ 0.9, `"weak"` for ≥ 0.6, otherwise `"poor"`. `total == 0` gives `score: null` and `"verdict": "empty"`.

**Errors** — unparseable source: stderr line `syntax error: <msg>`, stdout `null`, exit 2. Unknown input shape: same, message `invalid input`. Successful runs exit 0.

## Operators

Applied to every matching node, in AST order:

| operator | mutation |
|---|---|
| `compare_lt_to_le`, `compare_le_to_lt`, `compare_gt_to_ge`, `compare_ge_to_gt` | `<` ↔ `<=`, `>` ↔ `>=` |
| `compare_eq_to_ne`, `compare_ne_to_eq` | `==` ↔ `!=` |
| `arith_add_to_sub`, `arith_sub_to_add` | `+` ↔ `-` |
| `arith_mul_to_div` | `*` → `/` |
| `bool_and_to_or`, `bool_or_to_and` | `and` ↔ `or` |
| `const_true_to_false`, `const_false_to_true` | `True` ↔ `False` |
| `const_int_plus_one` | integer literal `n` → `n + 1` |
| `return_none` | `return expr` → `return None` (skip `return None` and bare `return`) |

## What the hidden tests check

- A tiny module produces exactly the expected operator/line pairs.
- Every mutant compiles, differs from the original, and differs in exactly one place (compare the ASTs: one changed node).
- Ordering, ids, and determinism across two runs.
- `and`/`or` and `True`/`False` mutants appear where expected and not elsewhere.
- `return None` is not mutated; `return 0` is.
- Nested functions and comprehensions are visited.
- Score boundaries at 0.6, 0.9, and the empty case.
- Syntax error and invalid input: exit 2, stderr message, stdout `null`.

:::terminal
$ python mutate.py input.json
$ python mutate.py input.json > out.json && python -c "import json;print(json.load(open('out.json'))['count'])"
$ python -m pytest tests/ -q
:::
