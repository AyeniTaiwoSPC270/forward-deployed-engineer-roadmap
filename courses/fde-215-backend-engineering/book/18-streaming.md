# Files, streams, and payloads that do not fit in memory

> `await file.read()` on a 2 GB upload is how a service with 4 GB of RAM dies. Streaming is the difference between a constant memory footprint and a crash that depends on file size.

## Uploads

The wrong version:

```python
@app.post("/upload")
async def upload(file: UploadFile):
    data = await file.read()          # whole file in memory
    await storage.put(file.filename, data)
```

With ten concurrent 500 MB uploads, that is 5 GB of resident memory and an OOM kill. The framework's spooled file may already be on disk, but `read()` brings it all back.

The right version: copy in chunks.

```python
@app.post("/upload")
async def upload(file: UploadFile):
    size = 0
    async with storage.open_write(file.filename) as out:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_BYTES:
                raise HTTPException(413, "file too large")
            await out.write(chunk)
    return {"bytes": size}
```

Three properties: constant memory, an enforced size limit, and a streaming write to storage.

## Limits before reading

The cheapest defence is to reject large requests before the body arrives.

```python
# nginx
client_max_body_size 25m;

# application middleware
@app.middleware("http")
async def limit_body(request: Request, call_next):
    length = request.headers.get("content-length")
    if length and int(length) > MAX_BYTES:
        return JSONResponse({"detail": "too large"}, status_code=413)
    return await call_next(request)
```

`Content-Length` can lie or be absent (chunked encoding), so the chunk loop must also enforce the limit. Two layers, both cheap.

## Streaming responses

A large export should be generated as it is sent.

```python
@app.get("/export")
async def export(db: Db):
    async def rows():
        yield "id,total,created_at\n"
        async for row in db.stream("SELECT id, total, created_at FROM orders"):
            yield f"{row.id},{row.total},{row.created_at.isoformat()}\n"
    return StreamingResponse(rows(), media_type="text/csv")
```

The database driver must support streaming — a normal `fetchall` loads everything first, which defeats the purpose. In SQLAlchemy, use `stream()` with a server-side cursor.

Two consequences of streaming: the status code is sent before the body, so an error mid-stream cannot become a 500 — the client sees a truncated file. And `Content-Length` is unknown, so no progress bar.

The fix for both: write to object storage for large exports, return a signed URL. Streaming is for data that must arrive incrementally (a feed, a live log); a 500 MB CSV is better as a job.

## Server-sent events

For progress updates and live feeds, SSE is simpler than websockets: one direction, plain HTTP, works through proxies.

```python
@app.get("/jobs/{id}/events")
async def events(id: str):
    async def stream():
        while True:
            status = await job_status(id)
            yield f"data: {json.dumps(status)}\n\n"
            if status["state"] in ("done", "failed"):
                break
            await asyncio.sleep(1)
    return StreamingResponse(stream(), media_type="text/event-stream")
```

Headers that matter: `Cache-Control: no-cache`, and no buffering in the proxy (`X-Accel-Buffering: no` for nginx). A buffered SSE stream delivers everything at once when the connection closes, which looks like a broken feature.

## Downloads and ranges

For large files, support `Range` requests so a client can resume and so video can seek.

```python
@app.get("/files/{key}")
async def download(key: str, request: Request):
    size = await storage.size(key)
    rng = request.headers.get("range")
    if not rng:
        return StreamingResponse(storage.stream(key), headers={"Content-Length": str(size)})
    start_s, _, end_s = rng.replace("bytes=", "").partition("-")
    start = int(start_s); end = int(end_s) if end_s else size - 1
    return StreamingResponse(
        storage.stream(key, start, end - start + 1),
        status_code=206,
        headers={"Content-Range": f"bytes {start}-{end}/{size}",
                 "Accept-Ranges": "bytes",
                 "Content-Length": str(end - start + 1)},
    )
```

Serving files from object storage with a signed URL is usually better than proxying bytes through your application: it removes the bandwidth cost, the worker occupancy, and the range-handling code.

## The worker-occupancy problem

A streaming response holds a worker for its whole duration. A thousand slow clients streaming a 1 MB/s report occupy capacity that requests need.

Mitigations:

- **Cap concurrent streams** with a semaphore, and return 503 beyond it.
- **Time-box** streams; a client that stops reading should be disconnected after a timeout.
- **Serve large content from the CDN or object storage**, not the app.
- **Detect slow consumers**: if the write buffer is full for too long, close.

The failure mode to know: a client that opens a stream and never reads. TCP backpressure means your `await send()` never completes, and the request never finishes. A timeout on the stream is the only defence.

## Chunked JSON

Sometimes the response is a list too big to build in memory. Newline-delimited JSON streams row by row:

```python
async def ndjson(db):
    async for row in db.stream(SQL):
        yield json.dumps(row) + "\n"
```

The client reads line by line and can start processing before the response finishes. It is less standard than a JSON array, and it is the right format for exports over about 10 MB.

## Testing streams

- **Large payload**: upload 100 MB with a 10 MB limit; assert 413 and constant memory.
- **Truncated client**: disconnect mid-download; assert the server stops and releases the worker.
- **Slow consumer**: read at 1 KB/s; assert the timeout fires.
- **Range**: request `bytes=100-199`; assert 206, the correct length, and the correct bytes.
- **Error mid-stream**: force an exception; assert the connection closes rather than hanging.

:::practice "Stream one thing"
1. Implement a chunked upload with a size limit; measure memory with a 500 MB file.
2. Implement an NDJSON export with a server-side cursor; compare memory with `fetchall`.
3. Add an SSE progress endpoint for a job.
4. Add `Range` support to a download and test a partial request.
5. Add a semaphore and a timeout to streaming responses.
6. Disconnect a client mid-stream and verify the worker is released.
:::

:::resources
WATCH | Files, streams, and payloads that do not fit in memory — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+files+streams+payloads+fit+memory | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- No handler reads a whole upload or result set into memory.
- Large exports go through object storage or a job, not a long-lived response.
- Streams have a concurrency cap, a timeout, and a test for a disconnected client.
:::
