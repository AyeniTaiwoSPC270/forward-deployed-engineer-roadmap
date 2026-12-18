# Real time: websockets and their responsibilities

> A websocket is a long-lived connection with its own state, its own authentication problem and its own scaling problem. It is not a faster HTTP request.

## When to use one

Three signals.

**Bidirectional and frequent**: a chat, a collaborative editor, a game. Messages flow both ways, often.

**Server push with low latency**: live dashboards, notifications, trading prices where a 5-second poll is too slow.

**Many small updates**: a poll every second costs a request per client per second; one connection costs a handshake.

When not to: a progress bar (use SSE), an occasional notification (poll), a request that returns once (HTTP). A websocket for a one-shot response is complexity for nothing.

## The handshake and authentication

The browser's `WebSocket` API cannot set headers, so you cannot send `Authorization: Bearer`. Three options.

**A token in the query string**: simple, and it lands in logs and browser history. Acceptable only for a short-lived, single-use ticket.

**A cookie**: works, and needs CSRF consideration and `SameSite` configured for the cross-origin case.

**A ticket endpoint**: the client authenticates over HTTP, receives a one-time token valid for 30 seconds, and connects with it. The server exchanges it for a session. This is the pattern to prefer.

```python
@app.post("/ws-ticket")
async def ws_ticket(user: User = Depends(current_user)):
    ticket = secrets.token_urlsafe(24)
    await redis.set(f"wsticket:{ticket}", user.id, ex=30)
    return {"ticket": ticket}

@app.websocket("/ws")
async def ws(websocket: WebSocket):
    ticket = websocket.query_params.get("ticket")
    user_id = await redis.getdel(f"wsticket:{ticket}") if ticket else None
    if user_id is None:
        await websocket.close(code=4401)
        return
    await websocket.accept()
```

`getdel` makes the ticket single-use. Without it, a leaked ticket is a session.

## Connection lifecycle

Four things a connection needs that a request does not.

**A heartbeat.** Proxies close idle connections after 60 seconds. Send a ping every 20–30 seconds and close if no pong. Browsers answer pings automatically at the protocol level.

**A read timeout.** A client that stops reading can hold a send buffer forever.

**Cleanup on disconnect.** Remove the connection from the registry, release subscriptions, decrement a gauge.

**Backpressure.** If a client is slow, `send` queues in memory. Queue limits and a policy — drop the client, or drop messages — prevent a slow client from consuming the server's heap.

```python
try:
    while True:
        msg = await asyncio.wait_for(ws.receive_text(), timeout=60)
        await handle(ws, msg)
except (WebSocketDisconnect, asyncio.TimeoutError):
    await registry.remove(ws)
```

## Fan-out, and the scaling wall

One process holds its connections in memory. With four workers, a message published by worker 1 reaches only the clients connected to worker 1.

Solutions, in increasing sophistication.

**Sticky sessions**: a client always reaches the same worker. Works, breaks on deploys and autoscaling.

**A pub/sub bus**: each worker subscribes to Redis (or NATS, or Postgres `LISTEN/NOTIFY`) and rebroadcasts to its own connections.

```python
async def subscribe():
    pubsub = redis.pubsub()
    await pubsub.subscribe("orders")
    async for message in pubsub.listen():
        if message["type"] == "message":
            await registry.broadcast(message["data"])
```

**A dedicated realtime service**: separate from the request/response API, scaled independently, often with a managed service.

`NOTIFY` has a payload limit (8,000 bytes) and no delivery guarantee; it is fine for small signals ("order 42 changed"), not for data.

## Rooms and subscriptions

Most realtime features are "send this to everyone interested in X". A subscription registry:

```python
class Rooms:
    def __init__(self):
        self.rooms: dict[str, set[WebSocket]] = defaultdict(set)
    def join(self, room: str, ws: WebSocket):
        self.rooms[room].add(ws)
    def leave(self, room: str, ws: WebSocket):
        self.rooms[room].discard(ws)
    async def publish(self, room: str, msg: dict):
        for ws in list(self.rooms[room]):
            try:
                await ws.send_json(msg)
            except Exception:
                self.rooms[room].discard(ws)
```

The `list(...)` copy is deliberate: mutating a set while iterating raises. The per-connection try is deliberate: one dead socket must not stop the broadcast.

Authorise room joins. `rooms.join("tenant:43")` must check that the user belongs to tenant 43; otherwise the subscription is the vulnerability.

## Message design

Every message needs a type and, ideally, a version.

```json
{"type": "order.updated", "v": 1, "id": "8821", "status": "paid"}
```

Rules:

- **Type first**, so clients can dispatch without guessing.
- **Ids, not whole objects**, when the client can refetch. Sending the full object on every change is bandwidth you cannot reclaim.
- **Sequence numbers** for ordered streams, so a client can detect a gap and resync.
- **No secrets in the payload**; the socket is as public as any response.

## Reconnection

Connections drop: laptops sleep, mobile networks switch, deploys restart the server.

The client must reconnect with exponential backoff and jitter, and must resync state on reconnect, because messages were missed. A sequence number or a "last seen" timestamp makes the resync a delta rather than a full reload.

On the server, a graceful shutdown sends a close frame with a code the client can distinguish, so it reconnects immediately rather than backing off for a minute.

## Testing

- **Handshake**: invalid ticket rejected with a close code; valid ticket accepted once and only once.
- **Heartbeat**: idle connection stays open past the proxy timeout.
- **Fan-out**: two clients, one publishes, both receive.
- **Isolation**: a client cannot subscribe to another tenant's room.
- **Slow client**: a client that stops reading does not grow memory without bound.
- **Reconnect**: kill the server, verify the client reconnects and resyncs.

Load test with many concurrent sockets, not many requests. The failure mode is different: it is file descriptors, memory per connection and fan-out cost, not request throughput.

## The honest cost

Websockets are the most operationally demanding feature in a typical backend: stateful, hard to load balance, easy to leak, and they interact badly with deploys. Use them when the product genuinely needs sub-second bidirectional updates, and prefer SSE or polling when it does not.

:::practice "Build a minimal realtime feature"
1. Implement the ticket handshake and reject an invalid ticket.
2. Add a heartbeat and verify the connection survives a 90-second idle period.
3. Implement rooms with an authorisation check on join.
4. Run two workers with Redis pub/sub and verify fan-out across them.
5. Simulate a slow client and observe memory and the disconnect policy.
6. Kill and restart the server; verify client reconnect and resync.
:::

:::resources
WATCH | Real time: websockets and their responsibilities — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+real+time+websockets+their+responsibilities | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Authentication uses a single-use ticket, not a token in the URL.
- Every connection has a heartbeat, a timeout, and cleanup on disconnect.
- Room subscriptions are authorised, and cross-worker fan-out is tested.
:::
