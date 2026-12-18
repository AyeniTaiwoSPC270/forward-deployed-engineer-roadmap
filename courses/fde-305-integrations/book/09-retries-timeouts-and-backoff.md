# Retries, timeouts, and backoff

> A retry is a bet that the failure was temporary. Most retry bugs come from placing that bet on the wrong failure, with the wrong timing, and no limit.

## Classify before you retry

Every failure is one of three kinds, and only one should be retried automatically:

| Kind | Examples | Retry? |
|---|---|---|
| Transient | connection reset, 502/503/504, 429, timeout | Yes, with backoff |
| Permanent | 400, 401, 403, 404, 422 | No, fix the cause |
| Unknown | timeout after send, no response | Only with idempotency |

Retrying a permanent error multiplies load and hides the defect. Retrying an unknown outcome without a key creates duplicates. The classification belongs in one function, used everywhere:

```ts
const retryable = (r: Response | Error) =>
  r instanceof NetworkError ||
  r instanceof TimeoutError ||
  [408, 425, 429, 500, 502, 503, 504].includes(r.status);
```

Never retry `POST` blindly. If the operation has side effects and no idempotency key, a retry is a coin flip on duplication.

## Timeouts are per phase

A request can hang at several points, and one timeout for all of them gives bad information:

- **Connect timeout**: 3–5 s. The host is unreachable.
- **TLS handshake**: included in connect in most clients.
- **Response headers**: 10–15 s for normal APIs.
- **Total request**: a hard cap, so a slow trickle cannot hang forever.
- **Idle read**: for streams, a gap limit.

Set all of them. A client with only a total timeout will wait 60 seconds on a dead host when it could have failed in five.

## Backoff with jitter

When a service is struggling, retries make it worse. Exponential backoff with jitter spreads the load:

```ts
const delay = (attempt: number, base = 500, cap = 30_000) => {
  const exp = Math.min(cap, base * 2 ** attempt);
  return Math.random() * exp;          // full jitter
};
```

- **Full jitter** (random between 0 and the cap) is simplest and performs well in practice.
- **Decorrelated jitter** is slightly better under heavy contention.
- **Cap the delay** so a user request does not wait minutes.
- **Honour `Retry-After`** when present; it is the server telling you its own schedule.

Without jitter, a thousand clients retry in lockstep and create a second outage when the first ends.

## Retry budgets

Retries need a budget per request and per dependency:

- **Per request**: 3 attempts for an interactive call, 5–8 for a background job with a long horizon.
- **Per dependency**: a rolling cap, for example "retries may not exceed 10% of successful calls". When the cap is hit, fail fast and let the breaker open.
- **Per tenant**: one client's retry storm should not starve others.

A retry budget is the difference between resilience and a self-inflicted denial of service.

## Where to retry

Retrying in three layers multiplies attempts: client × gateway × service = 27 tries for one user action.

Pick one layer per hop:

- **Client**: retry idempotent reads, with a small budget.
- **Gateway**: do not retry, or retry only connection failures.
- **Service**: retry calls to dependencies, where the context is known.
- **Queue**: retry via redelivery and a dead-letter queue, not in-process loops.

Write the policy down, because the default in most libraries is "retry three times", and three layers of that is a hazard.

## Timeouts that cascade

If service A calls B with a 10 s timeout, and B calls C with a 10 s timeout, then A's timeout may fire before C has even answered, and A's client retries while B is still waiting.

Rule: **downstream timeouts must be shorter than upstream ones**, with margin for processing. A common scheme: A waits 5 s, B waits 3 s, C waits 1.5 s.

Also pass a deadline: a header with the absolute time by which the whole operation must finish. The downstream can then refuse work it cannot complete, rather than starting it and failing.

## Retry and the user

The user is waiting, and a hidden retry loop looks like a hang.

- Show a state after the first failure ("Retrying…"), not a silent spinner.
- Give a cancel after a few seconds.
- After the budget, show the error with a retry action and what was preserved.
- Never block the UI thread while retrying; the app must stay responsive.

In a field app, the right answer after three failures is usually "saved locally, will send later" (Chapter 7 of the mobile book), not "error".

## Observability of retries

You cannot tune what you cannot see:

- Count attempts, not just requests, and the ratio of attempts to successes.
- Histogram of retry delays and final outcomes.
- Alert when the retry ratio rises above a threshold for a dependency.
- Log the attempt number with the request id, so a trace shows the whole sequence.

A rising retry ratio is the earliest signal of a degrading dependency, often hours before the error rate crosses an alert threshold.

## Testing retry behaviour

Use a fake that fails on a schedule:

- Fail twice, then succeed: the call succeeds with three attempts.
- Fail with 400: no retry.
- Fail with 429 with `Retry-After`: wait, then retry.
- Never succeed: the budget is exhausted and the error is surfaced.
- Timeout after commit: with an idempotency key, still one effect.

Lab 4 builds this with hidden tests, including the budget and the `Retry-After` handling.

:::practice "Tune one client"
1. Add connect and total timeouts to your HTTP client.
2. Classify errors and retry only the transient ones, with full jitter.
3. Add a per-request budget of three and a `Retry-After` path.
4. Propagate a deadline header to the downstream.
5. Instrument attempts and alert on a rising retry ratio.
:::

:::resources
WATCH | Retries and backoff — classification, jitter, and budgets (search: exponential backoff jitter retry budget best practices) | https://www.youtube.com/results?search_query=exponential+backoff+jitter+retry+budget+best+practices | list the three failure kinds
READ | AWS Architecture Blog, "Exponential Backoff and Jitter" | — | add jitter to one client
:::

:::checklist
- Failures are classified before any retry decision.
- Timeouts exist per phase, and downstream timeouts are shorter.
- Backoff is exponential with jitter, capped, and honours `Retry-After`.
- Retry budgets exist per request and per dependency.
- Retry attempts and ratios are measured and alerted.
