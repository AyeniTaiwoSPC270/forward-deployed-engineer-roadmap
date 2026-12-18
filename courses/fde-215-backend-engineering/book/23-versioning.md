# Changing an API without breaking anyone

> Every API you deploy has clients you cannot redeploy. Versioning is how you keep the promise that a client which worked yesterday still works today.

## What counts as breaking

**Breaking** (requires a new version or a migration plan):

- removing or renaming a field
- changing a type (`"1999"` → `1999`, int → float where precision matters)
- making an optional field required
- changing a status code for the same condition
- changing the meaning of a value (`cents` → `pounds`)
- tightening validation (rejecting input that used to work)
- changing pagination or ordering in a way clients rely on

**Non-breaking** (safe to ship):

- adding an optional field
- adding a new endpoint
- adding an optional request parameter with a default
- relaxing validation
- adding a new enum value — *only if clients tolerate unknown values*, which many do not

The last one is the trap. Adding `"partially_refunded"` to a status enum breaks every client with a `switch` that throws on unknown. Document that clients must tolerate unknown enum values, or version the change.

## Strategies

**URI versioning**: `/v1/orders`, `/v2/orders`. Visible, cacheable, trivially routable, and the most common choice. Downside: it versions the whole API, even when one endpoint changed.

```python
v1 = APIRouter(prefix="/v1")
v2 = APIRouter(prefix="/v2")
app.include_router(v1); app.include_router(v2)
```

**Header versioning**: `Accept: application/vnd.acme.v2+json`. Cleaner URLs, harder to test in a browser, easy to forget in a client.

**Date-based versioning** (Stripe): `Stripe-Version: 2024-06-01`. Each account is pinned to the version at signup, and changes are opt-in. Excellent for long-lived integrations, and it requires per-version transformation logic.

**No versioning, additive only**: keep the API backward compatible forever. Works surprisingly long, until a real break is needed and there is no mechanism.

For most products, URI versioning with one or two live versions is the pragmatic choice.

## Deprecation, done properly

A deprecation is a project with a timeline, not an announcement.

1. **Announce**: date, what changes, what to do, and a link to the migration guide.
2. **Signal in responses**: `Deprecation: true` and `Sunset: Wed, 01 Jul 2027 00:00:00 GMT` headers. Machine-readable.
3. **Measure usage**: count requests by version, and by client. You cannot deprecate what you cannot see.
4. **Contact the clients still using it**, individually, with their actual usage.
5. **Turn it off** on the announced date, or extend once with a reason.

```python
@app.middleware("http")
async def deprecation(request, call_next):
    r = await call_next(request)
    if request.url.path.startswith("/v1"):
        r.headers["Deprecation"] = "true"
        r.headers["Sunset"] = "Wed, 01 Jul 2027 00:00:00 GMT"
        r.headers["Link"] = '</v2/docs>; rel="successor-version"'
    return r
```

Six to twelve months for external clients, two to four weeks for internal ones with a known owner. The metric that matters is "requests to the deprecated version per day", and it should reach zero before removal.

## Running two versions

Three approaches, in increasing cost.

**Parallel handlers**: `/v1` and `/v2` implemented separately. Honest, and code diverges until a bug is fixed in one place.

**Shared core with adapters**: business logic once, each version has a thin translation layer.

```python
def to_v1(order: OrderV2) -> dict:
    return {"id": str(order.id), "total": order.total_cents / 100}

def to_v2(order: OrderV2) -> dict:
    return {"id": str(order.id), "total_cents": order.total_cents,
            "currency": order.currency}
```

**Transformation at the edge**: one canonical v2 implementation, a middleware downgrades v1 responses. Cheapest to maintain, and the transformation is invisible in the handler, which makes debugging harder.

The shared-core approach is the usual right answer: the domain model is version-independent, and the wire format is a small adapter with its own tests.

## Response evolution rules

Even within a version, some evolution is safe and some is not.

- **Add fields**: safe. Clients must ignore unknown fields; document that.
- **Nullable fields**: adding a new nullable field is safe; making an existing field nullable breaks clients that assume non-null.
- **Widening a number**: `int` to `bigint` is fine in JSON; `int` to `float` is not for money.
- **Error shapes**: keep them stable. Clients parse error codes and messages more than you expect.

The testing rule: a contract test that asserts only the fields a client reads, so adding a field does not fail it. (The previous book covers the mechanism; the discipline here is to keep the contract minimal.)

## Documentation as part of the contract

FastAPI generates OpenAPI from the code. That is only useful if the code is annotated.

```python
class OrderV2(BaseModel):
    id: UUID = Field(description="Order identifier")
    total_cents: int = Field(ge=0, description="Total in minor units")
    status: Literal["draft", "paid", "void"] = Field(description="Lifecycle state")

@v2.get("/orders/{id}", response_model=OrderV2,
        responses={404: {"description": "Order not found"}})
async def get_order(id: UUID) -> OrderV2: ...
```

Add examples, and a changelog entry per version with a migration note. The client developer reading the docs is the person you are protecting from a breaking change.

## When you must break

Sometimes the old shape is wrong enough that maintaining it costs more than migrating.

Then: a new major version, a migration guide with before/after examples, a compatibility period, and — if the clients are few and known — direct migration support. What you do not do is change the meaning of an existing field and hope nobody notices.

## A worked policy

```
Versions: v1 (deprecated, sunset 2027-07-01), v2 (current)
Rule: within a version, additive changes only.
Enums: clients must tolerate unknown values; documented in the API guide.
Deprecation: 6 months notice, Sunset header, usage monitored weekly.
Breaking change: new major version only, with a migration guide.
```

Six lines, and every future API argument has an answer.

:::practice "Version one endpoint"
1. List the breaking and non-breaking changes you would like to make to an API.
2. Implement v2 for one endpoint with a shared core and an adapter.
3. Add a contract test asserting only the fields a known client reads.
4. Add `Deprecation` and `Sunset` headers to v1.
5. Count requests by version from logs.
6. Write the six-line versioning policy for the service.
:::

:::resources
WATCH | Changing an API without breaking anyone — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+changing+api+without+breaking+anyone | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can classify any change as breaking or additive before merging.
- Deprecated versions have a sunset date, a header, and measured usage.
- The domain model is version-independent, and each version is a thin adapter.
:::
