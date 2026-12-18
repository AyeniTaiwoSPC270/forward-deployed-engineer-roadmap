# 12 · HTTP over the wire

> You will spend more hours reading HTTP headers than writing HTTP handlers. The headers are where the truth is: who proxied the request, what the cache did, and why the body is 502.

## One request, honestly

```http
POST /api/orders HTTP/1.1
Host: api.customer.com
Authorization: Bearer eyJhbGciOi...
Content-Type: application/json
Content-Length: 42
X-Request-Id: 8f3c1e

{"sku":"A-1","qty":2}
```

```http
HTTP/1.1 201 Created
Location: /api/orders/9921
Content-Type: application/json
X-Request-Id: 8f3c1e

{"id":9921,"status":"queued"}
```

Everything that goes wrong between client and database leaves a trace in these headers. Learning to read them is the fastest diagnostic skill in this course.

## Status codes you must interpret, not recite

| Code | What it usually means in practice |
|---|---|
| `200` | fine, body as agreed |
| `201` | created; check `Location` |
| `204` | fine, no body — a client that parses JSON here breaks |
| `301`/`308` | permanent redirect; `308` keeps the method, `301` may not |
| `400` | the client sent something the server refuses to parse |
| `401` | no credential, or an expired one |
| `403` | credential present, not permitted — often a policy, not a bug |
| `404` | the path is wrong, or the proxy route is wrong |
| `409` | conflict: duplicate, version mismatch, locked |
| `413` | body too large — a proxy limit, usually |
| `429` | rate limited; read `Retry-After` |
| `500` | the server crashed or raised — look in its log |
| `502` | a proxy got an invalid response from upstream |
| `503` | upstream unavailable, or shedding load deliberately |
| `504` | a proxy waited too long for upstream |

The pair that teaches the most: `502` versus `504`. Both come from a proxy. `502` means the upstream answered badly or closed the connection; `504` means it did not answer in time. Different fixes, and the gateway's error log names which.

## Headers that carry the story

- `X-Request-Id` (or `Traceparent`) — correlate a client report with server logs. If it is missing from the response, add it; it is the cheapest observability improvement available.
- `X-Forwarded-For`, `X-Forwarded-Proto`, `Forwarded` — the chain of proxies. A client's apparent IP is the first entry, unless someone spoofed it; trust only what your own edge sets.
- `Via` — proxies that admit they were involved.
- `Content-Length` versus `Transfer-Encoding: chunked` — a mismatch here is how request smuggling happens. Do not hand-write both.
- `Connection: keep-alive` and `Retry-After`.
- `ETag` and `If-None-Match` — caching and optimistic concurrency.

Look at all of them in one command:

```bash
curl -sSD - -o /dev/null https://api.customer.com/healthz
curl -sv --max-time 5 https://api.customer.com/healthz 2>&1 | sed -n '1,40p'
```

## The reverse proxy is in the middle of everything

Most customer systems put nginx, an ALB, an API gateway, or Cloudflare in front of the app. That component explains a large share of mysteries:

- **Timeouts:** the proxy's read timeout fires before your app finishes. The app logs success; the client sees `504`. Compare the proxy timeout with your slowest endpoint.
- **Body limits:** `client_max_body_size` defaults to 1 MB in nginx. A 3 MB upload returns `413` before your code runs.
- **Header limits:** large cookies or a long JWT can exceed a buffer and produce a `400` from the proxy, not the app.
- **Path rewriting:** `/api/x` becomes `/x` upstream. A `404` may be a missing rewrite rule.
- **Buffering:** streamed responses do not stream until the proxy buffer fills. `proxy_buffering off` is the fix for server-sent events.

When you get a `502`, always ask: which process produced this response? The body often names the gateway (`nginx`, `cloudfront`, `envoy`). That name tells you which log to read.

## Caching, in three lines

The response tells caches what to do: `Cache-Control: no-store` for secrets, `private, max-age=60` for per-user data, `public, max-age=31536000, immutable` for fingerprinted assets. `Vary` says which request headers change the answer.

The classic bug: an authenticated endpoint served with `public, max-age=600`, and one user's data delivered to another. A CDN does exactly what you told it to. Audit cache headers on anything that returns personal data.

Verify what you actually send:

```bash
curl -sSI https://customer.com/account | grep -i cache
```

## HTTP/2 and HTTP/3, in one paragraph

HTTP/2 multiplexes many requests over one connection, which removes head-of-line blocking at the HTTP level but not at the TCP level. HTTP/3 runs over QUIC (UDP) and removes the TCP-level blocking and one handshake. Most of the benefit is on high-latency links. Operationally: keep-alive matters more than the version, and a load balancer that terminates HTTP/2 and speaks HTTP/1.1 upstream is normal and fine.

## Writing a client that survives production

```python
import httpx

def get_json(url: str, token: str, timeout: float = 5.0) -> dict:
    headers = {"Authorization": f"Bearer {token}",
               "X-Request-Id": new_id()}
    with httpx.Client(timeout=timeout) as client:
        response = client.get(url, headers=headers)
        if response.status_code == 429:
            retry_after = float(response.headers.get("Retry-After", "1"))
            raise RateLimited(retry_after)
        response.raise_for_status()
        return response.json()
```

Four properties: a timeout, a request id you log, a handled `429`, and a `raise_for_status` that does not silently treat a `500` HTML page as JSON. That last one produces the error `Expecting value: line 1 column 1`, which is really "the gateway returned an error page and you did not look at the status code".

## The health check that lies

A `/healthz` that returns `200` because the process is alive tells you nothing. A useful one checks the dependencies it needs: database reachable, cache reachable, migrations applied. A useful one also has a cheap and an expensive variant: `/livez` for "do not kill me", `/readyz` for "send me traffic".

Getting this wrong causes the worst kind of outage: an instance marked healthy that cannot serve, so the load balancer keeps sending traffic to it and the error rate stays at 30% while every host looks fine.

:::resources
WATCH | HTTP Headers Explained | https://www.youtube.com/results?search_query=http+headers+explained | 25 min; requests, responses, and the important fields
WATCH | Reverse Proxy vs Load Balancer | https://www.youtube.com/results?search_query=reverse+proxy+vs+load+balancer+explained | 20 min; what sits in front and why
READ | MDN — HTTP response status codes | https://developer.mozilla.org/en-US/docs/Web/HTTP/Status | the reference you will keep open
:::

:::practice "Read a real exchange"
1. Use `curl -v` on three sites and write down the proxy header names each one sets.
2. Put nginx in front of a small app. Set `client_max_body_size 1m`, upload 2 MB, and read both logs to find where the `413` came from.
3. Set an upstream read timeout of 1 s on a 3 s endpoint and confirm `504` with a success in the app log. Explain the pair in one sentence.
4. Write `/livez` and `/readyz` for a service with a database dependency and demonstrate the difference by stopping the database.
:::

:::checklist
- I distinguish `502` from `504` and know where to look for each.
- I check `X-Request-Id` exists end to end.
- I know the three proxy limits that cause false application bugs.
- I audit cache headers on endpoints returning personal data.
- My health check proves a dependency, not a heartbeat.
:::
