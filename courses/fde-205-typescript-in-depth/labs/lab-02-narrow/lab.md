# Lab 2 — Narrowing, step by step

**5 hours · 28 hidden tests · pass 70**

## Goal

Build `narrow.py`: take a declared type and a sequence of guards, and compute the type the compiler believes inside the guarded branch. This is the algorithm behind every `if (typeof x === "string")` you have written, with the union arithmetic made explicit — including the case where a branch is unreachable.

## Required interface

```
python narrow.py <input.json>
```

```json
{"type": <type>, "guards": [<guard>, ...]}
```

stdout, one JSON object:

```json
{"narrowed": <type>, "unreachable": false}
```

`unreachable` is `true` exactly when the narrowed type is `{"kind":"never"}`. No guards means the type is returned unchanged. Exit `0` on success, `64` usage, `65` bad input.

## The type language

Identical to Lab 1: `prim`, `literal`, `object`, `array`, `tuple`, `union`, `intersection`, `function`, `never`, `unknown`, `any`. Validation rules are the same, including `bool` not being a number.

## The guards

| Guard | Meaning |
|---|---|
| `{"kind":"typeof","value":"string"\|"number"\|"boolean"\|"undefined"\|"object"\|"function"}` | `typeof x === value` |
| `{"kind":"equals","value": literal}` | `x === value` |
| `{"kind":"nullish"}` | `x == null` |
| `{"kind":"not-nullish"}` | `x != null` |
| `{"kind":"in","prop":"p"}` | `"p" in x` |
| `{"kind":"discriminant","prop":"kind","value": literal}` | `x.kind === value` |
| `{"kind":"truthy"}` | `if (x)` |
| `{"kind":"array"}` | `Array.isArray(x)` |
| `{"kind":"not","guard": <guard>}` | negation of another guard |

## Semantics

Apply guards left to right. A `union` is handled member by member: members the guard keeps survive, the rest are dropped, and the result is a **normalised** union.

Normalisation: flatten nested unions, remove `never`, deduplicate by canonical JSON (`sort_keys=True`, compact separators), sort by that canonical text, collapse one member to itself, and collapse zero members to `{"kind":"never"}`.

**typeof**

- `prim` matches when its name equals the value, except `"object"` which matches `null` only among primitives (JavaScript's `typeof null === "object"`).
- `literal` matches by family: string literal → `"string"`, number → `"number"`, `true`/`false` → `"boolean"`, `null` → `"object"`.
- `object`, `array`, `tuple` match `"object"`; `function` matches `"function"`; `never` stays `never`.
- `unknown` becomes the named primitive when the name is `string`, `number`, `boolean` or `undefined`; otherwise it is unchanged.
- `any` stays `any`.

**equals** — a member survives when it accepts that literal: the same literal (with `true` distinct from `1`), a `prim` whose family matches, a `union` with an accepting member, `unknown`/`any`.

**nullish / not-nullish** — match `prim null`, `prim undefined` and the literal `null`.

**in** — objects that have the property (required or optional) and intersections with a member that does; everything else is dropped.

**discriminant** — objects whose property type accepts the value via the `equals` rule; intersections if any member matches.

**truthy** — drops `null`, `undefined` and the falsy literals `false`, `0`, `""`; keeps `unknown` and `any`; keeps objects, arrays, functions and truthy primitives.

**array** — keeps `array` and `tuple` only.

**not** — compute the inner narrow first, then take the complement: for a union, the members that did not survive; for a non-union, `never` if the inner guard kept it, and the original type if it dropped it.

## Errors

Missing argument → 64. Unreadable file, invalid JSON, missing `type`, malformed type, `guards` not a list, unknown guard kind, `typeof` value outside the six names, `equals`/`discriminant` without a valid literal, `in`/`discriminant` without a string `prop`, a nested `not` without a guard → 65, message naming the guard index (for example `guards[1]: unknown guard 'regex'`), empty stdout.

## Acceptance criteria

1. `typeof` filtering, including `null` under `"object"` and literal families.
2. `unknown` and `any` behave as specified, not as ordinary unions.
3. Equality, nullishness and truthiness drop exactly the right members.
4. `in` and `discriminant` work on single objects as well as unions; no match gives `never`.
5. `array` keeps arrays and tuples.
6. `not` computes a complement, including the non-union cases.
7. Normalisation: flatten, dedupe, sort, collapse; `unreachable` agrees with `never`.
8. Exact exit codes and empty stdout on failure.

## Marking

typeof 20 · equality/nullish/truthy 20 · in/discriminant/array 15 · not and sequences 20 · normalisation 15 · validation and exit codes 10.

## Hint ladder

1. Flatten the union **before** filtering. A nested union reaching a member-level rule is the first bug in every implementation.
2. Write `keep(member, guard) -> member | None` and let `narrow` own the union loop.
3. Normalise in one place, at the end of each guard. Sorting there makes every later comparison easy.
4. `not` is not "apply the guard and invert the boolean" for a union — it is a set difference on normalised members.
5. Handle `never` at the top of `narrow`: it is already unreachable and every guard keeps it that way.
6. For `unknown`, decide once per guard how it narrows; do not let it fall through to the primitive rules.

## Fixtures

`fixtures/flow.json` — a result union (`ok` with a number, `error` with a message, `null`) narrowed by `not-nullish` and a discriminant of `"error"`. Expected: the error member.

## Professional detail

Narrowing is where TypeScript earns its place in application code: the compiler stops you from reading `.message` on the success branch, and the `never` result is how exhaustiveness checks work. A tool that computes this correctly is also a tool that can explain a surprising error.
