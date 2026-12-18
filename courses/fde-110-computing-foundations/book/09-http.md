# HTTP: the request and the response

> HTTP is one sentence repeated forever: the client asks for a resource with a method and some headers, and the server answers with a status, some headers, and optionally a body.

Everything before this chapter was the road. HTTP is the conversation at the end of it, and it is where almost all application debugging happens. A page that loads the wrong data, an API that returns 500, a login that silently fails — all of those are visible in one request and one response, if you know how to read them.

## The message

An HTTP/1.1 request is text:

```http
GET /api/orders?day=2026-11-22 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer eyJhbGciOi...
User-Agent: curl/8.4.0

```

Four parts: **method**, **path and query**, **version**, then a block of **headers**, then a blank line, then an optional body. The response mirrors it:

```http
HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-store
Content-Length: 84

{"orders":[{"id":1042,"total":1200},{"id":1043,"total":900}],"day":"2026-11-22"}
```

That is the whole protocol. Everything else is convention, and the conventions are what you must know.

## Methods, and one property that matters

| Method | Meaning | Body? | Safe | Idempotent |
|---|---|---|---|---|
| `GET` | read a resource | no | yes | yes |
| `POST` | create, or an action | yes | no | no |
| `PUT` | replace a resource | yes | no | yes |
| `PATCH` | partly update | yes | no | not required |
| `DELETE` | remove | rarely | no | yes |
| `HEAD` | headers only | no | yes | yes |

**Safe** means no side effects; **idempotent** means repeating it has the same effect as doing it once. That distinction is not academic: it decides what a browser, proxy or retry logic is allowed to do automatically. A retried `GET` is harmless; a retried `POST` can create two orders, which is why payment APIs use idempotency keys.

The single most common REST mistake in beginner code is using `GET` for something that changes state — "click this link to delete" — because a browser prefetcher or a crawler will happily follow it.

## Status codes you will actually meet

| Code | Name | Means | Your move |
|---|---|---|---|
| 200 | OK | here is the body | parse it |
| 201 | Created | made a thing; `Location` header points at it | read `Location` |
| 204 | No Content | success, nothing to return | do not parse a body |
| 301/308 | Moved | permanent redirect | update the URL you call |
| 302/307 | Found/Temporary | temporary redirect | follow; check for loops |
| 304 | Not Modified | your cached copy is current | use the cache |
| 400 | Bad Request | the request is malformed or invalid | fix the client |
| 401 | Unauthorized | no valid credentials | authenticate |
| 403 | Forbidden | authenticated, not allowed | ask for permission |
| 404 | Not Found | no such resource (or hidden) | check the path |
| 409 | Conflict | state clash (duplicate, stale version) | resolve |
| 422 | Unprocessable | syntactically fine, semantically invalid | validate |
| 429 | Too Many Requests | rate limited; read `Retry-After` | back off |
| 500 | Internal Server Error | the server broke | server logs |
| 502/503/504 | Gateway errors | upstream failed / unavailable / timed out | infrastructure |

The 4xx/5xx split is the first question in any integration bug: **whose fault is it?** 4xx means "your request"; 5xx means "my server". Teams argue for hours about this, and the status code settles it.

Two pairs are worth learning properly:

- **401 vs 403.** 401: "I do not know who you are." 403: "I know who you are, and no."
- **502 vs 504.** Both come from a proxy. 502: the backend answered with garbage or refused. 504: the backend did not answer in time. The first is a crash, the second is a slow query — different fixes.

## Headers: the part that carries the meaning

Headers are key–value metadata. The ones that decide behaviour:

| Header | Direction | Purpose |
|---|---|---|
| `Host` | request | which site, on a shared IP |
| `Content-Type` | both | what the body is (`application/json`) |
| `Content-Length` | both | body size in bytes |
| `Authorization` | request | credentials (`Bearer <token>`) |
| `Accept` | request | what the client can handle |
| `Cookie` | request | session state |
| `Set-Cookie` | response | create/refresh session state |
| `Cache-Control` | both | caching rules |
| `ETag` | both | version identifier for conditional requests |
| `Location` | response | where the thing is (redirects, 201) |
| `Retry-After` | response | wait this long (429, 503) |

`Content-Type` is the header beginners ignore and then spend an afternoon debugging: a JSON body sent as `text/plain` will be rejected by many frameworks, and a form posted as JSON without the header arrives empty. Always set it, always check it.

## Caching, in three headers

