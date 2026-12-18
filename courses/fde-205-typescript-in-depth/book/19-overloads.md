# Overloads, unions, and the right way to type a function

> An overload list is a series of promises to callers. They are powerful and often the wrong tool: a generic with a conditional return gives better errors and fewer lies.

## The mechanics

```ts
function parse(input: string): number;
function parse(input: string, radix: number): number;
function parse(input: string, radix = 10): number {
  return parseInt(input, radix);
}
```

Only the signatures are visible to callers; the implementation signature is not. That is the source of the most common overload bug:

```ts
function f(x: string): string;
function f(x: number): number;
function f(x: any) { return x; }   // implementation

f(true);   // error: no overload matches — good
```

The implementation must be compatible with every overload, and `any` is usually the pragmatic choice. Note the consequence: inside the implementation, you get no type safety.

## When overloads are right

- **The return type genuinely depends on an argument's literal value** and a conditional type would be unreadable.
- **The arities differ** (one argument or two, with no sensible default).
- **The API mirrors an existing JS function** like `addEventListener` or `createElement`.

```ts
function createElement(tag: "div"): HTMLDivElement;
function createElement(tag: "span"): HTMLSpanElement;
function createElement(tag: "input"): HTMLInputElement;
function createElement(tag: string): HTMLElement {
  return document.createElement(tag);
}
```

## When a union is better

```ts
// overloads
function format(v: string): string;
function format(v: number): string;

// union: one signature, same behaviour
function format(v: string | number): string;
```

If the body treats the inputs the same way, a union is shorter and gives better errors. Overloads only earn their place when the *return* differs.

## When a generic is better

```ts
// overloads: two signatures to maintain
function first(arr: string[]): string | undefined;
function first(arr: number[]): number | undefined;

// generic: one signature, exact return
function first<T>(arr: readonly T[]): T | undefined;
```

The generic version is exact for every element type, not just the two you remembered to write.

## Conditional returns without overloads

```ts
type IdArg<T extends "order" | "user"> = T extends "order" ? OrderId : UserId;

function getId<T extends "order" | "user">(kind: T): IdArg<T> {
  return (kind === "order" ? "ord_1" : "usr_1") as IdArg<T>;
}
```

One signature, exact return, and the error for a bad argument points at the argument rather than at an overload list.

The `as` is unavoidable here: the implementation cannot prove the correlation to the checker. Keep it to one cast in one place, and test the result.

## Callbacks and `this` types

```ts
function on<K extends string>(event: K, handler: (this: HTMLElement, e: Event) => void): void;
```

`this` as a fake first parameter types the receiver. Useful for APIs that call the handler with a bound `this`; rare in application code.

## Optional, rest, and defaults

```ts
function log(message: string, options?: { level?: "info" | "warn" }): void;
function sum(...values: number[]): number;
function greet(name: string, greeting = "Hello"): string;
```

An optional parameter must follow the required ones. A default makes the parameter optional in its type but keeps `greeting: string` inside the body, which is usually what you want.

## Signatures on object types and classes

```ts
interface Api {
  get(path: string): Promise<unknown>;
  post(path: string, body: unknown): Promise<unknown>;
}

class Client implements Api {
  get(path: string) { return this.request("GET", path); }
  post(path: string, body: unknown) { return this.request("POST", path, body); }
}
```

An interface with call signatures is the clean way to describe a callable object that also has properties:

```ts
interface Fetcher {
  (url: string): Promise<Response>;
  baseUrl: string;
}
```

## Generic constraints and inference

```ts
function pluck<T, K extends keyof T>(items: T[], key: K): T[K][] {
  return items.map(i => i[key]);
}

const names = pluck(users, "name");   // string[]
pluck(users, "nmae");                  // error: not assignable
```

The constraint `K extends keyof T` makes the typo a compile error, and `T[K][]` gives the exact element type. This pattern — constrain the key, index the type — replaces a surprising number of overloads.

## Assertion functions

```ts
function assertDefined<T>(v: T): asserts v is NonNullable<T> {
  if (v == null) throw new Error("expected a value");
}

const el = document.querySelector(".x");
assertDefined(el);
el.textContent = "ok";   // narrowed
```

The `asserts` keyword narrows for the rest of the scope, which is how test and validation helpers avoid casts at every call site.

## Type predicates

```ts
function isString(v: unknown): v is string {
  return typeof v === "string";
}

const items: unknown[] = [];
const strings = items.filter(isString);   // string[]
```

`filter(isString)` narrows the array because of the predicate. Without it, `filter(v => typeof v === "string")` stays `unknown[]` — a difference that surprises people until they meet it.

## What the implementation should not do

- **Cast inside to make it compile**: if the signature disagrees with the body, one of them is wrong.
- **Use `any` for the whole body**: that discards checking exactly where the logic lives.
- **Return different shapes behind one overload set**: callers cannot anticipate it.

## Testing signatures

```ts
import { expectTypeOf } from "vitest";

expectTypeOf(pluck(users, "name")).toEqualTypeOf<string[]>();
expectTypeOf(first([1, 2])).toEqualTypeOf<number | undefined>();

// @ts-expect-error — unknown key
pluck(users, "nmae");
```

Type-level tests are the only way to keep a signature stable across refactors. Add one per exported function with a non-obvious type.

:::practice "Type one function three ways"
1. Write overloads for a `get` that returns different shapes by resource type.
2. Rewrite it as a generic with a conditional return and compare the errors.
3. Write `pluck` with `K extends keyof T` and test three calls.
4. Add an `asserts` helper and remove a cast.
5. Add an `is` predicate and use it in `filter`.
6. Add `expectTypeOf` assertions and a `@ts-expect-error` for a bad call.
:::

:::resources
WATCH | Overloads, unions, and the right way to type a function — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+overloads+unions+right+way+type+function | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Unions or generics are preferred over overloads when behaviour does not differ.
- Key-based access is constrained with `keyof`, not `string`.
- Exported signatures have type tests, and casts are confined to one implementation site.
:::
