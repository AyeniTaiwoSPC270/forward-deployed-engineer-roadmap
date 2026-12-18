# The network is an optimisation

> Treat the network as a cache refresh, not a dependency. If a screen cannot render without a request, it is broken on a train, in a lift, and in half the buildings your client owns.

## The inversion

The web habit is request-first: mount a screen, show a spinner, fetch, render. On mobile that habit produces an app that is useless exactly when it is most needed — the technician in a basement, the nurse in a lift, the driver between towns.

The inversion is to make the local database the source of truth for reads:

1. The screen queries local data and paints immediately.
2. A sync runs in the background and writes new data to the same database.
3. The screen re-renders because the database changed.
4. The user never sees a spinner for data they already have.

The network still matters. It is how the local copy gets updated. But it is no longer on the render path.

## Decide per screen, not per app

"Offline support" is not one feature. Each screen falls into one of four classes, and the class determines the design:

| Class | Behaviour with no network | Example |
|---|---|---|
| Read-only cached | show last known data with a timestamp | order history, price list |
| Read-write local-first | accept input, queue the write | inspection form, note |
| Read-only live | explicit "needs connection" with retry | live chat, payment authorisation |
| Mixed | local data plus live status | delivery list with map |

Write the class next to each screen in the design. It settles arguments early and stops the classic mistake of building a beautiful offline flow for the one screen that genuinely needs to be live.

## The reachability signal is a hint

`NetInfo` tells you whether there is an interface and, usually, whether the internet is reachable. It does not tell you whether your API is reachable, whether the request will succeed, or whether the connection is fast enough to matter.

Consequences:

- Never gate a request on reachability; attempt it and handle failure.
- A "connected" phone behind a captive portal will fail every request. Treat a request failure as the source of truth.
- Reachability flapping (a train entering a tunnel) produces dozens of events. Debounce and coalesce.
- The expensive call is the one that keeps a radio awake. Batch and back off, because battery is a product feature.

```ts
// a request-level circuit breaker, not a connectivity flag
let failures = 0;
function note(result: 'ok' | 'fail') {
  failures = result === 'ok' ? 0 : failures + 1;
}
const backoffMs = () => Math.min(60_000, 1_000 * 2 ** failures) + Math.random() * 500;
```

## Request budgets and timeouts

Mobile requests fail in slow, nasty ways: the socket opens and never answers, DNS resolves to nothing, a proxy holds the connection. Every request needs a timeout, and every screen needs a maximum wait before it shows local data.

Practical defaults for field apps:

- Connect timeout 5 s, total timeout 15 s for normal calls.
- Uploads with photos: 60 s, with progress and cancel.
- Retry only idempotent reads automatically; writes go through the outbox with an idempotency key.
- Maximum three automatic retries, then surface the state.
- Never retry a 4xx except 408 and 429.

Retrying a write is the dangerous one. Without an idempotency key, a timeout followed by a retry creates duplicates — the single most common mobile data bug in client systems.

## Data volume is a constraint

Mobile data is metered, and a photo upload can cost more than a client expects. Design for bytes:

- Ask for `limit` and `fields` on list endpoints; do not fetch 400 rows to show 20.
- Send images at display size, not camera size. A 12 MP JPEG is 4 MB; the thumbnail needs 40 KB.
- Compress and resize before upload, and keep one compressed copy for retry.
- Use `ETag` or version checks so sync returns changes, not everything.
- Show the user what a large upload will cost when on a metered connection, if the app can tell.

A tenfold reduction in payload is usually available with no product change.

## Multi-region and weak-signal realities

Some of your users will be in places where a request takes eight seconds. Optimise for the worst case:

- Send only the fields the screen uses.
- Prefer one request that returns a screen's data over five small ones, because each pays connection setup.
- Use HTTP keep-alive and a single client instance.
- Consider a small edge cache or CDN for reference data (price lists, catalogues) so it does not touch your origin.
- Cache images on disk with a bounded cache; the second view must not re-download.

## When to refuse

Honesty beats a fake loading state. If a screen needs the network, say so in one line, offer retry, and explain what is still available offline. "You can add notes; they will send when you are back online" is a good message. An infinite spinner is not.

:::practice "Measure the inversion"
1. Pick three screens and label each read-only cached, local-first, live, or mixed.
2. Change one request-first screen to paint from SQLite, then refresh.
3. Add a 15 s timeout and a circuit breaker to your API client.
4. Throttle the network to 3G and note what the user sees at 0, 2, and 10 seconds.
5. Measure the payload of your list endpoint and cut it by half.
:::

:::resources
WATCH | The network as an optimisation — local-first reads and request failures (search: offline first architecture mobile app local first data) | https://www.youtube.com/results?search_query=offline+first+architecture+mobile+app+local+first+data | explain why reachability is only a hint
READ | Expo documentation, "Network" | — | add a timeout to every call
:::

:::checklist
- Every screen has a declared offline class.
- Reads come from the local database, with background refresh.
- Requests have timeouts, limited retries, and backoff.
- Writes are never retried without an idempotency key.
- Payloads are measured, and reference data is cached at the edge.