Caching is where HTTP earns its keep, and where "the page shows old data" comes from:

```http
Cache-Control: max-age=3600, public      # cache for an hour, anywhere
Cache-Control: no-store                  # never store (auth, personal data)
ETag: "8f14e45f"                          # version fingerprint
```

With an `ETag`, the client sends `If-None-Match: "8f14e45f"` on the next request; if nothing changed, the server answers `304 Not Modified` and sends no body. That is a huge saving on large assets, and it is why a page with a warm cache loads in 200 ms instead of two seconds.

The practical rule for your own projects: static assets (CSS, JS, images) get long `max-age` plus a content hash in the filename; HTML gets `no-cache` or a short TTL; API responses get whatever the data's freshness demands, explicitly.

## Cookies and sessions

HTTP is stateless: each request arrives with no memory of the last. Sessions are therefore a trick — the server sends `Set-Cookie: session=abc123; HttpOnly; Secure; SameSite=Lax`, and the browser sends `Cookie: session=abc123` on every subsequent request to that domain.

Four attributes do the security work, and omitting them is how beginner apps leak sessions:

- `HttpOnly` — JavaScript cannot read it, so an XSS bug cannot steal the session.
- `Secure` — only sent over HTTPS.
- `SameSite=Lax` — not sent on cross-site form posts, which blocks most CSRF.
- `Path`/`Domain` — limit where it applies.

The `Authorization: Bearer` header is the alternative: token in a header, no cookie, no CSRF, but you must store the token carefully in the client. Both patterns are in production everywhere; know which one you are using.

## HTTP/1.1, HTTP/2, HTTP/3

The protocol has evolved without changing the semantics (same methods, statuses, headers):

- **HTTP/1.1** — one request at a time per connection; browsers open six connections per host to compensate. Text frames.
- **HTTP/2** — multiplexed streams over one TCP connection, header compression, server push (deprecated). Still TCP, so a lost packet stalls all streams.
- **HTTP/3** — QUIC over UDP; streams are independent, so loss affects one stream only; faster handshake. Used by most large sites today.

You do not choose this directly; the server and CDN do. You check it:

```bash
$ curl -sI https://example.com | head -3
HTTP/2 200
$ curl -sI --http3 https://example.com | head -1
HTTP/3 200
```

## Reading a real request

`curl -v` is the single best HTTP teaching tool, because it prints the handshake and both messages:

```bash
$ curl -v https://api.example.com/orders 2>&1 | grep -E '^[<>*]'
* Connected to api.example.com (93.184.216.34) port 443
* TLSv1.3 (IN), TLS handshake, Server finished
> GET /orders HTTP/2
> Host: api.example.com
> accept: */*
< HTTP/2 401
< content-type: application/json
< www-authenticate: Bearer realm="orders"
{"error":"missing token"}
```

That output answers the four questions of every integration bug: did it connect, did TLS succeed, what did I send, what came back. Learn to read it and you will stop guessing.

:::box amber "Never debug an API without seeing the bytes"
Printing "it failed" from a client library throws away the status code, the headers and the body. Configure the client to log the request and response once (`curl -v`, `httpx` with logging, browser devtools → Network → the request → Copy as cURL). The majority of "the API is broken" reports resolve at this step, before any code changes.
:::

## What the browser does that curl does not

Three things, and they cause most "works in curl, fails in browser" confusion:

1. **CORS preflight.** For cross-origin requests with custom headers or non-simple methods, the browser sends an `OPTIONS` request first and refuses the real one unless the response allows it. `curl` never does this.
2. **Cookie policies.** `SameSite`, third-party cookie blocking, and `Secure` rules apply in the browser only.
3. **Redirect handling and mixed content.** A browser refuses to load `http://` assets on an `https://` page; `curl` does not care.

If an endpoint works in `curl` and not in the app, the answer is in the browser's Network tab, usually in red, usually with the word CORS.

## Practice that pays

1. `curl -i https://httpbin.org/status/418` and read the status line and headers.
2. `curl -i -X POST https://httpbin.org/post -H 'Content-Type: application/json' -d '{"a":1}'` and check the echoed headers.
3. Open any site, DevTools → Network, disable cache, reload, and find one request that is a `304`. Explain why.
4. Find a request with a `Set-Cookie` header and list its attributes.

The browser is the next chapter's subject: what it does with the response, and why the same HTML can cost 200 ms or four seconds depending on what it finds inside.

:::resources
WATCH | HTTP: the request and the response — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+http+request+response | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
