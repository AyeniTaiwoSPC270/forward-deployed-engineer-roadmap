# Lab 4 — Read a raw response

**Time:** 4 hours · **Weight:** 20% of the lab mark · **Due:** Saturday of week 7

## Goal

Write `httpinspect.py`, which reads a captured HTTP/1.1 response from a file, parses it, and
reports what the server actually sent — status, headers, decoded body size — plus the defects
that make caches and proxies behave strangely.

When something is wrong between your app and the browser, you will eventually look at raw bytes:
`curl -i`, a `tcpdump` capture, a log line. This lab is that moment, practised in advance.

## Input

A file containing one HTTP/1.1 response: status line, headers, blank line, body. Line endings are
`\r\n`; the parser must also accept `\n` alone.

```
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 13

Hello, world!
```

The body may be:

- **not chunked** — raw bytes, length given by `Content-Length` (or absent);
- **chunked** — `Transfer-Encoding: chunked`, body in `size` lines, data, then a `0` chunk and
  optional trailers.

Bytes are read in binary, so a body containing non-UTF-8 data must not crash the parser.

## Required interface

```bash
python httpinspect.py <response-file>
```

One JSON object on stdout:

```json
{
  "version": "HTTP/1.1",
  "status": 200,
  "reason": "OK",
  "headers": {"content-type": "text/html; charset=utf-8", "content-length": "13"},
  "chunked": false,
  "content_length": 13,
  "body_bytes": 13,
  "issues": []
}
```

- Header names are lowercased; values are stripped. Duplicate names are joined with `", "` in
  order of appearance.
- `content_length` is an integer, or `null` when the header is absent or not a number.
- `body_bytes` is the **decoded** body size: for a chunked body, the sum of the chunk data,
  excluding chunk framing and trailers.
- `issues` is a list of `{"kind": ..., "detail": ...}`, sorted by kind.

### Issue kinds

| Kind | Raised when |
|---|---|
| `bad_chunk` | a chunk size line is not valid hex, or the body ends mid-chunk |
| `chunked_with_length` | both `Transfer-Encoding: chunked` and `Content-Length` are present |
| `length_mismatch` | `content_length` is present and differs from `body_bytes` (non-chunked only) |
| `missing_content_type` | no `content-type` header |
| `redirect_without_location` | status is 3xx and there is no `location` header |
| `no_headers` | the header block is empty |
| `obsolete_line_folding` | a header line starts with a space or tab |

### Errors

- missing argument → exit 64, stderr message;
- file missing → exit 66;
- status line that does not start with `HTTP/` or has no numeric status → exit 65, stdout empty.

Exit **0** when `issues` is empty, **1** otherwise.

## Example

```bash
$ python httpinspect.py fixtures/chunked.txt
{"version": "HTTP/1.1", "status": 200, "reason": "OK", "headers": {"transfer-encoding": "chunked", "content-type": "text/plain"}, "chunked": true, "content_length": null, "body_bytes": 12, "issues": []}
```

## Acceptance criteria

1. Status line parsed into version, integer status, reason.
2. Headers lowercased, trimmed, duplicates joined; folding detected not silently accepted.
3. Non-UTF-8 body bytes do not raise.
4. Chunked bodies decoded to the correct byte count, including chunks split across lines and
   trailers after the zero chunk.
5. Each issue kind raised in its stated situation, sorted by kind.
6. Exit codes 0/1/64/65/66 as specified.

## How it is marked

| Criterion | Points |
|---|---|
| Status line and header parsing | 25 |
| Binary-safe body handling | 15 |
| Chunked decoding, including trailers | 25 |
| Issue detection and sorting | 25 |
| Exit codes | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Do not use `http.client` or `requests`.** They will parse the head for you, which defeats
   the point, and `http.client` cannot read a response from an arbitrary file.
2. **Split head and body on the first blank line**: `head, _, body = raw.partition(b"\r\n\r\n")`;
   if that fails, try `b"\n\n"`. Normalise line endings in the head only — never in the body,
   where `\r\n` may be data.
3. **Decode each chunk by length, not by line.** A chunk is `<hex size>\r\n<size bytes>\r\n`.
   Read the size line, parse hex, slice exactly that many bytes, then expect the trailing CRLF.
4. **The zero chunk ends the data; trailers follow.** Do not count trailer bytes in `body_bytes`.
5. **`int(header, 16)` raises on bad hex** — catch it and raise `bad_chunk`, do not crash.
6. **A truncated body is not always an error** without content-length. Only compare when the
   header is present.

## The professional detail

This is how CDNs and load balancers misbehave: a response with both `Content-Length` and
`Transfer-Encoding` is a request-smuggling vector, and a proxy that picks the wrong one is a
security incident. Recognising that pair on sight is worth the four hours on its own.
