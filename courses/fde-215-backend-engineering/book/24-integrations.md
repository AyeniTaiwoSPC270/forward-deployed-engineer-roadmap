# Integrating with someone else's service

> Most FDE work is glue: their API, your data, a webhook in the middle. The failures are predictable — timeouts, duplicates, out-of-order events, and a credential that expires at the worst moment.

## Assume every call can fail

A third-party API will be slow, rate-limit you, return 500, and change a field without warning. The design that survives:

- **Timeouts** on every call, shorter than your own request timeout.
- **Retries** with jitter, on transient failures only.
- **A circuit breaker** so a dead dependency does not consume your capacity.
- **A queue** for anything slow, so the user is not waiting on them.
- **Idempotency keys** so a retry does not duplicate the effect.

The last one is the most commonly skipped and the most important for anything that moves money or sends messages.

## Idempotency on their side

Most payment and order APIs accept an `Idempotency-Key` header. Use a value derived from your own operation, not a fresh UUID per attempt.

```python
key = f"charge:{order.id}:{order.version}"
resp = await client.post("/charges", json=payload,
                         headers={"Idempotency-Key": key},
                         timeout=10)
```

Retrying the same key is safe; retrying with a new key charges twice. Derive the key from the business operation, and store the result so a later retry returns the same answer even if their endpoint has expired the key.

## Webhooks in

A webhook is an HTTP request from a third party to your server, and it is untrusted input with a retry policy.

**Verify the signature.** Every serious provider signs the body with a shared secret.

```python
def verify(body: bytes, header: str, secret: str) -> bool:
    ts, _, sig = header.partition(",")[0].partition("=")[2], None, None
    # provider-specific: usually hmac(secret, f"{ts}.{body}")
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, provided_sig)
```

Use a constant-time comparison. Check the timestamp is recent (five minutes) to stop replay. Verify the raw body, before JSON parsing, or the bytes will not match.

**Return 200 fast, process later.** The provider times out in 5–30 seconds and retries. Verify, write the event to a table, return 200, and process it in a worker.

```python
@app.post("/webhooks/provider")
async def hook(request: Request, db: Db):
    body = await request.body()
    if not verify(body, request.headers.get("x-signature", ""), SECRET):
        raise HTTPException(401)
    event = json.loads(body)
    await db.execute(
        "INSERT INTO webhook_events (id, type, payload) VALUES ($1,$2,$3) ON CONFLICT DO NOTHING",
        event["id"], event["type"], json.dumps(event),
    )
    return {"ok": True}
```

The `ON CONFLICT DO NOTHING` on the provider's event id is what makes duplicate deliveries harmless. Providers deliver at least once, and often more than once.

**Handle out-of-order events.** A `payment.succeeded` can arrive before `payment.created`. Either process by the event's timestamp with a state machine that rejects invalid transitions, or fetch the current state from their API rather than trusting the event body.

```python
def apply(event, order):
    if event["type"] == "payment.succeeded" and order.status == "pending":
        order.status = "paid"
    # otherwise: ignore and log; it is stale or duplicated
```

**Reconcile periodically.** Webhooks get lost. A daily job that lists recent objects from their API and compares with your state catches the gap that a webhook never filled. This is the safety net nobody builds until the first missing order.

## Webhooks out

If you send webhooks, the obligations mirror what you want from others.

- **Sign** every request, and document the verification.
- **Retry** with backoff for hours or days; a client down for maintenance must not lose events.
- **Disable endpoints** that fail repeatedly, with a notification to the client.
- **Send a stable event id**, so clients can deduplicate.
- **Order is not guaranteed**; say so, and include a sequence number or timestamp.
- **A delivery log** the client can inspect, with a manual replay button.

## Credentials and rotation

Third-party credentials expire, get rotated, and get revoked.

- **Store in a secrets manager**, not in the database in plaintext.
- **Refresh tokens** proactively, before expiry, with a lock so ten workers do not all refresh at once.
- **Handle 401 by refreshing once and retrying**, then failing loudly. A refresh loop against a revoked token is a self-inflicted outage.
- **Per-tenant credentials** when each client brings their own account — encrypt at rest, decrypt per use, never log.

```python
async def get_token(tenant_id):
    async with lock(f"token:{tenant_id}"):
        tok = await store.get(tenant_id)
        if tok and tok.expires_at > now() + 60:
            return tok.access
        tok = await refresh(tenant_id)
        await store.put(tenant_id, tok)
        return tok.access
```

## Their API is not your contract

Field names change, rate limits tighten, endpoints get deprecated. Defend with:

**A thin client layer** with one function per operation, so a provider change touches one file.

**Response validation** on the fields you depend on, failing with a clear error rather than a `KeyError` deep in the handler.

**Contract tests against recorded responses**, so a shape change is visible before it is an incident.

**A feature flag to disable the integration**, so a provider outage degrades rather than takes you down.

## Rate limits and quotas

Read their documentation and encode the limit.

- **A client-side limiter** at 80% of their limit, so bursts do not trip it.
- **Respect `Retry-After`** on 429.
- **Batch** where supported: 100 items per call is 100 times fewer requests.
- **Cache** what does not change, with respect for their terms.

The failure mode is a backfill that runs 50 requests per second against a 10 rps limit, gets banned, and takes the whole integration down for an hour.

## Testing an integration

- **Recorded responses** for the happy path and every error you handle.
- **A fake server** for the timeout, the 429, the 500, the malformed body.
- **A webhook replay** with a duplicate id and an out-of-order pair.
- **A signature test** with a wrong secret and an old timestamp.
- **A reconciliation test** where a webhook is dropped and the job repairs it.

Six cases, and they cover nearly every integration incident.

:::practice "Build one integration properly"
1. Wrap a third-party API in a client with timeouts, retries and a circuit breaker.
2. Add an idempotency key derived from your own operation.
3. Implement a signed webhook endpoint that stores and returns 200 immediately.
4. Process the stored event in a worker, idempotently.
5. Send a duplicate and an out-of-order event; verify both are handled.
6. Add a daily reconciliation job and delete a webhook row to prove it repairs the gap.
:::

:::resources
WATCH | Integrating with someone else's service — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+integrating+someone+else%27s+service | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every outbound call has a timeout, retries with jitter, and an idempotency key where the effect matters.
- Webhooks are signature-verified, stored before processing, and idempotent by event id.
- A reconciliation job covers the events that never arrive.
:::
