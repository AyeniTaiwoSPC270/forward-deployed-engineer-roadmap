# Conditional types: types that choose

> A conditional type is `if` for types. It is the mechanism behind `ReturnType`, `Awaited`, and half of every library's public API, and it is the point where TypeScript stops being annotations and becomes a small language.

## The syntax and its distributivity

```ts
type IsString<T> = T extends string ? true : false;

type A = IsString<"hello">;   // true
type B = IsString<42>;        // false
```

The naked `T` on the left of `extends` makes the type **distributive**: applied to a union, it distributes over each member.

```ts
type ToArray<T> = T extends unknown ? T[] : never;

type C = ToArray<string | number>;   // string[] | number[]
```

That is usually what you want, and occasionally catastrophic. To stop distribution, wrap both sides in tuples:

```ts
type ToArrayNonDist<T> = [T] extends [unknown] ? T[] : never;

type D = ToArrayNonDist<string | number>;   // (string | number)[]
```

The `[T] extends [X]` idiom is the standard off-switch. Remember it; it appears in every serious type-level codebase.

## `never` and the empty union

```ts
type Elem<T> = T extends Array<infer U> ? U : never;

type E1 = Elem<string[]>;   // string
type E2 = Elem<number>;     // never
```

`never` is the empty union: a type with no values. It disappears in union (`string | never` is `string`) and absorbs in intersection (`string & never` is `never`).

For distributive conditionals, `never` is a trap:

```ts
type Bad<T> = T extends string ? T : never;
type X = Bad<never>;   // never — the union had no members to distribute over
```

If `never` should produce a value, handle it first:

```ts
type Safe<T> = [T] extends [never] ? "none" : T extends string ? T : never;
```

## `extends` is assignability, not equality

```ts
type IsExactlyString<T> = T extends string ? true : false;
type Y = IsExactlyString<"a" | "b">;   // true — a union of literals is assignable to string
```

For exact matching, compare both directions:

```ts
type Equal<A, B> =
  (<T>() => T extends A ? 1 : 2) extends (<T>() => T extends B ? 1 : 2) ? true : false;
```

That function-type trick distinguishes `any`, `unknown`, and unions that mutual assignability would blur. It is what test libraries use to assert types.

## `infer`

`infer` declares a type variable inside a conditional's `extends` clause.

```ts
type Return<T> = T extends (...args: never[]) => infer R ? R : never;
type First<T> = T extends [infer H, ...unknown[]] ? H : never;
type Unwrap<T> = T extends Promise<infer U> ? Unwrap<U> : T;
```

`Unwrap` is recursive, and recursion is how type-level code iterates. The compiler has a depth limit (about 50 for instantiation, 1,000 for tail recursion) and will report "Type instantiation is excessively deep" when you exceed it.

## A real example: `Awaited`

```ts
type MyAwaited<T> =
  T extends null | undefined ? T
  : T extends object & { then(onfulfilled: infer F, ...args: infer _): any }
    ? F extends (value: infer V, ...args: infer _) => any ? MyAwaited<V> : never
  : T;
```

Read it as a decision tree: nullish passes through; thenables unwrap their fulfilled value recursively; everything else is itself. That shape — a chain of `extends` checks with `infer` — is the grammar of type-level code.

## Building overload behaviour in types

```ts
type EventMap = { click: MouseEvent; keydown: KeyboardEvent };

declare function on<K extends keyof EventMap>(
  type: K,
  handler: (e: EventMap[K]) => void,
): void;

on("click", (e) => e.clientX);     // MouseEvent
on("keydown", (e) => e.key);       // KeyboardEvent
```

No conditional type is needed here; a generic key plus indexed access covers it. Conditional types earn their place when the *return* depends on the input's shape.

```ts
type FetchResult<T> = T extends { error: any } ? { ok: false; error: string } : { ok: true; data: T };
```

## Distributive unions for exhaustiveness

```ts
type Shape =
  | { kind: "circle"; r: number }
  | { kind: "square"; s: number };

type Area<S> = S extends { kind: "circle" } ? number : S extends { kind: "square" } ? number : never;
```

Distributing over a discriminated union is the clean way to compute a property per variant, and it breaks loudly when a variant is added — which is the point.

## When conditionals are a mistake

Three signals:

**The type is unreadable.** If a colleague needs ten minutes, it may be worth an interface plus a runtime check instead.

**Errors are inscrutable.** A failed conditional produces messages like "Type 'string' does not satisfy the constraint", pointing at the wrong place. Overloads produce better diagnostics for a similar effect.

**The value is available at runtime.** If you can compute the result with real code, do. Types are for what runs never.

## Debugging a conditional

```ts
type Debug<T> = T;                     // hover to inspect
type Result = Debug<MyComplex<Input>>;
```

Techniques:

- **Hover in the editor** on the alias and its usages.
- **Split the conditional** into intermediate aliases and inspect each.
- **`// @ts-expect-error`** with a deliberate wrong assignment to see the produced type in the message.
- **Type tests** with `expectTypeOf` so the result is asserted, not eyeballed.

```ts
import { expectTypeOf } from "vitest";
expectTypeOf<ToArray<string | number>>().toEqualTypeOf<string[] | number[]>();
```

## A worked example: `DeepPartial`

```ts
type DeepPartial<T> = T extends (infer U)[]
  ? DeepPartial<U>[]
  : T extends object
    ? { [K in keyof T]?: DeepPartial<T[K]> }
    : T;
```

Four lines that handle arrays, objects, and primitives, and that will recurse forever on a self-referential type. The guard for that is a depth parameter:

```ts
type DeepPartial<T, D extends number = 5> = [D] extends [0] ? T : /* ... */;
```

## The mental model

A conditional type is a function from types to types, evaluated at compile time, with pattern matching (`extends ... infer`), branching, and recursion. Write it as you would write a parser: small aliases, one decision per line, and tests for each branch.

:::practice "Write four conditionals"
1. `Nullable<T>` that adds `| null` only when `T` is not already nullish.
2. `ElementType<T>` that extracts the element type of an array, or `never`.
3. `UnionToIntersection<T>` and explain why it works.
4. `DeepReadonly<T>` with a depth guard.
5. Add type tests for each with `expectTypeOf`.
6. Break one with a distributive union and fix it with `[T] extends [X]`.
:::

:::resources
WATCH | Conditional types: types that choose — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+conditional+types+types+choose | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Distributive behaviour is intentional, and `[T] extends [X]` is used where it is not.
- `infer` chains end in a base case, with a recursion depth guard for self-referential types.
- Every conditional alias has a type test asserting the produced type.
:::
