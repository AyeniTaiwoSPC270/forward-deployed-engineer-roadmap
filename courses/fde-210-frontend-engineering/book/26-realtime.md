# Realtime, without the chaos

> "Just add a websocket" is the beginning of a sync problem, not the end of one. Live data means deciding what the client holds, what the server is authoritative for, and what happens when the two disagree.

## Three transports

**Polling**: refetch every N seconds. Boring, works everywhere, costs requests. Fine for a dashboard refreshing every 30 s.

**Server-sent events (SSE)**: a one-way stream over HTTP. Simple, auto-reconnects, works through proxies, no extra protocol. Right for notifications, progress, and read-only feeds.

```js
const es = new EventSource("/api/events");
es.onmessage = (e) => applyEvent(JSON.parse(e.data));
```

**WebSockets**: bidirectional, low latency, stateful. Right for chat, collaborative editing, presence. You own reconnection, heartbeats, and auth refresh.

Start with the simplest that meets the freshness requirement. Most "realtime" needs are 10-second polling.

## What the client should hold

The critical decision: is the client's copy a **cache of server truth** or a **replica that can diverge**?

Cache: the server sends the new state, the client replaces it. Simple, and every event is a full record.

Replica: the server sends deltas and the client applies them in order. Efficient, and any missed message corrupts the state permanently.

For most product UIs, send full records on change and let the cache replace them. Deltas are for collaborative text and high-frequency presence, where the bandwidth matters and you can afford operational transforms or CRDTs.

```ts
// full record: idempotent, order-independent, simple
onEvent((e) => queryClient.setQueryData(["order", e.id], e.order));

// delta: requires ordering, gap detection, and a resync path
```

## Reconnection is not optional

Every connection drops: a laptop sleeps, a train enters a tunnel, a proxy times out at 60 s.

```ts
function connect() {
  const ws = new WebSocket(url);
  ws.onopen = () => { backoff.reset(); send({ type: "auth", token }); };
  ws.onclose = () => setTimeout(connect, backoff.next());
  ws.onmessage = (e) => handle(JSON.parse(e.data));
}
```

Requirements:

- **Exponential backoff with jitter**, so a server restart does not produce a thundering herd.
- **Heartbeat**: a ping every 30 s and a timeout if no pong, so a dead connection is detected rather than waited on.
- **Resync on reconnect**: refetch the current state, do not assume you missed nothing.

```ts
ws.onopen = () => {
  backoff.reset();
  queryClient.invalidateQueries();   // the cheap correct answer
};
```

Selective invalidation is an optimisation; invalidating everything on reconnect is correct and costs one round of requests.

## Ordering and duplicates

Messages can arrive out of order, twice, or not at all.

- **Sequence numbers per resource**, and drop anything older than the version you hold.
- **Monotonic version fields** (`updatedAt`, `revision`) rather than trusting arrival order.
- **Idempotent handlers**: applying the same update twice must produce the same state.

```ts
const apply = (current: Order, incoming: Order) =>
  incoming.revision > current.revision ? incoming : current;
```

## Optimistic writes and conflicts

A user edits a field while a socket update arrives. Two writes, one winner.

Three policies:

**Last write wins**: simple, loses data silently. Acceptable for presence and cursor position.

**Server rejects stale writes**: the client sends the version it edited, the server returns 409 with the current record. The UI shows the conflict.

**Field-level merge**: each field carries its own version. Most work, best experience for forms.

```ts
await api.updateOrder(id, { ...changes, expectedRevision: order.revision });
// on 409: show "This record changed" with a diff and a reload action
```

Whatever the policy, the UI must show *something* on conflict. Silent overwrite is the bug users report as "it reverted my edit".

## Presence and typing indicators

Presence is high-frequency, low-value data. Treat it separately.

- Do not persist it; it expires.
- Throttle to a few updates per second.
- Never let a stale presence block an action.
- Clean it up on disconnect with a timeout, because clients vanish without a goodbye.

```ts
const presence = new Map<string, { userId: string; at: number }>();
setInterval(() => { for (const [k, v] of presence) if (Date.now() - v.at > 30_000) presence.delete(k); }, 10_000);
```

## Auth on a long-lived connection

Tokens expire while a socket is open. Two options: refresh the token and reauthenticate over the socket, or reconnect with the new token. Reconnecting is simpler and reuses the resync path.

```ts
onTokenRefresh(() => { ws.close(); /* connect() re-authenticates */ });
```

Do not put a long-lived token in the URL query string: it lands in logs and referrers.

## Scaling notes for the frontend engineer

The frontend cares because the behaviour is visible.

- Multiple server instances need a shared pub/sub layer, or a client connected to instance A misses events from B.
- A load balancer with a 60 s idle timeout will kill a quiet socket: send heartbeats under it.
- Reconnect storms after a deploy: backoff plus jitter, and ideally a "reconnecting" banner.

If the app shows live data intermittently — sometimes updating, sometimes not — suspect instance fan-out and sticky sessions before the client code.

## Testing realtime

- **Kill the connection** in devtools and verify the banner, backoff, and resync.
- **Send duplicate events** and check the state does not double-apply.
- **Send an out-of-order event** and check the version guard rejects it.
- **Edit concurrently** in two tabs and check the conflict path.
- **Leave a tab open overnight** and confirm the connection is still alive in the morning.

Five tests that catch nearly every realtime bug that reaches production.

:::practice "Live, but honest"
1. Add SSE for a notification feed and render new items without a refresh.
2. Implement exponential backoff with jitter and log each attempt.
3. Add a heartbeat and detect a dead connection within 45 s.
4. Resync the cache on reconnect and verify no event was missed.
5. Simulate a duplicate and an out-of-order event; prove the state is correct.
6. Build a two-tab edit conflict and show the 409 path.
:::

:::resources
WATCH | Realtime, without the chaos — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+realtime+without+chaos | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Reconnect uses backoff with jitter and resyncs state rather than assuming continuity.
- Messages are version-guarded, so duplicates and reordering are harmless.
- Conflicting writes surface a visible resolution path, never a silent overwrite.
:::
