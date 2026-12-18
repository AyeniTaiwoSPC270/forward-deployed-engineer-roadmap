# Generics, inference, and constraints

> A generic is a function from types to types. Written well, it says "I preserve this relationship". Written badly, it is `any` with extra steps and a longer error message.

## The relationship is the point

```ts
function firstBad(xs: any[]): any { return xs[0]; }
function first<T>(xs: T[]): T | undefined { return xs[0]; }
```

`firstBad` loses the relationship between input and output: `firstBad([1,2])` is `any`, so `.toFixed()` compiles and `.toUpperCase()` compiles and one of them throws. `first` preserves it: `first([1,2])` is `number | undefined`.

A type parameter is justified exactly when it appears in **two** positions — usually a parameter and the return — and the caller cares that they match. If `T` appears once, you do not need a generic; you need a concrete type.

```ts
function logIt<T>(x: T): void { console.log(x); }   // T is decorative
function logIt(x: unknown) { console.log(x); }      // same, simpler
```

## Inference

The compiler infers type arguments from the arguments, in this order: from parameter types, then from the contextual return type.

```ts
function pick<T, K extends keyof T>(obj: T, keys: K[]): Pick<T, K> {
  const out = {} as Pick<T, K>;
  for (const k of keys) out[k] = obj[k];
  return out;
}

const user = { id: "u1", email: "a@b.c", role: "admin" as const };
const contact = pick(user, ["id", "email"]);
// { id: string; email: string }
```

`T` is inferred from `user`; `K` from the array literal, constrained to `keyof T`. `"role"` would also be accepted; `"phone"` would not, because `K` cannot leave `keyof T`. Two type parameters, two jobs, and the constraint is what makes the second one useful.

Inference fails in predictable places:

```ts
const xs = [];              // any[] under noImplicitAny errors later
const ys = [1, "a"];        // (string | number)[]
function id<T>(x: T): T { return x; }
const f = id(1);            // 1? no: T is number
```

Literal inference widens by default; `as const` prevents it. `id(1)` gives `number` because widening happens at the call; `id(1 as const)` gives `1`.

## Constraints

`T extends X` means "T must be assignable to X", and inside the function `T` has at least `X`'s shape.

```ts
function byId<T extends { id: string }>(items: T[]): Map<string, T> {
  return new Map(items.map(i => [i.id, i]));
}
```

Without the constraint, `i.id` is an error. With it, the compiler knows every `T` has `id`, and the return type keeps the full element type — `Map<string, Customer>`, not `Map<string, { id: string }>`.

`keyof` and indexed access turn objects into types:

```ts
type Keys = keyof { a: 1; b: 2 };      // "a" | "b"
type Values = { a: 1; b: 2 }["a" | "b"];  // 1 | 2
```

Together with constraints they produce the standard library's signatures: `Pick<T, K extends keyof T>`, `Record<K extends keyof any, V>`, `Omit<T, K extends keyof any>`.

## Defaults and multiple parameters

```ts
type ApiResponse<T, E = string> = { data: T } | { error: E };
```

Defaults let the common case be short without losing the ability to be specific. Order matters: required parameters first, defaulted last.

## When inference needs help

Three recurring situations:

1. **Empty collections.** `const xs: Order[] = []` — annotate the variable, not the call.
2. **Callbacks whose parameter type comes from the generic.** `map` works because `Array<T>.map<U>` has `U` only in the return; the callback parameter is already typed by `T`. When a library takes a generic callback, the contextual type usually supplies it.
3. **Unions collapsing a relationship.** `pick(user, keys)` where `keys: string[]` loses the literal keys. Either `as const` the array or type it `Array<keyof typeof user>`.

A helper worth memorising for the last case:

```ts
function keysOf<T extends object>(obj: T) {
  return Object.keys(obj) as Array<keyof T>;
}
```

`Object.keys` returns `string[]` because JavaScript objects can have extra keys at runtime. The assertion is the cost of `Object.keys` being honest about that; confine it to one helper.

## Generic components: `extends` for props

In React (chapter 12 of FDE-210) generics appear as component props: `function Select<T>({ items, value, onChange }: SelectProps<T>)`. The pattern is the same: `T` ties `items[i]` to `onChange`'s argument, so a `Select<Customer>` cannot call `onChange` with an `Order`.

Without the generic, `onChange: (v: unknown) => void` forces every caller to narrow. With it, the relationship is checked where the value is produced, which is where the information exists.

## The anti-patterns

- **`T` used once**: drop it.
- **`<T extends any>`**: means `<T>`, and `<T>` usually means "I did not decide".
- **`<T = any>`**: a default that disables checking when inference fails, which is when you most need it.
- **Over-constrained signatures**: `function f<T extends { a: string; b: number; c: boolean }>(x: T)` when the body uses only `a`. Constrain to what you use; the caller's type stays narrower.
- **Generic classes for state**: a class with `T` that is never used in two places is a type parameter with a `this`.

## Reading library types

When a signature looks like noise, expand it from the inside:

```ts
declare function querySelector<E extends Element = Element>(sel: string): E | null;
```

Read: `E` defaults to `Element`; the caller may specify a narrower element; the result may be null. That is why `querySelector<HTMLInputElement>("#email")` gives you `.value` without a cast, and why forgetting the type argument gives you `.value` errors — the compiler cannot know which element the selector matches, and neither can you without checking.

:::practice "Write it twice"
1. Implement `pick` and `groupBy<T, K extends string>(items: T[], key: (t: T) => K): Record<K, T[]>`.
2. Compile `groupBy(orders, o => o.status)` where `status` is a union. Check the result's keys.
3. Write `first` and `last` without generics, then with. List what the non-generic version loses.
4. Take a `Record<string, any>` in your code and replace it with `Record<string, unknown>`. Fix the errors by narrowing at the use.
:::

Generics are not about reuse for its own sake. They are how you state, in the signature, that two positions in a function hold the same type — and that statement is checked at every call site forever.

:::resources
WATCH | Generics, inference, and constraints — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+generics+inference+constraints | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
