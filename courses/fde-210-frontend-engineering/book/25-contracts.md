# The contract with the backend

> Half of frontend bugs are really interface bugs: a field that is sometimes null, a status that means something different on each endpoint, a migration that changed a shape without telling anyone. Agreeing the contract is cheaper than debugging it.

## Where the boundary is

The API is a product with two customers: the UI and any other client. Its shape should serve the client's screens, not the database's tables.

Three signs the boundary is wrong:

- The client joins three endpoints and filters the result to render one screen.
- The client knows that `status: 3` means "partially shipped".
- A field is nullable in the response and the UI has to guess when.

The fix is usually a screen-shaped endpoint (`GET /orders/:id/summary`) or a documented enum, not more client code.

## Types generated from the source of truth

Hand-written types drift. Generate them.

```bash
# OpenAPI
npx openapi-typescript ./openapi.yaml -o src/api/schema.d.ts

# GraphQL
npx graphql-codegen --config codegen.yml
```

Then the client is typed end to end:

```ts
import type { paths } from "./schema";
type Order = paths["/orders/{id}"]["get"]["responses"][200]["content"]["application/json"];
```

When the backend changes a field, `tsc` fails in the frontend. That is the whole value: the mismatch becomes a build error rather than a runtime `undefined` on a customer's screen.

## Validation at the edge

TypeScript types vanish at runtime. A response typed `Order` can be a 502 HTML page, a partial object, or a renamed field.

```ts
const OrderSchema = z.object({
  id: z.string(),
  totalCents: z.number().int().nonnegative(),
  status: z.enum(["pending", "paid", "refunded"]),
  shippedAt: z.string().datetime().nullable(),
});
type Order = z.infer<typeof OrderSchema>;

const order = OrderSchema.parse(await res.json());
```

Parse at the boundary, once, in the API client. Then everything downstream can trust the type. A parse failure is a *contract violation*: log it with the endpoint and the payload, and show an error state rather than crashing.

Rules: **never trust a numeric status**; map enums in one place. **Never assume an array is non-empty or unsorted** unless the contract says so. **Handle the absent field** the contract allows.

## Error shapes

One error format for every endpoint, so the client writes one handler.

```json
{ "error": { "code": "order_not_found", "message": "No order with that id", "requestId": "req_8f2c" } }
```

The client needs: a stable machine code, a human message, and a request id for support. HTTP status alone is not enough — 400 covers twenty causes.

The mapping table is part of the contract:

| Status | Meaning | Client behaviour |
|---|---|---|
| 400 | validation | show field errors from the body |
| 401 | not authenticated | redirect to login, keep return path |
| 403 | not permitted | hide the action, explain |
| 404 | gone/never existed | empty or not-found page |
| 409 | conflict | show the current state, ask to resolve |
| 422 | business rule | show the message |
| 429 | rate limited | back off, honour `Retry-After` |
| 5xx | server fault | retry once, then error state |

## Idempotency and retries

A POST that times out may have succeeded. Retrying creates a duplicate.

The contract fix: the client sends an idempotency key, the server returns the same result for a repeat of that key.

```ts
await fetch("/orders", {
  method: "POST",
  headers: { "Idempotency-Key": crypto.randomUUID(), "Content-Type": "application/json" },
  body: JSON.stringify(input),
});
```

The key is generated once per user intent, not per attempt. This is what makes retry buttons, offline queues, and double-clicks safe.

## Pagination and filtering, agreed once

Pick one shape and use it everywhere.

```json
{ "items": [...], "nextCursor": "eyJpZCI6MTIzfQ", "total": 4821 }
```

Cursor pagination is stable under inserts; offset pagination is simpler but skips or duplicates rows when data changes. For anything a user scrolls, prefer cursors.

Filters and sorting belong in the query string with documented names and defaults, so the URL, the API, and the cache key all agree.

## Mocking without lying

Two approaches, and they differ in what they protect against.

**Mock server (MSW)** intercepting requests, so components and hooks run against realistic responses. Good for tests and for local development without a backend.

```ts
import { http, HttpResponse } from "msw";
export const handlers = [
  http.get("/api/orders/:id", ({ params }) => HttpResponse.json(orderFixture(params.id as string))),
];
```

**Fixtures generated from the schema**, so the mock cannot drift from the contract. A hand-written fixture with an invented field is a test that passes and a production bug.

**Contract tests** on the backend side (schemas validated in CI) catch the drift for real: the backend fails its build when the response no longer matches the published schema.

## When the backend has not built it yet

Agree the contract first, then build both sides against it.

1. Write the endpoint shape in OpenAPI (or a schema file) and commit it.
2. Generate the client types from it.
3. Frontend builds against MSW handlers implementing that schema.
4. Backend implements and runs schema validation.
5. Swap the mock for the real server; the types do not change.

This is the fastest way to work in parallel, and it is also what makes the eventual integration boring — which is the goal.

## Versioning and deprecation

- **Additive changes** are safe: new optional fields, new enum values the client tolerates.
- **Removals and renames** are breaking; they need a version or a parallel field for one release.
- **Enum values**: the client must handle an unknown value with a fallback, or a new backend status blanks a screen.
- **Contract tests in CI** fail when a response drops a field the client validates.

```ts
const StatusSchema = z.enum(["pending", "paid", "refunded"]).catch("pending");   // tolerate new values
```

## A checklist for a new endpoint

- Types generated from the schema, not hand-written.
- Response validated at the boundary with a parse.
- Errors follow the shared shape with a code and a request id.
- POST has an idempotency key.
- Pagination uses one documented shape.
- The mock implements the schema, and the backend validates it in CI.
- Unknown enum values degrade instead of crashing.

:::practice "Wire one endpoint properly"
1. Write the endpoint schema; generate the client types.
2. Add a runtime parse and a malformed-response test.
3. Map the error codes to UI states in one table.
4. Add an idempotency key and prove a double submit creates one order.
5. Implement an MSW handler from a schema fixture.
6. Make the backend return a new enum value and confirm the UI degrades.
:::

:::resources
WATCH | The contract with the backend — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+contract+backend | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Client types are generated from a committed schema, and responses are parsed at the boundary.
- Every endpoint shares one error shape with a machine code and request id.
- Writes are idempotent, and pagination uses one documented shape everywhere.
:::
