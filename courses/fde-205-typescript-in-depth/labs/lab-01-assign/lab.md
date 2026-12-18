# Lab 1 — Assignability, decided

**5 hours · 29 hidden tests · pass 70**

## Goal

Build `assign.py`, the checker every error message in this course comes from: given a source type and a target type as JSON, decide whether a value of the source type can be used where the target is expected, and if not, say **why** and **where**.

This is not a toy. It is the algorithm that produces `Property 'email' is missing in type ...` in your editor, reduced to the parts that fit in an evening.

## Required interface

```
python assign.py <input.json>
```

```json
{"source": <type>, "target": <type>}
```

stdout, one JSON object:

```json
{"assignable": false, "reason": "object-missing", "path": "$.profile.email"}
```

Exit `0` for any pair that was checked — a refusal is a successful run. Exit `64` on usage, `65` on bad input.

## The type language

| Form | Meaning |
|---|---|
| `{"kind":"prim","name":"string"\|"number"\|"boolean"\|"null"\|"undefined"}` | a primitive |
| `{"kind":"literal","value": any}` | one value; JSON `true`/`1`/`"a"`/`null` |
| `{"kind":"object","props":{"k":{"type":T,"optional":bool}}}` | an object type |
| `{"kind":"array","elem":T}` | `T[]` |
| `{"kind":"tuple","items":[T,...]}` | `[A, B]` |
| `{"kind":"union","members":[T,...]}` | `A \| B` |
| `{"kind":"intersection","members":[T,...]}` | `A & B` |
| `{"kind":"function","params":[T,...],"returns":T,"method":bool}` | a call signature |
| `{"kind":"never"}`, `{"kind":"unknown"}`, `{"kind":"any"}` | the three special types |

`optional` defaults to `false`. `method` defaults to `false`. Python `bool` is an `int`: `true` must never be treated as a number literal.

## The rules

Apply in this order; the first that matches decides.

1. `any` on either side → assignable, reason `any`.
2. Source `never` → assignable, reason `never`.
3. Target `never` → not assignable (unless source is `never`), reason `never`.
4. Target `unknown` → assignable. Source `unknown` → not assignable to anything else, reason `unknown`.
5. Target union → assignable if **one** member accepts the source; else reason `union` at the current path.
6. Source union → assignable only if **every** member is; the first failure's reason and path are returned.
7. Target intersection → every member must accept; source intersection → one member accepting is enough.
8. Primitive to primitive: same name only.
9. Literal to primitive: the literal's family must match (`true` → `boolean`, `1` → `number`).
10. Primitive to literal, or literal to a different literal: refuse, reason `literal`.
11. Target object → source must be an object; each **required** target property must exist and its type must accept the source property. Optional target properties may be absent. Extra source properties are fine (structural typing).
12. Array to array: element checked with path `…[]`. Tuple to array: every element checked against the element type.
13. Tuple to tuple: same length (`tuple-length`), positions checked with path `…[i]`.
14. Function to function: **parameters contravariant** (the target's parameter must be assignable to the source's), returns covariant. Arity must match. If either side is a `method`, parameters are bivariant (either direction passes).
15. Anything else: refuse, reason `primitive`.

`readonly` is not part of this language: TypeScript does not check readonly modifiers for assignability.

## Reasons

`any`, `never`, `unknown`, `primitive`, `literal`, `object`, `object-missing`, `array`, `tuple`, `tuple-length`, `union`, `intersection`, `function`, `function-params`, `function-returns`.

## Paths

A data path into the **value**: `$` at the root, `.key` for a property, `[]` for an array element, `[i]` for a tuple position. Functions use `$()` for both parameter and return failures. Union and intersection failures keep the current path.

## Errors

Missing argument → 64 (usage on stderr, empty stdout). Unreadable file, invalid JSON, a missing `source`/`target`, an unknown `kind`, a primitive name outside the table, an object property without a type, an empty union or intersection, a non-list `params`/`items` → 65 with a message naming the offending field.

## Acceptance criteria

1. Primitives, literals, `never`, `unknown`, `any` behave exactly as the table says.
2. Object checks report `object-missing` with the full property path.
3. Optional properties may be absent; extra properties never fail.
4. Union and intersection follow rules 5–7, including refusal reasons.
5. Arrays and tuples use `[]` and `[i]` paths; tuple length is checked before positions.
6. Functions are contravariant in parameters, covariant in returns, with `method` bivariance.
7. Exit codes and empty stdout on every failure.

## Marking

Specials and primitives 20 · objects 20 · unions and intersections 15 · arrays and tuples 15 · functions 20 · validation and exit codes 10.

## Hint ladder

1. Write `assignable(src, tgt, path) -> (ok, reason, path)` and return the triple everywhere; do not raise for a refusal.
2. Put the order of rules in one `if` chain and keep it in the order above. Half the bugs in this lab are order bugs.
3. Recursion carries the path; only object, array, tuple and function change it.
4. Validate the type document **before** checking, with a separate recursive `check_type`. A malformed type must be exit 65, not a crash inside the algorithm.
5. Test the refusal reason, not just the boolean. A checker that says `false` for the wrong reason will mislead you in every later lab.
6. `json.dumps(..., sort_keys=True, separators=(",", ":"))` gives you a canonical key if you need to deduplicate.

## Fixtures

`fixtures/pair.json` — an order-like object with a literal id and an optional nested email, checked against a wider target. Expected: assignable.

## Professional detail

Every type error you have ever read came out of a function like this one. Writing it once changes how you read diagnostics: you stop asking "why is TypeScript wrong" and start asking "which rule fired, and at which path".
