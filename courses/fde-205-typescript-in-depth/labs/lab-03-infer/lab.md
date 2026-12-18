# Lab 3 — Inference and constraints

**5 hours · 23 hidden tests · pass 70**

## Goal

Build `infer.py`: given a generic signature and the argument types at a call site, work out the type arguments the compiler would choose, check them against their constraints, and return the substituted return type — or the exact reasons it could not.

`identity<T>(x: T): T` called with a literal is the smallest case. `groupBy<T, K extends string>(items: T[], key: K)` is the one you will actually write.

## Required interface

```
python infer.py <input.json>
```

```json
{
  "signature": {
    "typeParams": [{"name": "T", "constraint": <type> | null}],
    "params": [<type>, ...],
    "returns": <type>
  },
  "args": [<type>, ...]
}
```

stdout, one JSON object:

```json
{"ok": true, "typeArgs": {"T": <type>}, "returnType": <type>, "errors": []}
```

On failure: `"ok": false`, `"returnType": null`, and `"errors"` in the order they were found. Errors are `{"code": <string>, "param": <string|null>}`. Exit `0` for both outcomes — a failed inference is a successful run. Exit `64` usage, `65` bad input.

## The type language

As Lab 1, plus `{"kind":"param","name":"T"}` for a type-parameter reference. Every referenced parameter must be declared in `typeParams`; an undeclared one is invalid input (exit `65`).

## Inference

Unify each parameter pattern with the corresponding argument type. The call is checked for arity **before** any unification.

| Pattern | Rule |
|---|---|
| `param T` | bind `T` to the argument type |
| `object` | the argument must be an object; unify each present property; a missing **required** pattern property is an `argument` error |
| `array` | an array argument unifies with its element type; a tuple argument unifies each item with the element pattern |
| `function` | the argument must be a function of the same arity; unify params pairwise and returns |
| `union` / `intersection` | no inference inside; the argument must be assignable to the pattern |
| anything else | the argument must be assignable to the pattern |

**Binding twice.** If `T` is already bound:

- two literals of the same family widen to that primitive (`"a"` then `"b"` → `string`);
- identical types (canonically) keep the binding;
- types assignable in either direction keep the first binding;
- otherwise: a `conflict` error for that parameter.

**Widening.** A binding that is a literal becomes its primitive at the end, unless the constraint is a literal or a union of literals.

**Constraints.** After widening, each binding must be assignable to its constraint, or a `constraint` error is added. A parameter that never got bound gets `cannot-infer`.

**Return type.** Substitute the bindings into `returns`, recursively. Failure means no return type.

## Error codes

`arity` (param `null`), `argument` (the parameter mentioned by the failing pattern, or `null`), `conflict`, `constraint`, `cannot-infer`.

## Errors (exit 65)

Missing argument, unreadable file, invalid JSON, `signature` not an object, `typeParams` not a list, a type parameter without a name, a duplicate name, an invalid constraint, `params`/`args` not lists, an invalid type anywhere, an undeclared type parameter. Message names the field (`params[1]: unknown kind 'brand'`, `undeclared type parameter 'U'`).

## Acceptance criteria

1. Identity, arrays, tuples, objects and nested objects infer the expected bindings.
2. Literals widen; a literal constraint preserves them; repeated literals widen instead of conflicting.
3. Arity is checked first and reported alone.
4. `argument`, `conflict`, `constraint` and `cannot-infer` are produced in the right situations.
5. The return type is fully substituted, including nested and array positions.
6. Exit codes and empty stdout on failure.

## Marking

Basic inference 20 · objects and tuples 20 · widening and repeated binding 20 · constraints and failures 25 · return substitution and validation 15.

## Hint ladder

1. Write `unify(pattern, arg, bindings)` with no return value; record errors on the bindings object.
2. Keep bindings as canonical JSON internally, so "same type" is a string comparison.
3. Widen at the **end**, not during unification: widening early loses the literal evidence that makes a literal constraint work.
4. Substitution is a separate recursive function over the type; do not rebuild it during inference.
5. Arity before unification. Otherwise the second error hides the first and the test that checks `[{"code":"arity"}]` fails.
6. When a test fails, print the bindings after each parameter. Most bugs are one parameter behind the one you are looking at.

## Fixtures

`fixtures/call.json` — `array<T>` plus `K extends string`, called with a `42` array and the literal `"total"`. Expected: `T` is `number`, `K` is `"total"`, and the return is `{key: "total", items: number[]}`.

## Professional detail

Inference is convenience, not correctness: the annotation is what makes a signature checkable, and inference is what makes it pleasant. Knowing exactly what the compiler can and cannot infer is the difference between a generic API people use and one they fight.
