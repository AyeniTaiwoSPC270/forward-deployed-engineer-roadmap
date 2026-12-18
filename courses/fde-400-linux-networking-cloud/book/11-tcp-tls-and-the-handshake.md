# 11 · TCP, TLS and the handshake

> A request is not one event. It is a sequence of round trips, and every one of them is somewhere to lose 200 milliseconds.

## What TCP gives you

TCP is a stream of bytes with three guarantees: delivery, order, and a way back. Before any of that, it does a three-way handshake.

```
client                server
  SYN        →
             ←   SYN-ACK
  ACK        →
  [data]
```

Each arrow is a network round trip. In the same data centre that is under a millisecond. Across the internet it is 20–150 ms. Across a satellite link it is 600 ms. Multiply by the number of round trips in a connection setup and you have the latency budget.

A TLS connection adds more:

1. TCP handshake — 1 RTT.
2. TLS handshake — 1 RTT in TLS 1.3, 2 in TLS 1.2.
3. HTTP request — 1 RTT.

So a fresh HTTPS request across a 100 ms link can take 300 ms before any work happens. Keep-alive removes handshakes 1 and 2 for the next request; that is why connection pooling is a performance feature, not an optimisation detail.

## Ports and sockets

A socket is the four-tuple (source address, source port, destination address, destination port). `ss` is the command.

```bash
ss -tan                      # TCP sockets, numeric
ss -tulpn                    # listening sockets with process names
ss -s                        # summary counts
ss -tan state established | wc -l
ss -tan state time-wait | wc -l
```

Read the states:

- `LISTEN` — a server is waiting.
- `ESTAB` — a live connection.
- `TIME-WAIT` — closed, waiting to absorb late packets. Normal in the thousands on a busy server; alarming only when it exhausts the port range.
- `SYN-SENT` on the client and no reply: wrong address, firewall dropping, or nothing listening.
- `CLOSE-WAIT` in large numbers: your application is not closing sockets. A leak, and a common one.

Ports worth knowing by heart: 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 5432 PostgreSQL, 3306 MySQL, 6379 Redis, 8000/8080 application defaults, 9090/9091 metrics.

## When it hangs, ask where

```bash
curl -v --max-time 5 https://api.customer.com/healthz   # where does it stop?
nc -zv -w 3 api.customer.com 443
openssl s_client -connect api.customer.com:443 -servername api.customer.com
traceroute -T -p 443 api.customer.com
```

The shape of `curl -v` output tells you the layer:

- Hangs at `Trying 203.0.113.10...` → TCP. Firewall, route, or nothing listening.
- Hangs at `TLS handshake` → certificates, ciphers, an intercepting proxy.
- Fails at `HTTP/1.1 200` and then the body never arrives → application, or a proxy buffering.
- `Connection refused` → TCP reset, something is listening on the address but not the port, or a security group is rejecting.

`Connection refused` and `timed out` are different bugs. Refused means a packet came back saying no. Timed out means nobody answered — a firewall dropping packets silently is the usual reason.

## TLS, the parts that matter

A certificate binds a name to a public key, signed by a certificate authority. Verification checks: the name matches, the chain reaches a trusted root, the dates are valid, and the key is strong enough.

```bash
openssl s_client -connect api.customer.com:443 -servername api.customer.com </dev/null 2>&1 | openssl x509 -noout -dates -subject -issuer
```

That prints when the certificate expires. Put it in your monitoring: certificate expiry is the most avoidable outage in the catalogue, and it happens on a Saturday.

Four practical notes:

- **SNI** (`-servername`) matters on shared hosting. Without it you get a different certificate and a mystery.
- **The chain must be complete.** Browsers sometimes paper over a missing intermediate; `curl` and mobile clients do not. `openssl s_client -showcerts` shows what the server sends.
- **Internal CAs.** A customer may run their own CA, and your client must trust it. That is a configuration task, not a code change: install the root in the trust store (`/usr/local/share/ca-certificates` then `update-ca-certificates`, or `REQUESTS_CA_BUNDLE` for Python).
- **`--insecure` is never the fix.** It hides a real failure and ships it.

## Timeouts: the setting people forget

Every network call needs a timeout, and most code has none. Without one, a dead peer holds a thread until the OS gives up, which can be minutes.

```python
import httpx

with httpx.Client(timeout=httpx.Timeout(5.0, connect=2.0)) as client:
    response = client.get("https://api.customer.com/healthz")
```

Two numbers, deliberately different: connect (2 s) fails fast when the host is unreachable, total (5 s) bounds the whole thing. Retry only idempotent requests, with jitter, and with a cap on attempts. A retry without a timeout is how one slow dependency becomes a self-inflicted denial of service.

## Bandwidth and buffers, briefly

Throughput is limited by the window size and the round trip: roughly `window / RTT`. A 100 ms RTT with a 64 KB window gives about 5 Mbit/s per connection, no matter how fast the link is. That is why single-stream transfers over long distances are slow and why parallel streams or a CDN fix them.

Buffering causes a specific, confusing symptom: the server says it responded, the client waits. A proxy or load balancer buffering a streamed response does exactly this. `curl -N` disables curl's own buffering; if the data then appears, the buffer was in curl, not in the network.

:::resources
WATCH | TCP/IP Illustrated — the handshake, explained | https://www.youtube.com/results?search_query=tcp+three+way+handshake+explained | 20 min; SYN, SYN-ACK, ACK with packet captures
WATCH | TLS Handshake Explained | https://www.youtube.com/results?search_query=tls+handshake+explained | 20 min; TLS 1.2 versus 1.3
WATCH | curl and openssl s_client tutorial | https://www.youtube.com/results?search_query=curl+openssl+s_client+tutorial | 25 min; diagnosing TLS from the command line
READ | High Performance Browser Networking, chapter 2 | https://hpbn.co/ | the latency budget, properly explained
:::

:::practice "Locate the delay"
1. Time a request to a distant server with and without keep-alive (`curl -w '%{time_connect} %{time_appconnect} %{time_total}'`). Explain the difference.
2. Point `curl` at a host with a firewall dropping traffic and record the exact error; then at a host with nothing listening. Compare messages.
3. Read the certificate of three public sites: issuer, expiry, chain length.
4. Write a client with connect and total timeouts. Test against a blackholed address.
:::

:::checklist
- I can name the round trips in a fresh HTTPS request.
- I can tell `refused` from `timed out`, and say what each implies.
- I check certificate expiry as part of monitoring.
- Every outbound call I write has a timeout.
- I know what `CLOSE-WAIT` in the thousands means.
:::
