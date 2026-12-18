# Mapped types: transforming shapes

> A mapped type iterates over the keys of one type and produces another. It is how `Partial`, `Readonly`, `Pick`, and every "derive this type from that type" helper works, and it is the highest-value type-level skill in application code.

## The base form

```ts
type Flags<T> = { [K in keyof T]: boolean };

type User = { name: string; age: number };
type UserFlags = Flags<User>;   // { name: boolean; age: boolean }
```

`keyof T` produces a union of literal keys; `K in ...` iterates; the result is an object type with the same keys.

## The four modifiers

- **`+?` / `?`**: make properties optional.
- **`-?`**: remove optionality.
- **`+readonly` / `readonly`**: add readonly.
- **`-readonly`**: remove it.

```ts
type PartialDeep<T> = T extends object ? { [K in keyof T]?: PartialDeep<T[K]> } : T;

type Required<T> = { [K in keyof T]-?: T[K] };
type Mutable<T> = { -readonly [K in keyof T]: T[K] };
```

`-?` is the important one: `Required<Partial<X>>` is not `X` unless the second step removes optionality *and* undefined from the value type. In `exactOptionalPropertyTypes` mode they differ, which is why the modifier exists.

## Key remapping with `as`

```ts
type Getters<T> = { [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K] };

type UserGetters = Getters<{ name: string }>;   // { getName: () => string }
```

`as` filters as well: return `never` from the key expression to drop a key.

```ts
type OmitByType<T, V> = {
  [K in keyof T as T[K] extends V ? never : K]: T[K];
};

type WithoutFunctions = OmitByType<{ a: string; b: () => void }, Function>;   // { a: string }
```

That pattern — remap to `never` to delete — replaces the older `Exclude` + `Pick` dance and is clearer.

## Working with unions of keys

`keyof` is a union, so `K` in the body is each key in turn.

```ts
type EventHandlers<T> = { [K in keyof T as `on${Capitalize<string & K>}`]?: (value: T[K]) => void };

type Props = { title: string; count: number };
type Handlers = EventHandlers<Props>;
// { onTitle?: (value: string) => void; onCount?: (value: number) => void }
```

Mapped types combined with template literals are how form libraries derive prop types from a data shape.

## Homomorphic mapped types

A mapped type of the form `{ [K in keyof T]: ... }` is **homomorphic**: it preserves modifiers and tuple/array structure.

```ts
type ReadonlyArr<T> = { readonly [K in keyof T]: T[K] };
type R = ReadonlyArr<[string, number]>;   // readonly [string, number]
```

Break the homomorphic shape (`[K in keyof T as ...]`, or a union key) and tuples degrade into objects with numeric keys and `length`. That is why `Omit` on a tuple produces something surprising:

```ts
type OmitTuple = Omit<[string, number], "0">;   // an object with keys "1" and length, not a tuple
```

## A practical set for application code

```ts
type Nullable<T> = { [K in keyof T]: T[K] | null };

type PickByType<T, V> = { [K in keyof T as T[K] extends V ? K : never]: T[K] };

type DeepReadonly<T> = T extends (infer U)[]
  ? readonly DeepReadonly<U>[]
  : T extends object
    ? { readonly [K in keyof T]: DeepReadonly<T[K]> }
    : T;

type SnakeToCamel<S extends string> = S extends `${infer H}_${infer T}`
  ? `${H}${Capitalize<SnakeToCamel<T>>}`
  : S;

type CamelKeys<T> = { [K in keyof T as SnakeToCamel<string & K>]: T[K] };
```

`CamelKeys` is genuinely useful: an API returns `snake_case`, the app wants `camelCase`, and the mapper documents the translation in types rather than in three call sites.

## Mapped types over arbitrary unions

To build an object from a union of literals:

```ts
type Permissions = "read" | "write" | "admin";
type PermissionMap = { [K in Permissions]: boolean };   // { read: boolean; write: boolean; admin: boolean }
```

To build a map of keys to a shared value:

```ts
type Lookup<T extends string, V> = { [K in T]: V };
const cache: Lookup<"user" | "order", unknown> = { user: null, order: null };
```

The second form is how you get exhaustiveness: adding a member to the union breaks every literal until it is handled.

## Keeping values and types in step

A mapped type cannot check that a runtime object matches it. `satisfies` can:

```ts
const routes = { home: "/", orders: "/orders" } as const satisfies Record<RouteName, string>;
```

Then a missing route is a compile error, and `routes.home` is the literal `"/"` rather than `string`.

## Utility types, explained by their definitions

```ts
type Partial<T> = { [K in keyof T]?: T[K] };
type Required<T> = { [K in keyof T]-?: T[K] };
type Readonly<T> = { readonly [K in keyof T]: T[K] };
type Pick<T, K extends keyof T> = { [P in K]: T[P] };
type Record<K extends keyof any, T> = { [P in K]: T };
type Exclude<T, U> = T extends U ? never : T;
type Omit<T, K extends keyof any> = Pick<T, Exclude<keyof T, K>>;
```

Reading the standard library's definitions once is the fastest way to stop being surprised by them. `Omit` distributes badly over unions: `Omit<A | B, "kind">` loses the discrimination. `DistributiveOmit<T, K> = T extends any ? Omit<T, K> : never` fixes it.

## Performance

Mapped types are cheap individually and expensive in aggregate. A `DeepPartial` applied to a 200-key type, instantiated in every file, is seconds off the type-check.

- **Name the type** instead of inlining it at each use, so it is computed once.
- **Avoid deep recursion** on large structures.
- **Check with `tsc --extendedDiagnostics`** for instantiation counts if a build slows.

## A checklist

- Derived types use mapped types rather than hand-copied duplicates.
- New keys flow automatically when the source type changes.
- Key remapping is used to filter, not `Exclude` + `Pick`, where it reads better.
- Type tests cover the derived type for one representative input.

:::practice "Derive, do not duplicate"
1. Write `Nullable<T>`, `PickByType<T, V>`, and `DeepReadonly<T>`.
2. Build `Getters<T>` with key remapping and use it on a data type.
3. Write `CamelKeys<T>` for a snake_case API response.
4. Explain why `Omit` breaks tuples, and fix `Omit<Shape, "kind">` with a distributive version.
5. Add `satisfies` to a config object so a missing key fails the build.
6. Measure `tsc --extendedDiagnostics` before and after naming a deep type.
:::

:::resources
WATCH | Mapped types: transforming shapes — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+mapped+types+transforming+shapes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Derived types come from mapped types, not duplicated declarations.
- Modifiers are added or removed deliberately, with `-?` and `-readonly`.
- Type-level derivations are named, tested, and do not recurse without a bound.
:::
