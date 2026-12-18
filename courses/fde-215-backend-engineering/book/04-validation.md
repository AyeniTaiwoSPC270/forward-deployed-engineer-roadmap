# Validation at the boundary

> Validation is not a check you add. It is the boundary where bytes become a type you are allowed to trust.

## Two kinds of wrong

```python
class TicketIn(BaseModel):
    title: str
    priority: int = 3
```

`{"title": "Printer on fire", "priority": "high"}` is *structurally* wrong: the value is not an int. No amount of domain thought fixes it; the client must resend. That is `422`.

`{"title": "Printer on fire", "priority": 9}` is *semantically* wrong: it parses, but 9 is not a priority you accept. That is also `422`, but the fix belongs to a different layer — a constraint on the field, ideally, so the error message names the field and the allowed range.

```python
from typing import Literal
from pydantic import BaseModel, Field

class TicketIn(BaseModel):
    title: Annotated[str, Field(min_length=3, max_length=120)]
    priority: Literal[1, 2, 3] = 3
    labels: Annotated[list[str], Field(max_length=5)] = []
```

`Literal` is worth reaching for before a custom validator: it generates the allowed values in the OpenAPI schema, so the client's autocomplete is correct without anyone documenting it.

## The 422 envelope

```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": ["body", "priority"],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "high"
    }
  ]
}
```

Three properties make this usable, and your custom errors must preserve them:

- **`loc` is a path**, root-first: `["body", "customer", "address", "postcode"]`. A client can attach the message to a form field without string parsing.
- **`type` is machine-readable** and stable; `msg` is for humans and may change wording.
- **`input` is echoed** — which is why you must never validate a secret and echo it back. Pydantic does not know what is sensitive.

:::box warn "The echo leaks"
A password field that fails `min_length` will appear in the `input` of the error. Either validate secrets outside the model, or set `response_model` aside and use a custom handler that strips `input` for sensitive paths. Real APIs have leaked passwords this way.
:::

## Cross-field rules

```python
from pydantic import model_validator

class Window(BaseModel):
    start: datetime
    end: datetime

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self
```

The error lands under `loc: ["body"]` with the message attached to the model, because there is no single field to blame. That is the correct place for it: the *pair* is wrong.

Three validator hooks, three jobs:

| Hook | Runs | Use for |
|---|---|---|
| `field_validator` | per field, before/after coercion | normalising (`strip`, lowercase), one-field rules |
| `model_validator(mode="before")` | on the raw dict | reshaping legacy payloads, aliases |
| `model_validator(mode="after")` | on the built model | rules that span fields |

## Parsed, not validated

The distinction that separates senior from intermediate work: **a validated request is still a dict-shaped lie.** The model says the field exists and has the right type. It does not say the referenced customer exists, the transition is legal, or the quantity is in stock.

Those are domain rules and they belong in the handler or the service layer, with their own status codes:

```python
@app.post("/tickets/{ticket_id}/close")
def close(ticket_id: int, body: CloseIn):
    ticket = repo.get(ticket_id)
    if ticket is None:
        raise HTTPException(404, "ticket not found")
    if ticket.status == "closed":
        raise HTTPException(409, "already closed")     # not 422: the request was fine
    if body.resolution not in ALLOWED:
        raise HTTPException(422, "unknown resolution")
    ...
```

`409` versus `422` in one line: the request was well-formed but conflicts with current state → `409`. The request itself was unacceptable → `422`.

## Strictness is a choice you make once

```python
class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
```

- `extra="forbid"` — unknown fields are an error. Correct for request bodies in a versioned API: it catches typos (`"priorty"`) that `ignore` would silently drop.
- `extra="ignore"` — the default. Correct for consuming someone else's payload, where new fields will appear.
- `str_strip_whitespace=True` — `"  "` becomes `""` and then fails `min_length`, instead of passing as a title of three spaces.

:::box note "Money is not a float"
`0.1 + 0.2` is `0.30000000000000004`. Amounts are integers in minor units (`price_cents: int`) or `Decimal` with an explicit quantum. A validation layer that accepts `float` for money has already lost; the bug appears in the reconciliation report six weeks later.
:::

## Limits are validation too

A 200 MB JSON body is a denial-of-service vector, not a request. Enforce a maximum body size at the proxy **and** reject oversized collections in the model (`max_length` on lists). Both, because the proxy may be misconfigured and the model may be bypassed by a different entry point.

:::practice "Attack your own model"
Take the `TicketIn` above and write six requests that should fail: wrong type, missing required, too long, too many labels, unknown field with `extra="forbid"`, whitespace-only title. For each, predict the `loc` path and the `type`. Then check. Every mismatch is a lesson about what the client will actually see.
:::

:::resources
WATCH | Validation at the boundary — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+validation+boundary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- My request models use `Literal` or constraints before custom validators.
- I can say why `409` is not `422`.
- Secrets cannot appear in a validation error body.
- `extra="forbid"` on inbound bodies of my own API.
:::

:::newpage
:::
