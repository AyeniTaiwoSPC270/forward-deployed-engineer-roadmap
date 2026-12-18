# Unions, narrowing, and exhaustive checks

> A union says "one of these". Narrowing is the compiler following your `if` and rewriting the type inside each branch. When it works it is magic; when it fails, it is because the guard told it less than you assumed.

## A union is a set of possibilities

```ts
type Result =
  | { ok: true; value: Order }
  | { ok: false; error: string };

function render(r: Result) {
  if (r.ok) {
    return formatOrder(r.value);    // r is the ok branch
  }
  return r.error;                   // r is the error branch
}
```

The discriminator (`ok`) is a literal type, so the check eliminates one member. This is a **discriminated union**, and it is the workhorse of typed application code: instead of `{ value?: Order; error?: string }` — four states, two of them impossible — you have exactly two.

## What narrows, and what does not

Narrowing happens by control flow. A guard narrows only if the compiler can see the relation between the check and the variable.

| Guard | Narrows | Note |
|---|---|---|
| `typeof x === "string"` | to `string` | works on primitives; `typeof null` is `"object"` |
| `x === null`, `x !== undefined` | removes those | `x == null` removes both |
| `x === "draft"` | to the literal | only with a literal type in the union |
| `"error" in x` | to members with that property | |
| `Array.isArray(x)` | to `T[]` | |
| `x instanceof Date` | to `Date` | classes only |
| `if (x)` | removes falsy | **`0` and `""` are falsy** — a common bug with ids |
| `switch (x.kind)` + `case` | per branch | |

And what does not:

```ts
function isOrder(x: unknown): boolean { return typeof x === "object" && x !== null; }
const o: unknown = get();
if (isOrder(o)) {
  o.total;      // error: `boolean` carries no information
}
```

A predicate returning `boolean` narrows nothing. It must be a **type predicate**:

```ts
function isOrder(x: unknown): x is Order {
  return typeof x === "object" && x !== null && "id" in x && "total" in x;
}
```

Now the branch is typed. The predicate is a claim the compiler takes on trust — it does not verify the body — so a wrong predicate is worse than `any`, because it is invisible. This is the one place where honesty in the implementation is entirely on you, and it is worth a test per predicate.

## Narrowing is per-variable and per-scope

```ts
const maybe: string | null = read();

if (maybe !== null) {
  setTimeout(() => console.log(maybe.length));   // error under strict: narrowed in outer scope
}
```

For a `const` the narrowing survives into the callback; for a `let` it does not, because it could be reassigned. The workaround is a local `const` copy before the closure:

```ts
const value = maybe;
if (value !== null) setTimeout(() => value.length);
```

Closures, `let`, and mutation are where "why did it forget?" comes from. Narrowing facts are invalidated by assignment to the variable.

## Exhaustiveness

The point of a discriminated union is that adding a member should break every place that must handle it. To get that, end the switch with a `never` check:

```ts
type Shape =
  | { kind: "circle"; r: number }
  | { kind: "square"; s: number };

function area(shape: Shape): number {
  switch (shape.kind) {
    case "circle": return Math.PI * shape.r ** 2;
    case "square": return shape.s ** 2;
    default: {
      const unreachable: never = shape;   // error when a new member appears
      return unreachable;
    }
  }
}
```

When someone adds `{ kind: "triangle" }`, the `never` assignment fails to compile and points at the exact function that forgot about triangles. This is the cheapest safety net in the language. It is also why `default: throw new Error("unhandled")` is worse: it compiles, and fails in production instead.

## Assertion functions

A guard returns a value; an **assertion function** narrows the argument itself:

```ts
function assertDefined<T>(v: T, what: string): asserts v is NonNullable<T> {
  if (v === null || v === undefined) throw new Error(`${what} is missing`);
}

function render(order: Order | null) {
  assertDefined(order, "order");
  order.total;      // Order
}
```

The compiler only accepts this if the function is declared (not arrow-assigned) and every return path either throws or the assertion holds. It is the right tool for "fail fast at the top of a function".

## Control-flow analysis is conservative on purpose

`strictNullChecks` forces the question at the point of use. When you find yourself writing `!` because "it cannot be null here", the answer is almost always one of:

1. narrow earlier and pass a non-nullable value;
2. make the type reflect the truth (`order: Order | null` because it can be);
3. assert with a message (`assertDefined`) so a failure names the thing.

`!` erases the question without answering it. `as` does the same with a wider blast radius.

## Narrowing and generics

Generic values do not narrow by property checks in the same way; `T extends { kind: "a" } | { kind: "b" }` narrows inside a switch only if `T` is constrained to the union. If a generic function needs to branch on the shape, constrain the parameter to the union rather than the type parameter:

```ts
function area2<S extends Shape>(s: S) { /* s.kind narrows */ }
```

Chapter 4 covers when this is needed. For now: narrowing works on *values* with concrete types, and generics are a way of postponing concreteness.

:::practice "Make the compiler find your bugs"
1. Model a `Request` as a union of `loading`, `success`, `error`. Render each. Add a fourth state and fix only what the compiler flags — count the sites.
2. Replace a `boolean` predicate with `x is T` and confirm a property access compiles only inside the branch.
3. Write a `switch` over a union with a `never` default, then delete a `case`. Read the error.
4. Take a `let` narrowed inside an `if` and use it inside a callback. Explain the error, then fix it with a `const` copy.
:::

Narrowing is where TypeScript earns its keep day to day: it turns "one of these" into code that handles each one, and a `never` check makes forgetting a member a compile error rather than a `undefined` in production.

:::resources
WATCH | Unions, narrowing, and exhaustive checks — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+unions+narrowing+exhaustive+checks | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
