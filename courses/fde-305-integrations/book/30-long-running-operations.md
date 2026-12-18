# Long-running operations and status endpoints

> Some operations take minutes: a report, a bulk import, a bank verification. An HTTP request is the wrong container for that, and the alternative is a small protocol of your own.

## Why not just wait

- Proxies and load balancers time out at 30 to 60 seconds, often silently.
- A mobile client loses the connection when the screen locks.
- A server restart kills the request and any in-memory progress.
- The user sees a spinner and refreshes, starting the work twice.

The operational answer is: accept the request, return a handle, and let the client poll or subscribe.

## The three-part protocol

**Submit.**

```http
POST /v1/reports
Idempotency-Key: 7c0e...
202 Accepted
{ "id": "r_9f2", "status": "queued", "status_url": "/v1/reports/r_9f2" }
```

**Poll.**

```http
GET /v1/reports/r_9f2
{ "id": "r_9f2", "status": "running", "progress": 0.42, "eta_seconds": 40 }
```

**Collect.**

```json
{ "id": "r_9f2", "status": "succeeded", "result_url": "/files/r_9f2.csv", "expires_at": "..." }
```

States: `queued`, `running`, `succeeded`, `failed`, `cancelled`, `expired`. Each has a defined meaning and a defined next action.

## The 202 and the Location header

- Return `202 Accepted` with a `Location` header pointing at the status resource.
- Include an `id` the client can store, because the connection may drop before the body arrives.
- The submit must be idempotent: a retry with the same key returns the same id, not a second job.

That last point is the one that prevents duplicate reports that cost money at a data provider.

## Polling politely

- Return `Retry-After` with the poll response, and honour it in the client.
- Use backoff: 1 s, 2 s, 4 s, capped at 30 s.
- Support `HEAD` for a cheap status check.
- Allow long-poll or webhook subscription instead of fast polling, where the client can receive it.

A client that polls every 200 ms for a three-minute job makes 900 requests. Multiply by 1,000 users and it is an outage.

## Webhooks for completion

Better than polling when the client can receive a callback:

- Register a callback URL with a signing secret at submit time.
- Send one event on terminal state, with the same id.
- Retry the callback with backoff, and record delivery attempts.
- Keep the status endpoint working regardless, because callbacks are lost.

The combination — callback for latency, polling for correctness — is the same pattern as Chapter 16.

## Progress that is honest

Progress is a promise. If you show 42%, the work must be roughly 42% done.

- Derive progress from completed units, not elapsed time.
- Do not jump from 0 to 100 with a fake animation.
- If you cannot estimate, show an indeterminate state and an elapsed time.
- Expose the current step in words: "generating pages 12 of 40".

Users tolerate a slow job that is visibly progressing. They refresh a job that looks stuck.

## Cancellation

Long jobs need a cancel:

- `DELETE /v1/reports/r_9f2` sets a cancellation flag.
- The worker checks the flag between units, not mid-transaction.
- State becomes `cancelled`, and partial artefacts are cleaned up.
- A cancelled job's idempotency key must not be reused for a different request.

## Expiry and cleanup

- Results expire (a day is typical); the status resource says when.
- A periodic job deletes expired artefacts and their rows.
- A client that polls after expiry gets `410 Gone` with a clear message.

Without expiry, storage grows without bound and someone finds a two-year-old report in a public bucket.

## Where the work runs

- A queue plus a worker (Chapter 10), not a background thread in the web process.
- A job record in the database with state, attempts, and the requesting user.
- The worker writes progress to the job record at intervals, not on every unit.
- A heartbeat so a stuck job is detectable.

## Failure and retry

- A failed job reports an error code and a human message, and can be retried by the user.
- Automatic retries are fine for transient failures, with the same id.
- A job that fails permanently must not retry forever; dead-letter it and tell the user.
- Partial success must be stated: "38 of 40 records imported; 2 failed, see the report".

## Access control on the handle

A status URL is a capability. Protect it:

- Require the same session or token as the submit.
- Do not rely on an unguessable id alone, though a random id helps.
- A result URL is signed and short-lived, especially for files with personal data.
- Log who downloaded which result.

## Testing long operations

- Submit twice with the same key: one job, one result.
- Poll during running, after success, and after expiry.
- Kill the worker mid-job: the job resumes or fails cleanly.
- Cancel during running: the job stops between units.
- A callback is delivered twice: one state change.

:::practice "Build the protocol"
1. Implement submit returning 202 with a location and an idempotency key.
2. Add a status endpoint with states, progress, and `Retry-After`.
3. Make the worker write progress and support cancellation.
4. Add expiry and a cleanup job.
5. Test submit twice, kill mid-run, and poll after expiry.
:::

:::resources
WATCH | Long-running operations — 202, status, and cancellation (search: async rest api long running operation 202 status polling) | https://www.youtube.com/results?search_query=async+rest+api+long+running+operation+202+status+polling | list the six states
READ | the chapter's protocol after the video | — | draw your submit and poll
:::

:::checklist
- Long jobs return 202 with an id, a location, and an idempotency key.
- Status has defined states, honest progress, and `Retry-After`.
- Callbacks are supported where possible, with polling as the guarantee.
- Cancellation and expiry are implemented, with cleanup.
- Access to the handle and the result is authorised and logged.
