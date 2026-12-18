# Template literal types: strings as types

> A template literal type is a string pattern. `\`${string}\`` matches any string; `\`on${Capitalize<K>}\`` matches exactly the event names you generate. This is how typed routes, CSS-in-JS keys, and event buses stopped being plain `string`.

## The basics

```ts
type Greeting = `Hello, ${string}!`;

const a: Greeting = "Hello, Ada!";     // ok
const b: Greeting = "Hi, Ada!";        // error
```

The interpolation can be a literal union, a primitive, or another type variable. Literal unions distribute, which is where the power comes from:

```ts
type Size = "sm" | "md" | "lg";
type Width = `${Size}-w`;              // "sm-w" | "md-w" | "lg-w"
```

Two unions multiply: `` `${"a"|"b"}-${1|2}` `` is four members.

## Intrinsic string helpers

```ts
Uppercase<"abc">      // "ABC"
Lowercase<"ABC">      // "abc"
Capitalize<"abc">     // "Abc"
Uncapitalize<"Abc">   // "abc"
```

They only apply to literal types. `Capitalize<string>` is `string`; `Capitalize<"a" | "b">` distributes.

## Typed paths

```ts
type Route = `/orders${"" | `/${string}`}` | `/customers${"" | `/${string}`}`;

function go(path: Route) { window.location.assign(path); }

go("/orders");            // ok
go("/orders/8821");       // ok
go("/order/8821");        // error — typo caught at compile time
```

That catches the class of bug that used to need an E2E test: a mistyped link.

More precise, with an id format:

```ts
type Id = `${number}` | `ord_${string}`;
type OrderRoute = `/orders/${Id}` | `/orders`;
```

Note that `${number}` accepts `"1e5"`, `"0x1f"`, and `"Infinity"` — the number literal syntax, not a digits-only pattern. If you need digits, there is no regex in the type system; you approximate with a recursive template.

## Key remapping, revisited

```ts
type Events = { save: void; delete: void };
type Handlers = { [K in keyof Events as `on${Capitalize<string & K>}`]: () => void };
// { onSave: () => void; onDelete: () => void }
```

Template literals in `as` clauses are how React binding libraries produce `onChange` from `change`.

## Parsing strings in types

`infer` inside a template splits a string.

```ts
type Split<S extends string, D extends string> =
  S extends `${infer Head}${D}${infer Rest}` ? [Head, ...Split<Rest, D>] : [S];

type P = Split<"a.b.c", ".">;   // ["a", "b", "c"]
```

That is a recursive descent parser written in types. It works for small strings and is where you should stop: the compiler will reject anything with more than a few hundred recursive steps.

## Deriving a union from a string

```ts
type Paths = "user.name" | "user.email" | "order.id";

type Nested<T, P extends string> =
  P extends `${infer Head}.${infer Rest}`
    ? Head extends keyof T ? { [K in Head]: Nested<T[Head], Rest> } : never
    : P extends keyof T ? { [K in P]: T[P] } : never;

type Patch = Nested<{ user: { name: string; email: string } }, Paths>;
```

This is the machinery under typed `get`/`set` helpers. In application code, prefer a small library over reimplementing it; the concepts, however, explain every error you get from one.

## Template literals for CSS and tokens

```ts
type Spacing = 0 | 1 | 2 | 3 | 4 | 6 | 8;
type SpacingValue = `${Spacing}px` | `var(--space-${Spacing})`;

type Theme = { color: "red" | "green"; spacing: SpacingValue };
```

Design-system tokens represented as string unions prevent `padding: "13px"`, which is the whole point of a scale.

## `keyof` with template literals

```ts
type DataKeys<T> = Extract<keyof T, `data-${string}`>;

function readAttrs<T>(el: Element, keys: DataKeys<T>[]) { /* ... */ }
```

The `Extract` filters a union by a pattern, which combines with mapped types to select "only the string-keyed fields" or "only the data attributes".

## Numeric and boolean interpolations

```ts
type HexDigit = "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
  | "a" | "b" | "c" | "d" | "e" | "f";
type Hex = `#${HexDigit}${HexDigit}${HexDigit}` | `#${HexDigit}${HexDigit}${HexDigit}${HexDigit}${HexDigit}${HexDigit}`;
```

Six digits is already verbose. For real colour validation, a runtime check plus a branded `string` is the pragmatic answer; the type-level version costs comprehension for little safety.

## Limits worth knowing

- **No regex**: patterns are prefix/infix/suffix matching with `infer`.
- **Recursion depth**: roughly 50 for deep instantiation, more with tail-recursive helpers; exceeding it is a compile error, not a warning.
- **Error quality**: a failed template match says "does not satisfy the constraint", with no explanation of which part failed.
- **Editor cost**: large literal unions (thousands of members) slow autocomplete noticeably.

## A decision rule

Use a template literal type when:

- The string is **constructed from parts you already know** (routes, event names, token values).
- A typo is **likely and expensive**.
- The pattern is **simple** (prefix, suffix, a joined union).

Do not use one when the validation is a **real grammar** (emails, URLs, JSON) or when the value is **user input**. Those belong at runtime.

## Testing

```ts
import { expectTypeOf } from "vitest";

expectTypeOf<`on${Capitalize<"save">}`>().toEqualTypeOf<"onSave">();
expectTypeOf<Split<"a.b", ".">>().toEqualTypeOf<["a", "b"]>();

// @ts-expect-error — not a valid route
go("/order/1");
```

The `@ts-expect-error` line is a test: if the expression ever becomes valid, the directive itself errors.

:::practice "Type the strings"
1. Define a `Route` union and make an invalid path fail the build.
2. Generate `on${Capitalize<K>}` handlers from a data type.
3. Build a `Spacing` token union and use it in a theme type.
4. Write `Split<S, D>` and test it on three inputs.
5. Write a type that extracts `data-*` keys from an object type.
6. Hit the recursion limit deliberately, and note the error message.
:::

:::resources
WATCH | Template literal types: strings as types — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+template+literal+types+strings+types | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Constructed strings (routes, events, tokens) are template literal types.
- Parsing stays shallow; grammars like emails and URLs are validated at runtime.
- Invalid literals are asserted with `@ts-expect-error` in type tests.
:::
