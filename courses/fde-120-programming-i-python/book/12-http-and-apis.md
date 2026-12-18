# Talking to APIs

> Most programs are a small amount of logic wrapped around other people's HTTP services. The wrapper is where the reliability lives.

Every integration you build as an FDE is the same shape: read a request, call someone's API, deal with what comes back, and be honest about the failure. This chapter is that shape, done properly.

## The anatomy of a call

```python
import requests

response = requests.get(
    "https://api.example.com/v1/orders",
    params={"status": "open", "limit": 50},
    headers={"Authorization": f"Bearer {token}"},
    timeout=10,
)
response.raise_for_status()
data = response.json()
```

Four things in that snippet are non-negotiable:

1. **`timeout=10`** — without it, a stuck server hangs your program forever. Every HTTP client defaults to "wait indefinitely" and every production engineer has been burned by it.
2. **`raise_for_status()`** — otherwise a 404 or 500 returns a response with an error body that `json()` may happily parse into nonsense.
3. **The token comes from the environment**, not the source code. `os.environ["API_TOKEN"]`, checked at startup with a clear message if missing.
4. **The URL is versioned** (`/v1/`). APIs change; the version in the path is how you find out which contract you wrote against.

## Status codes as categories

| Range | Meaning | What your code does |
|---|---|---|
| 2xx | success | parse the body |
| 3xx | redirect | `requests` follows by default; be aware for POST |
| 400 | your request is malformed | do not retry; log and fix |
| 401/403 | auth or permission | do not retry; surface clearly |
| 404 | not found | often normal; decide explicitly |
| 409 | conflict | usually a domain problem, not a transient one |
| 429 | rate limited | retry after `Retry-After` |
| 5xx | server broke | retry with backoff, then alert |

Retrying a 400 is a waste of time; not retrying a 503 is an outage. The category decides the policy, which is why generic "retry three times" wrappers are wrong.

## Parsing responses defensively

```python
def get_json(url: str, **kwargs) -> dict:
    response = requests.get(url, timeout=10, **kwargs)
    response.raise_for_status()
    try:
        return response.json()
    except requests.JSONDecodeError as exc:
        raise ValueError(
            f"expected JSON from {url}, got {response.headers.get('content-type')}: "
            f"{response.text[:200]!r}"
        ) from exc
```

Including the content type and the first 200 characters turns a confusing `JSONDecodeError` into a diagnosis: "the proxy returned an HTML error page". You will meet that exact failure behind corporate proxies.

Missing fields are the next layer:

```python
def field(payload: dict, key: str, kind: type):
    if key not in payload:
        raise KeyError(f"response missing {key!r}")
    value = payload[key]
    if not isinstance(value, kind):
        raise TypeError(f"{key!r} should be {kind.__name__}, got {type(value).__name__}")
    return value
```

Verbose, and worth it for external data. Every field from an API is untrusted input, including the ones that have been there for a year.

## Pagination

Three common styles, and you must handle the one your API uses:

```python
# 1. page numbers
page = 1
while True:
    data = get_json(url, params={"page": page, "per_page": 100})
    items.extend(data["items"])
    if page >= data["pages"]:
        break
    page += 1

# 2. cursor / next link
next_url = url
while next_url:
    data = get_json(next_url)
    items.extend(data["items"])
    next_url = data.get("next")

# 3. offset
offset = 0
while True:
    data = get_json(url, params={"offset": offset, "limit": 100})
    items.extend(data["items"])
    if len(data["items"]) < 100:
        break
    offset += 100
```

Pagination bugs are quiet: you get the first page, the report is 100 rows short, and nobody notices for a month. Log the total page count and the total items fetched, and compare them with the API's own count when it provides one.

## Rate limits, retries, and being a good citizen

```python
import time
import requests

def get_with_retry(url, *, attempts=4, base=1.0, **kwargs):
    for attempt in range(1, attempts + 1):
        response = requests.get(url, timeout=10, **kwargs)
        if response.status_code == 429:
            wait = float(response.headers.get("Retry-After", base * 2 ** (attempt - 1)))
            time.sleep(min(wait, 60))
            continue
        if response.status_code >= 500:
            if attempt == attempts:
                response.raise_for_status()
            time.sleep(base * 2 ** (attempt - 1))
            continue
        response.raise_for_status()
        return response
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")
```

