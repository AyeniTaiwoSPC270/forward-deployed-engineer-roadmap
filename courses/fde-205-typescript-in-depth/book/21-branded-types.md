# Branded types: making wrong IDs a compile error

> `string` is not a type. It is the absence of one. A `UserId` and an `OrderId` are both strings to the checker, which is why the wrong one reaches the database and the bug is found by a support ticket.

## Structural typing's blind spot

```ts
function getOrder(userId: string, orderId: string) { /* ... */ }

const userId = "usr_1";
const orderId = "ord_2";
getOrder(orderId, userId);    // compiles, wrong
```

Two positional string arguments of the same type can be swapped with no warning. Branding fixes that.

## The brand

```ts
type Brand<T, B extends string> = T & { readonly __brand: B };

type UserId = Brand<string, "UserId">;
type OrderId = Brand<string, "OrderId">;
```

Now the two are not assignable to each other:

```ts
declare const userId: UserId;
declare const orderId: OrderId;

getOrder(userId, orderId);    // ok
getOrder(orderId, userId);    // error: OrderId is not assignable to UserId
```

At runtime a `UserId` is still a string; the brand exists only in the checker. That is the point: zero cost, and it appears in editor hovers.

## Constructing a brand safely

The danger is `as UserId` scattered everywhere, which defeats the purpose.

```ts
function asUserId(raw: string): UserId {
  if (!/^usr_[a-z0-9]{8}$/.test(raw)) throw new Error(`Invalid user id: ${raw}`);
  return raw as UserId;
}
```

One factory per brand, with validation, and the rest of the codebase uses it. The `as` appears exactly once per type, in a place that checks.

Alternative without validation, for internal construction:

```ts
const userId = "usr_abc12345" as UserId;   // only at a trusted boundary
```

## Brands for units and formats

```ts
type Cents = Brand<number, "Cents">;
type Pence = Brand<number, "Pence">;
type Seconds = Brand<number, "Seconds">;
type Millis = Brand<number, "Millis">;

function addCents(a: Cents, b: Cents): Cents { return (a + b) as Cents; }
```

Time and money unit confusion is a whole genre of production bug that the type system can eliminate.

```ts
const timeout = toMillis(30);
setTimeout(fn, timeout);         // Millis accepted
setTimeout(fn, 30 as Seconds);   // error
```

## Brands for validated strings

The most useful application: strings that have passed validation.

```ts
type Email = Brand<string, "Email">;
type Slug = Brand<string, "Slug">;
type IsoDate = Brand<string, "IsoDate">;

function parseEmail(input: string): Email {
  const trimmed = input.trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(trimmed)) throw new ValidationError("email", input);
  return trimmed as Email;
}

function sendReceipt(to: Email) { /* knows it is valid */ }
```

`sendReceipt(user.email)` fails to compile until someone parses it, which is exactly the discipline you want at an input boundary.

## Brands and opaque tokens

```ts
type Token = Brand<string, "Token">;

function issueToken(): Token {
  return crypto.randomUUID() as Token;   // generated, so valid by construction
}

function verify(token: Token) { /* ... */ }
```

The type prevents passing a raw request header string where a verified token is required.

## With Zod: brand automatically

```ts
import { z } from "zod";

const UserId = z.string().regex(/^usr_/).brand<"UserId">();
type UserId = z.infer<typeof UserId>;

const userId = UserId.parse(raw);   // parsing brands the value
```

Combining runtime validation and branding is the strongest pattern for boundary types: parse once, and the branded type flows inward with no further checks.

## Interop costs

Brands are not free in a few places.

**Arithmetic and string methods** return the base type, so brands need re-application:

```ts
const padded = (id as string).padStart(10, "0");   // string, brand lost
```

**Serialisation** loses brands: `JSON.parse` gives `any` or `string`, so re-parse at the boundary.

**Third-party signatures** take `string`, so a brand widens implicitly — which is safe in that direction, and means sending a `UserId` to a function expecting `string` is fine.

**Object keys** with brands are awkward; use the base type for indexing and the brand for parameters.

## Lighter alternative: template literal types

If the only requirement is a prefix, a template literal type can be enough and needs no factory:

```ts
type UserId = `usr_${string}`;
```

It catches `getOrder(orderId, "hello")`, but not `getOrder(orderId, "usr_abc")` where an order id is required. Brands catch more; choose based on where the confusion actually occurs.

## Naming and placement

- Put brands in one module (`src/domain/ids.ts`), so there is one definition.
- Export the type and the parser, not the `Brand` helper, to keep construction funneled.
- Name them as nouns: `UserId`, not `BrandedStringUserId`.
- Do not brand everything: brand the types that are (a) easy to confuse and (b) expensive to confuse.

## A checklist

- IDs of different entities are branded, with a validation factory each.
- Units (money, time) are branded where mixing is plausible.
- Validated strings (email, slug, ISO date) are branded at the parse boundary.
- Construction goes through factories, not scattered `as` casts.

:::practice "Brand three things"
1. Brand `UserId` and `OrderId`; make a swapped-argument call fail.
2. Write validating factories with regex checks and a test for rejection.
3. Brand `Cents` and `Millis`; eliminate a unit bug.
4. Brand an `Email` type and parse at the form boundary.
5. Combine Zod with `.brand()` and parse once at the API client.
6. Count the `as` casts before and after; there should be one per brand.
:::

:::resources
WATCH | Branded types: making wrong IDs a compile error — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+branded+types+making+wrong+ids+compile+error | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Entity IDs and units that could be confused are branded.
- Each brand is constructed by a validating factory, not cast at call sites.
- Boundaries parse into branded types, and interiors receive them already checked.
:::
