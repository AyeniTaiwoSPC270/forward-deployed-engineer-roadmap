# `infer`: extracting what is already there

> `infer` asks the checker to name a part of a type it already knows. Most "I need to write this type by hand" problems are actually "I need to infer it from the function that produced it".

## The pattern

```ts
type ElementType<T> = T extends (infer U)[] ? U : never;

type A = ElementType<string[]>;   // string
```

`infer U` introduces a type variable scoped to the conditional's true branch. The match succeeds if `T` can be seen as an array of *some* `U`, and `U` is bound to it.

## Positions you can infer from

- **Function parameters**: `T extends (a: infer A, b: infer B) => any ? [A, B] : never`
- **Return type**: `T extends (...args: any[]) => infer R ? R : never`
- **Array elements**: `T extends (infer U)[] ? U : never`
- **Tuple heads and tails**: `T extends [infer H, ...infer T] ? ... : never`
- **Object properties**: `T extends { data: infer D } ? D : never`
- **Promise values**: `T extends Promise<infer V> ? V : never`
- **Constructor instances**: `T extends new (...args: any[]) => infer I ? I : never`
- **String parts**: `` T extends `${infer A}-${infer B}` ? ... : never ``
- **Union members**: via distribution rather than `infer`

## Parameters and return types, correctly

```ts
type Parameters<T extends (...args: any) => any> = T extends (...args: infer P) => any ? P : never;
type ReturnType<T extends (...args: any) => any> = T extends (...args: any) => infer R ? R : never;
```

The built-ins use `any` in the parameter position so that any function matches. Using `unknown[]` breaks contravariance and fails for functions with specific parameter types — a subtle bug you will meet if you write your own version:

```ts
// wrong: does not match (a: string) => void
type BadReturn<T> = T extends (...args: unknown[]) => infer R ? R : never;
```

`any` in a parameter position is special-cased in conditional matching; `unknown` is not.

## Overloads and the last signature

```ts
declare function parse(s: string): number;
declare function parse(s: string, radix: number): number;

type R = ReturnType<typeof parse>;   // number — from the last overload
```

`infer` sees only the final overload signature. For overloaded functions, the practical approach is to type the implementation's return explicitly and derive from a single-signature helper.

## Recursive extraction

```ts
type DeepAwaited<T> = T extends Promise<infer U> ? DeepAwaited<U> : T;

type A = DeepAwaited<Promise<Promise<string>>>;   // string
```

```ts
type Flatten<T> = T extends (infer U)[] ? Flatten<U> : T;

type B = Flatten<number[][][]>;   // number
```

Every recursive extraction needs a terminating branch. Without one, the checker reports excessive depth.

## Inferring from tuples

```ts
type Head<T extends unknown[]> = T extends [infer H, ...unknown[]] ? H : never;
type Tail<T extends unknown[]> = T extends [unknown, ...infer R] ? R : [];

type H = Head<[string, number]>;   // string
type T = Tail<[string, number]>;   // [number]
```

Tuples are the type-level linked list. `Reverse`, `Zip`, and `Concat` are all written this way, and all of them are better imported than hand-written.

## Inferring from objects

```ts
type Unwrap<T> = T extends { data: infer D } ? D : never;

type Props = { data: { id: string } };
type D = Unwrap<Props>;   // { id: string }
```

Combined with mapped types, this extracts the value type of a record:

```ts
type ValueOf<T> = T[keyof T];
type Values = ValueOf<{ a: string; b: number }>;   // string | number
```

## Multiple `infer` in one clause

```ts
type SplitArgs<T> = T extends (first: infer A, second: infer B) => any ? [A, B] : never;
```

Each `infer` is positional. Repeating a name in one pattern creates an equality constraint:

```ts
type Same<A, B> = A extends B ? true : false;
type Pair<T> = T extends [infer X, infer X] ? X : never;

type P = Pair<[string, string]>;   // string
type Q = Pair<[string, number]>;   // never
```

That trick — inferring the same name twice to require the types to be equal — is compact and worth recognising.

## `infer` with constraint (5.0+)

```ts
type FirstNumber<T> = T extends [infer H extends number, ...unknown[]] ? H : never;

type N = FirstNumber<[1, "a"]>;    // 1
type M = FirstNumber<["a", 1]>;    // never
```

The constraint narrows what the inferred type must be, which makes some patterns expressible that previously needed a second conditional.

## A real example: a typed event emitter

```ts
type Handler<T> = T extends (...args: infer A) => void ? A : never;

class Emitter<Events extends Record<string, (...args: any[]) => void>> {
  private handlers: { [K in keyof Events]?: Array<(...a: Parameters<Events[K]>) => void> } = {};

  on<K extends keyof Events>(event: K, fn: Events[K]) {
    (this.handlers[event] ??= []).push(fn);
  }

  emit<K extends keyof Events>(event: K, ...args: Parameters<Events[K]>) {
    this.handlers[event]?.forEach(fn => fn(...args));
  }
}

const bus = new Emitter<{ order: (id: string, total: number) => void }>();
bus.emit("order", "ord_1", 1200);   // ok
bus.emit("order", "ord_1");         // error: missing total
```

`Parameters<Events[K]>` does the inference; no conditional type of your own is required. That is the general lesson: reach for the standard helpers before writing an `infer` chain.

## What `infer` cannot do

- **Infer a value** — it works only on types.
- **Infer across overloads** — only the last signature.
- **Infer from a union without distributing** — add `[T] extends [X]`.
- **Infer nothing from `any`** — `any` matches everything and yields `any`, silently.
- **Solve constraints** — it is pattern matching, not unification with backtracking.

## Debugging

The failure usually looks like a type silently becoming `never`: the pattern did not match. The fastest diagnosis is to reduce the pattern:

```ts
// does the tuple match at all?
type Step1 = [string, number] extends [infer H, ...unknown[]] ? "yes" : "no";
```

Then add complexity one clause at a time. Hover the intermediate aliases in the editor.

## A checklist

- Extraction uses `infer` rather than a hand-written duplicate type.
- Parameter positions use `any`, not `unknown`, in custom helpers.
- Recursive inferences have base cases and a depth guard.
- A `never` result is treated as a bug signal, not accepted silently.

:::practice "Extract five things"
1. `ReturnType` and `Parameters` by hand, and test against the built-ins.
2. `Head`, `Tail`, and `Last` for tuples.
3. `DeepAwaited<T>` and a test with nested promises.
4. `ValueOf<T>` and use it on a config record.
5. A type that requires the first two tuple elements to be the same type.
6. Debug a `never` by reducing the pattern to a minimal match.
:::

:::resources
WATCH | `infer`: extracting what is already there — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+infer+extracting+already+there | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Types are extracted from their producers, not restated.
- Recursive inference terminates, and `never` is investigated rather than ignored.
- `any` is used in parameter positions where matching must accept any function.
:::
