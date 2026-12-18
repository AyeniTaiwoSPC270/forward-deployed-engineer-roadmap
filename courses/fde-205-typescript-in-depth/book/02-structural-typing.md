# Structural typing, and what is assignable

> In Java, a class is a type because of its name. In TypeScript, a type is a set of values, and a value belongs to it because of its shape.

TypeScript is **structurally typed**: `{ id: string }` is satisfied by any object with a compatible `id`, whatever it is called and wherever it was declared. This is what lets you pass a `Customer` to a function that wants an `Entity`, without a shared base class or an `implements` clause.

```ts
interface Entity { id: string }

function logId(e: Entity) { console.log(e.id) }

const order = { id: "o-1", total: 4200 };
logId(order);        // fine: extra properties are allowed
```

The rule for object assignability, informally: for every property `P` that the target requires, the source must have a `P` whose type is assignable to the target's. Extra properties in the source are ignored — except in one case.

## Excess property checks

```ts
interface Point { x: number; y: number }
const p: Point = { x: 1, y: 2, z: 3 };
//                                ~~~~ Object literal may only specify known properties
```

A **fresh** object literal is checked exactly, because a typo in a literal is a bug, not an extension. Assign through a variable and the check disappears:

```ts
const tmp = { x: 1, y: 2, z: 3 };
const p: Point = tmp;       // ok
```

This is not a loophole to exploit; it is the compiler distinguishing "I am constructing a `Point`" from "I am passing something that happens to fit". The same reasoning explains why a function parameter typed `Options` rejects `{ timeoutMs: 5000 }` when the property is `timeout`.

## Optional is not `undefined`

```ts
interface Config { retries?: number }
```

`retries` may be absent. With `exactOptionalPropertyTypes` (off by default, on in this book's config), it may **not** be present with the value `undefined`. The distinction matters when code spreads objects and when serialisers treat `null`, `undefined` and absent differently.

Under `strictNullChecks`, `undefined` is not in `number`'s domain. Reading `config.retries` gives `number | undefined`, so the compiler forces the question: what does "no retries configured" mean? Answering it at the type is cheaper than discovering it in production.

## `readonly`, and how far it reaches

```ts
interface Invoice { readonly id: string; readonly lines: readonly Line[] }
```

`readonly` on a property prevents reassignment through that reference. It is **shallow**: `invoice.lines.push(...)` is an error because the array is `readonly Line[]`, but a `readonly` array of mutable objects still lets you mutate the objects.

`as const` is the literal-level tool:

```ts
const STATUSES = ["draft", "sent", "paid"] as const;
// readonly ["draft", "sent", "paid"]
type Status = (typeof STATUSES)[number];   // "draft" | "sent" | "paid"
```

That two-line pattern is the single most useful idiom in the language: one runtime array, one union type, and they cannot drift.

## Arrays, tuples, and index signatures

- `T[]` / `Array<T>`: any length, every element `T`.
- `[string, number]`: fixed length and positions; `readonly [string, number]` when it should not change.
- `{ [k: string]: T }`: any key allowed, every read is `T` — **including keys that do not exist**. With `noUncheckedIndexedAccess`, reads become `T | undefined`, which is truthful and makes you handle the miss.

Tuples are the right type for "a pair", "a return of two values", and function arguments: `Parameters<typeof f>` is a tuple. They are the wrong type for "a list I happen to know has two items".

## Functions: parameters go one way, returns the other

```ts
type Handler = (e: Event) => void;

const specific = (e: MouseEvent) => { /* ... */ };
const general  = (e: Event) => { /* ... */ };

const a: Handler = specific;   // error under strictFunctionTypes
const b: (e: MouseEvent) => void = general;  // ok
```

Why? A `Handler` promises to accept **any** `Event`. `specific` only knows how to handle a `MouseEvent`; if the caller passes a `KeyboardEvent`, `specific` reads `e.clientX` and gets `undefined`. So parameters are **contravariant**: a function that accepts more can replace one that accepts less. Returns are **covariant**: a function that returns `MouseEvent` can stand in for one returning `Event`.

`strictFunctionTypes` enforces this for function-type properties. Methods (`foo(e: Event): void` in an interface) remain **bivariant** for historical reasons, which is one of the few places the checker is deliberately unsound. Prefer property syntax for callbacks when you care.

## Unions, intersections, and the two extremes

Assignability into a union is easy — match any member. Assignability into an intersection is hard — match all members.

```ts
type A = { a: number };
type B = { b: string };
const both: A & B = { a: 1, b: "x" };
const either: A | B = { a: 1 };      // ok, matches A
```

Two types sit at the edges:

- `never` is the empty set: assignable to everything, and nothing is assignable to it (except `never`).
- `unknown` is the set of all values: everything is assignable to it, and it is assignable to almost nothing.

That is why `never` appears in exhaustiveness checks and `unknown` at boundaries. They are the bottom and top of the assignability lattice, and every narrowing question in chapter 3 is a movement between them.

## `satisfies`: check without widening

```ts
const routes = {
  home: "/",
  invoice: (id: string) => `/invoices/${id}`,
} satisfies Record<string, string | ((id: string) => string)>;
```

`satisfies` validates the value against a type while **keeping the inferred literal type**. `const routes: Record<...>` would widen `home` to `string` and erase the function signature; `satisfies` keeps `"/"` and `(id: string) => string`, so `routes.invoice("1")` is typed and `routes.hom` is an error.

## The mental model

Forget "is it the same type"; ask "is every value of `S` a value of `T`". For objects: required properties present and compatible. For functions: parameters wider, returns narrower. For unions: one member is enough. For intersections: all members required. For literals: exactly that value.

:::practice "Compute before you compile"
For each pair, predict assignable or not, then check:
1. `{ a: number; b?: string }` → `{ a: number }`
2. `{ a: number }` → `{ a: number; b?: string }`
3. `(x: string | number) => void` → `(x: string) => void`
4. `(x: string) => void` → `(x: string | number) => void`
5. `["a", "b"]` (as const) → `string[]`
6. `{ [k: string]: number }` → `{ total: number }`
:::

Structural typing is why TypeScript interoperates with the JavaScript ecosystem, and why two unrelated modules can agree on an interface without importing it. It is also why "the types look the same but do not match" is usually an optional property, a literal widened to `string`, or a function whose parameters point the wrong way.

:::resources
WATCH | Structural typing, and what is assignable — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+structural+typing+assignable | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
