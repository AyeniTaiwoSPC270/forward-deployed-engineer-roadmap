# Why types, and what they actually check

> `tsc` passes, the build is green, and the invoice goes out with `NaN` in the total. The types checked something — just not that.

TypeScript's compiler never runs your program. It reads it, proves what it can, erases the annotations, and emits JavaScript. Everything that follows in this book is a consequence of that sentence: the type system's only power is to **reject programs**, and its only value is the bugs it rejects before a user finds them.

## Erasure, concretely

```ts
function area(width: number, height: number): number {
  return width * height;
}
```

compiles to

```js
function area(width, height) {
  return width * height;
}
```

The annotations are gone. There is no check at the boundary, no guard in the body. A JavaScript caller — a script tag, a JSON payload, a dependency written in JavaScript — can pass a string, and `"3" * "4"` will quietly be `12` while `"three" * 4` is `NaN`.

This is the first thing to internalise: **TypeScript protects typed code from typed code.** Where your program meets the untyped world — `JSON.parse`, `fetch`, `process.argv`, `localStorage`, a `d.ts`-less package — the types are a claim you wrote down, not a fact the compiler verified.

## Every error is one question

Almost every diagnostic in TypeScript is an instance of:

> Is value `v`, of type `S`, assignable to type `T`?

```ts
const name: string = 42;
//    ~~~~
// Type 'number' is not assignable to type 'string'.
```

The message names the relation. Once you can compute assignability by hand — chapter 2 does it for objects, unions, tuples and functions — error messages stop being cryptic and start being locations.

Three things make an error harder than it looks:

1. **The reported type is not the type you think you have.** Hovering shows the inferred type; inference is often wider than you intended (`{ status: string }`, not `{ status: "ok" }`).
2. **The error is reported at the use, not the cause.** A wrong generic argument in a helper surfaces as an error three calls away.
3. **The types disagree about ownership.** If `S` is missing a property `T` requires, the fix might be in `T`, not in `S`.

## The lies you are allowed to tell

A sound type system would reject every unsafe program. TypeScript is deliberately unsound, because JavaScript is. The escape hatches, in order of how much damage they do:

| Escape | What the compiler does | Cost |
|---|---|---|
| `as T` | believes you | no check at all; a lie that survives review |
| `any` | turns off checking for that value and everything it touches | spreads silently through inference |
| `@ts-ignore` | suppresses the next line | invisible to future readers |
| `@ts-expect-error` | suppresses **and fails** if the error disappears | self-cleaning; the correct tool |
| `!` (non-null) | removes `null` and `undefined` | throws at runtime if you were wrong |
| index signature `[k: string]: T` | any key returns `T` | hides `undefined` |

`as` is not a cast. A cast converts a value; `as` only relabels it. `"hello" as unknown as number` compiles, and then `x.toFixed()` throws. Every `as` is a promise you make to the compiler, and the compiler will hold you to nothing.

The professional version of this table is a rule: **`any` is a bug you have not met yet; `unknown` is the same value with the honesty left in.**

## `unknown` is the boundary type

`unknown` accepts every value and permits almost no operations. That asymmetry is exactly what a boundary needs.

```ts
async function loadUser(id: string): Promise<User> {
  const res = await fetch(`/api/users/${id}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const raw: unknown = await res.json();
  return parseUser(raw);          // the only place that trusts the shape
}
```

`parseUser` is where the claim is checked — by code, at runtime, with a test. Chapter 5 builds one properly. The important part is structural: the untyped value enters as `unknown` and leaves as `User` at exactly one function, so there is exactly one place to audit when the API changes.

Contrast with the common pattern:

```ts
const user = (await res.json()) as User;
```

One line, no check, and every downstream property access is trusted. If the API renames `email` to `emailAddress`, the compiler is silent and the UI shows `undefined`.

## What types cannot check

Types are propositions about shapes and nullability. They say nothing about:

- **values over time** — "balance never goes negative", "an order is shipped once";
- **arithmetic** — `price * quantity` is a `number` even when it is `NaN`;
- **uniqueness** — two `UserId`s with the same string are the same type;
- **ordering** — "`end` is after `start`" (branded types, chapter 5, get you partway);
- **I/O** — whether that file exists, whether the request succeeded;
- **performance** — whether `O(n²)` is too slow.

Those need tests, invariants, database constraints, or runtime validation. A team that believes the compiler covers them writes fewer tests than it needs. The honest split is: **types cover shape and null; tests cover behaviour and values.**

## The economics

A `number` that should have been a union of three literals costs you a `switch` with a `default` that silently does nothing. A `string` that should have been `UserId` costs you the bug where you pass a customer id to a function expecting an order id — both strings, both plausible, wrong at runtime.

The cost of tightening a type is paid once, at the declaration, in a diff a reviewer can read. The cost of a loose type is paid every time someone uses it, in a place the author never sees. That asymmetry is the entire argument for strict mode, and it is why chapter 11 spends its effort on migration rather than on clever types.

:::practice "Three claims, checked"
1. Compile the `area` function and a caller passing `"3"` with `as any`. Run it. Then remove the `as any` and read the error.
2. Take a function you wrote recently that takes an object. Replace one `string` field with a union of the three values it actually takes, and fix the errors. Count how many were real bugs.
3. Find every `as` in a codebase you have access to. For each, write one sentence saying what would happen at runtime if the claim were false. Delete the ones you cannot justify.
:::

A type is a claim. The compiler checks that claims are consistent with each other; it cannot check that they are true of the world. Knowing which of the two you are doing is the difference between using TypeScript and being protected by it.

:::resources
WATCH | Why types, and what they actually check — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+types+they+check | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
