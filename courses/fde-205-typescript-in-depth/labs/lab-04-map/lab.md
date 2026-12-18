# Lab 4 — Mapped and conditional types, evaluated

**5 hours · 28 hidden tests · pass 70**

## Goal

Build `typemap.py`: a small evaluator for the type operations you use every day but rarely implement — `Partial`, `Required`, `Pick`, `Omit`, `keyof`, indexed access, `Exclude`, and a conditional type. Each operation transforms a type document; a chain of operations is a type-level program, and the output is the type it evaluates to.

## Required interface

```
python typemap.py <input.json>
```

```json
{"type": <type>, "ops": [<op>, ...]}
```

stdout, one JSON object: `{"result": <type>}`. Operations apply **left to right**. No ops returns the type unchanged. Exit `0` ok, `64` usage, `65` bad input.

## The type language

As Lab 1: `prim`, `literal`, `object`, `array`, `tuple`, `union`, `intersection`, `function`, `never`, `unknown`, `any`, `param`. Object properties are `{"type":T,"optional":bool}`.

## The operations

| Op | Input shape | Result |
|---|---|---|
| `{"op":"partial"}` | object | every property `optional: true` |
| `{"op":"required"}` | object | every property `optional: false` |
| `{"op":"pick","keys":["a"]}` | object | only those properties, original order irrelevant |
| `{"op":"omit","keys":["a"]}` | object | every property except those |
| `{"op":"keyof"}` | object | union of literal keys |
| `{"op":"index","key":"a"}` | object or union of objects | the property's type (`A["a"]`) |
| `{"op":"exclude","type":T}` | union or any type | members **not** assignable to `T` |
| `{"op":"conditional","extends":T,"then":A,"else":B}` | any | `A` if the type is assignable to `T`, else `B` |

Details:

- `partial`/`required` on a non-object is an input error.
- `pick` of an absent key is an input error; `omit` of an absent key is not.
- `keyof` of an empty object is `never`; one key is that literal, not a one-member union.
- `index` maps over a union member by member and normalises the result; a missing key on any member is an input error.
- `exclude` on a non-union treats the type as a one-member union, so it either stays or becomes `never`.
- `conditional` is **not distributive**: a union is checked as a whole, so `string | number extends string` is false.
- `conditional` uses the assignability rules of Lab 1, including optional properties and extra properties.

Unions produced by any operation are normalised: flatten, drop `never`, deduplicate by canonical JSON, sort by canonical text, collapse one member.

## Errors

Missing argument → 64. Unreadable file, invalid JSON, missing `type`, malformed type, `ops` not a list, an op that is not an object, an unknown op name, `pick`/`omit` without a list of string keys, `index` without a string key, `exclude` without `type`, `conditional` missing any of `extends`/`then`/`else`, an operation applied to the wrong kind → 65, with the op index in the message (`ops[1]: unknown op 'readonly'`).

## Acceptance criteria

1. `partial` and `required` preserve property types and set optionality exactly.
2. `pick` and `omit` behave on present and absent keys, including the error case.
3. `keyof` collapses one key, and returns `never` for an empty object.
4. `index` works on an object and distributes over a union of objects.
5. `exclude` removes assignable members and returns `never` when all match.
6. `conditional` takes the right branch and does not distribute.
7. Chains apply in order and normalise unions at each step.
8. Exact exit codes and empty stdout on failure.

## Marking

partial/required 15 · pick/omit 20 · keyof/index 20 · exclude 15 · conditional 20 · validation and exit codes 10.

## Hint ladder

1. Each op is `type -> type`. Write them as separate functions and let a loop apply them; the loop is where chains get tested.
2. Normalise after every operation that can produce a union. Sorted output makes `exclude` and tests straightforward.
3. `keyof` unifies three cases (none, one, many) — handle them in `normalize` rather than in `keyof`.
4. Reuse the assignability function from Lab 1 instead of writing a second one; a different answer here and there is a guaranteed test failure.
5. For `conditional`, resist the urge to distribute over unions. The non-distributive case is a test, and it is the one people get wrong.
6. Op validation belongs before the operation runs, with the index in every message.

## Fixtures

`fixtures/record.json` — `keyof` an invoice record, then exclude `"note"` and `"id"`. Expected: the literal `"total"`.

## Professional detail

`keyof`, indexed access and conditional types are how library authors accept "any object with the right shape" without losing the keys. Writing the evaluator once makes `Omit<T, K>` stop being magic and start being a small program you could have written.
