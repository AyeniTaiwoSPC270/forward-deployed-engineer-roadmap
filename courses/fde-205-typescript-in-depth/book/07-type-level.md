# Type-level programming, and when to stop

> Conditional types and mapped types make the type system a small functional language. Library authors need it. Application authors need to *read* it, and to know that a type-level program is still a program: it can be slow, unreadable, and wrong.

## Conditional types

```ts
type IsString<T> = T extends string ? true : false;

type A = IsString<"x">;    // true
type B = IsString<42>;     // false
type C = IsString<string | number>;  // boolean
```

The third line is the surprise: when the checked type is a **naked type parameter** and the argument is a union, the conditional distributes over the members — `IsString<string> | IsString<number>` — giving `true | false`, which is `boolean`.

Distribution is a feature (it makes `Exclude` work) and a hazard (it makes `T extends any ? ...` behave unexpectedly). To stop it, wrap both sides in a tuple:

```ts
type IsStringNonDist<T> = [T] extends [string] ? true : false;
type D = IsStringNonDist<string | number>;   // false
```

## `infer`

`infer` introduces a type variable inside a conditional and solves for it:

```ts
type ElementOf<T> = T extends readonly (infer U)[] ? U : never;
type E = ElementOf<readonly string[]>;   // string

type Unwrap<T> = T extends Promise<infer U> ? U : T;
type U1 = Unwrap<Promise<number>>;       // number
```

This is pattern matching on types. The standard library is built from it: `ReturnType`, `Parameters`, `InstanceType`, `Awaited`. Read `ReturnType`:

```ts
type ReturnType<T extends (...args: any) => any> =
  T extends (...args: any) => infer R ? R : any;
```

`Parameters` uses a tuple `infer P` in the parameter position. Once you can read these, most library signatures become legible.

One caveat: a function type with overloads yields the **last** overload's signature, because the conditional matches the implementation signature list from the end. That is rarely what you want; avoid `ReturnType` on overloaded functions.

## Mapped types

A mapped type transforms every property of an object type:

```ts
type MyPartial<T> = { [K in keyof T]?: T[K] };
type MyReadonly<T> = { readonly [K in keyof T]: T[K] };
```

`keyof T` produces the key union; `T[K]` is the indexed access. When the mapping is **homomorphic** (`[K in keyof T]`), modifiers and optionality are preserved by default, and `-?` / `-readonly` remove them:

```ts
type Required<T> = { [K in keyof T]-?: T[K] };
type Mutable<T> = { -readonly [K in keyof T]: T[K] };
```

Key remapping with `as` renames or filters:

```ts
type Getters<T> = {
  [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K];
};

type G = Getters<{ id: string; total: number }>;
// { getId: () => string; getTotal: () => number }
```

Filtering uses `never` in the key position:

```ts
type OnlyStrings<T> = {
  [K in keyof T as T[K] extends string ? K : never]: T[K];
};
```

## Template literal types

```ts
type Route = `/invoices/${string}`;
type Method = "GET" | "POST";
type Endpoint = `${Method} /api/${string}`;
```

They compose with mapped types to type event names, CSS properties, route tables, and i18n keys. They cannot be used as values: `const r: Route = "/invoices/42"` is fine, but building a string at runtime and asserting it is a `Route` without checking the shape is the usual `as` lie.

## Recursion

Type-level functions can recurse:

```ts
type DeepReadonly<T> = {
  readonly [K in keyof T]: T[K] extends object ? DeepReadonly<T[K]> : T[K];
};
```

The compiler limits instantiation depth (roughly 50 nested instantiations, 1000 for tail-recursive patterns since 4.5). Hitting the limit produces "Type instantiation is excessively deep and possibly infinite", which is the type system telling you the program is too expensive. The fix is to simplify the type, not to raise a flag.

## Utility types, implemented

Reading the standard library's definitions is the best exercise in this chapter:

```ts
type Exclude<T, U> = T extends U ? never : T;
type Extract<T, U> = T extends U ? T : never;
type NonNullable<T> = T & {};
type Pick<T, K extends keyof T> = { [P in K]: T[P] };
type Omit<T, K extends keyof any> = Pick<T, Exclude<keyof T, K>>;
type Record<K extends keyof any, T> = { [P in K]: T };
```

`Omit` is not the inverse of `Pick`, and it is not exact: `Omit<T, K>` on a union distributes badly and loses discriminated unions. For unions, write the mapped type yourself or use a library.

`NonNullable<T> = T & {}` works because `{}` excludes `null` and `undefined`, and the intersection removes them from a union. Clever, and worth knowing before you copy it.

## When to stop

A type-level program has no tests, no debugger, and errors that point at the call site. Use it when:

- it **removes** a runtime check or a class of bug (typed routes, typed event maps, typed schema inference);
- it lives in **one** file that application code imports, not sprinkled through features;
- a competent reader can expand it by hand in under a minute.

Do not use it when:

- a simpler type plus a runtime check is clearer (most of the time);
- you are computing something only the runtime knows (dates, sizes, user input);
- the type exists to make a call site shorter at the cost of an unreadable declaration;
- you would need a comment block to explain the type to your reviewer — that is a strong signal.

The professional version of "clever" is "one library file, tested, documented, with a simple public signature". Everything else is a puzzle you are leaving for the next person.

:::practice "Read before you write"
1. Expand `Awaited<Promise<Promise<number>>>` by hand, then check it in the editor.
2. Implement `Exclude`, `Pick`, `Omit` and check them against the library versions with a type test (chapter 10).
3. Write `Getters<T>` and apply it to an interface with ten fields. Read the result.
4. Take a `DeepReadonly` from a library and find its recursion limit by applying it to a five-level nested type.
5. Find one type in a dependency you use that is more than ten lines long. Expand it one level.
:::

Type-level code is production code: it ships, it breaks builds, and it is read far more often than written. The bar is not "can I", it is "can the next engineer delete it in six months".

:::resources
WATCH | Type-level programming, and when to stop — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+type+level+programming+stop | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
