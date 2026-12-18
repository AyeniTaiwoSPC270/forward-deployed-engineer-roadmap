# Modelling: illegal states and parsed values

> The type is the cheapest place to delete a bug: a state that cannot be represented cannot be reached, and a value that was parsed once does not need to be checked twice.

## Make illegal states unrepresentable

A booking has a status and, when cancelled, a reason and a timestamp.

```ts
interface Booking {
  id: string;
  status: "confirmed" | "cancelled";
  cancelledAt?: Date;     // only when cancelled
  cancelReason?: string;  // only when cancelled
}
```

Four optional fields, and the type permits `{ status: "confirmed", cancelledAt: new Date() }`. Every reader must defensively check `status` before reading `cancelledAt`, and nothing forces them to.

```ts
type Booking =
  | { id: string; status: "confirmed"; startsAt: Date }
  | { id: string; status: "cancelled"; cancelledAt: Date; reason: string };
```

Now the impossible combination does not compile, and every consumer is forced by the discriminant to handle both. The cost is that updating a booking is a construction, not a mutation — which is exactly the discipline you want.

The general recipe:

1. List the fields that only apply in some states.
2. For each group, make a member of a union with a literal discriminant.
3. Put the shared fields in every member (or an intersection).
4. Replace mutations with a function that returns a new value.

## `never` as a design tool

`never` in a parameter position means "this call is impossible":

```ts
function assertNever(x: never): never {
  throw new Error(`unhandled: ${JSON.stringify(x)}`);
}
```

It is the `default` of every exhaustive switch. `never` in a generic position appears in `Exclude<T, U>` and friends (chapter 7); the practical use is exhaustiveness, and the practical benefit is that adding a case breaks the build at every place that must change.

## Branded types

Two ids, both `string`, both from the database:

```ts
function cancel(orderId: string, customerId: string) { /* ... */ }

cancel(customer.id, order.id);   // compiles; cancels the wrong thing
```

A brand makes the two nominal:

```ts
declare const brand: unique symbol;
type Brand<T, B> = T & { readonly [brand]: B };

type OrderId = Brand<string, "OrderId">;
type CustomerId = Brand<string, "CustomerId">;

const orderId = "o-1" as OrderId;              // at the boundary
function cancel(orderId: OrderId, customerId: CustomerId) { /* ... */ }
```

Now the wrong argument is a compile error. The runtime value is still a string; the brand exists only in the type system. That is the trade: one assertion where ids are created (a `parseOrderId` function that checks the format), and no confusion anywhere else.

The same trick carries units and validated strings:

```ts
type Cents = Brand<number, "Cents">;
type Email = Brand<string, "Email">;

function parseEmail(raw: string): Email {
  const s = raw.trim();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s)) throw new Error("invalid email");
  return s as Email;
}
```

`Cents` prevents the classic `dollars + cents` bug, which no amount of code review reliably catches.

## Parse, do not validate

A validator checks a value and returns `boolean`, leaving the caller with the value still typed loosely. A **parser** takes `unknown` and returns a narrowed value or throws.

```ts
type User = { id: string; email: Email; createdAt: Date };

function parseUser(raw: unknown): User {
  if (typeof raw !== "object" || raw === null) throw new Error("user: not an object");
  const r = raw as Record<string, unknown>;
  if (typeof r.id !== "string" || r.id === "") throw new Error("user.id: expected a non-empty string");
  if (typeof r.email !== "string") throw new Error("user.email: expected a string");
  if (typeof r.createdAt !== "string") throw new Error("user.createdAt: expected an ISO string");
  const createdAt = new Date(r.createdAt);
  if (Number.isNaN(createdAt.getTime())) throw new Error("user.createdAt: invalid date");

  return { id: r.id, email: parseEmail(r.email), createdAt };
}
```

Properties of this shape:

- **One entry point** per boundary. Everything after it is typed; nothing else casts.
- **Errors name the field**, so a production 500 says `user.email: expected a string` rather than `Cannot read properties of undefined`.
- **Narrowing happens once.** No `?? ""` scattered through the UI.
- **Unknown keys are dropped**, so a payload change is visible here, not in a `render` three layers down.

Writing this by hand is fine for a handful of models. At scale, use a schema library (Zod, Valibot, ArkType) which generates the type from the schema so the two cannot drift. The principle is the same: **the parsed type is derived from the runtime check, not asserted beside it.**

## Results instead of throws

Exceptions are invisible in the type. A function that can fail in three ways has the same type as one that cannot.

```ts
type Result<T, E> =
  | { ok: true; value: T }
  | { ok: false; error: E };

function parseAmount(raw: string): Result<Cents, "not-a-number" | "negative"> {
  const n = Number(raw);
  if (!Number.isFinite(n)) return { ok: false, error: "not-a-number" };
  if (n < 0) return { ok: false, error: "negative" };
  return { ok: true, value: Math.round(n * 100) as Cents };
}
```

The caller must handle `ok: false` before reading `value`, because the type says so. For expected failures — validation, not-found, conflict — this is better than throwing: the failure is part of the signature, the compiler checks handling, and no stack is built. Keep exceptions for programmer errors and truly exceptional conditions.

## Naming is modelling

`status: string` and `status: "draft" | "sent" | "paid"` are different programs. So are `amount: number` and `amountCents: Cents`, `date: string` and `date: Date`, `id: string` and `orderId: OrderId`.

The rule of thumb: if two values of the same type must never be swapped, the type is too wide. If a field has three valid values out of infinite strings, the type is too wide. If a value must be parsed before use, the type at the boundary should be `unknown`.

## Where to stop

Modelling has a cost: more types, more constructors, more code to read. The judgment call:

- Model **state machines** and **money** and **ids** carefully; they are where bugs are expensive.
- Do not brand every string. A `Brand<string, "LogLine">` protects nothing.
- Do not build a type-level parser for a format you control in one place; a runtime parser with tests is cheaper.
- Keep the union at the level the UI branches on. A union of every database column is not a model.

:::practice "Delete a state"
1. Find an interface with two or more optional fields that only apply together. Rewrite it as a discriminated union and fix the call sites.
2. Add a `Cents` brand to one price field and follow the errors. How many were real?
3. Write `parseUser` for a response you can see, with field-specific error messages. Feed it four malformed payloads and read the errors.
4. Implement `Result` and convert one `try/catch` to it. Decide whether the function should really return a `Result` — sometimes the answer is no.
:::

The measure of a model is not how clever the types are. It is how many runtime checks disappear because the type made the state impossible, and how many bugs move from production to the compiler.

:::resources
WATCH | Modelling: illegal states and parsed values — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+modelling+illegal+states+parsed+values | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