Honour `Retry-After` when it is present; it is the server telling you exactly what it wants. Cap the wait so a bad header cannot sleep for an hour.

If you are pulling thousands of records, add a small delay between calls and cache what does not change. Being rate-limited by a customer's API on day one is a memorable first impression.

## Authentication patterns

| Pattern | Where the token goes | Notes |
|---|---|---|
| API key | header (`X-API-Key`) or query | never in a URL that gets logged |
| Bearer token | `Authorization: Bearer ...` | OAuth2 access tokens |
| Basic auth | `Authorization: Basic ...` | base64 of user:pass, TLS only |
| Signed requests | `Authorization: AWS4-HMAC-SHA256 ...` | HMAC over the request |

Never log headers wholesale; authorisation headers end up in logs and then in tickets. Redact explicitly:

```python
SAFE = {"authorization", "x-api-key", "cookie"}

def redact(headers: dict) -> dict:
    return {k: ("***" if k.lower() in SAFE else v) for k, v in headers.items()}
```

## Writing an endpoint other people can use

The other half of the job is being the API. The minimum contract:

- **Validate input at the edge** and return 400 with a message naming the field.
- **Return the right status**: 201 for created, 204 for no content, 404 for missing, 409 for conflict.
- **Be consistent in errors**: one shape, e.g. `{"error": {"code": "...", "message": "..."}}`.
- **Version the path** from the first deploy; retrofitting versioning is painful.
- **Never return a stack trace** to a client. Log it; return a message and a request id.

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

class Order(BaseModel):
    customer: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)

@app.post("/v1/orders", status_code=201)
def create_order(order: Order):
    if not customer_exists(order.customer):
        raise HTTPException(404, detail=f"unknown customer: {order.customer}")
    return {"id": save(order)}
```

FastAPI is FDE-215; the shape here is what matters: a typed input model rejects bad requests before your code runs, and the error shape is consistent because the framework enforces it.

## Idempotency, the detail that saves customers

If a POST creates an order and the network drops before the response, the client retries and creates two orders. The fix is an idempotency key:

```python
POST /v1/orders
Idempotency-Key: 4f1c2b7e-...

# server: if the key was seen, return the original response
```

Use it whenever a retry could duplicate a side effect — payments, orders, emails. It is the single most valuable HTTP header most engineers have never sent.

## Testing without the network

Never let your test suite call a real API. Two techniques:

```python
# 1. inject a session, fake it in tests
class Api:
    def __init__(self, session=requests):
        self.session = session

    def orders(self):
        return self.session.get(URL, timeout=10).json()

# test
class FakeSession:
    def get(self, url, timeout):
        return FakeResponse({"items": []})

def test_orders_empty():
    assert Api(FakeSession()).orders() == []
```

```python
# 2. record real responses once, replay them (VCR-style)
```

The first is enough for this course and teaches the design lesson: pass your dependencies in, do not reach for a global. A class that hard-codes `requests.get` cannot be tested offline, and offline tests are the only ones that run in CI reliably.

:::practice "Wrap a public API"
Pick a free, keyless API (for example `https://api.github.com/repos/python/cpython`).

Write `client.py` with:
- `get_json(url)` with a timeout and a clear error message;
- a function that fetches one repo and returns `(stars, open_issues, language)`;
- validation that missing fields raise a message naming the field;
- a `main` that prints one line and exits 66 if the repo is missing (404).

Then run it against a repo that does not exist and paste the exact stderr. That error is the deliverable.
:::

## What good looks like

Good API code sets timeouts, checks status codes by category, validates every field it uses, paginates fully, honours rate limits, and never logs a token. It separates the transport (a session, injectable) from the logic, so tests run offline.

The professional habit: assume the remote service will be slow, wrong, and briefly down — and decide now what your program does in each case, rather than discovering it during a demo.

:::resources
WATCH | Talking to APIs — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+talking+apis | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
