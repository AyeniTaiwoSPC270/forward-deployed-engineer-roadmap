# The internet in one chapter

> Almost every bug you will debug for the rest of your career lives in the five moves between pressing Enter and seeing a page. Learn the five moves now and you will never be completely lost.

## What the internet is

A very large number of computers agreeing to send each other small packages of bytes using
the same rules. That is it. No central machine, no magic. The rules are called protocols,
and there are four layers you need to be able to name:

| Layer | Job | You will meet it as |
|---|---|---|
| IP | Address and route packets between machines | An IP address, a subnet, a firewall rule |
| TCP | Deliver bytes in order, or fail loudly | A connection, a port, a timeout |
| TLS | Encrypt the connection and prove the server's identity | `https`, a certificate, an expiry date |
| HTTP | Ask for something and get it back | A request, a status code, a header |

Each layer assumes the one below it works. When something breaks, the skill is knowing which
layer to suspect. A page that never loads at all is usually IP or DNS. A page that loads
slowly is TCP, TLS or the server. A page that loads with the wrong content is HTTP or the
application.

## The five moves

:::figure assets/request.svg "Type a URL, and five things happen in under a second"
:::

**1. DNS turns a name into a number.** `example.com` is convenient for humans; the network
needs `93.184.216.34`. Your machine asks a resolver, which asks other servers, and gets an
answer. If this step fails you see "server not found" — the machine is not down, the name
could not be resolved. This is why a typo in a domain looks like an outage.

**2. TCP opens a connection.** Your machine and the server exchange three small messages to
agree they are both there and ready. The number after the colon in a URL is the port:
`https` means port 443 by convention. A firewall blocking port 443 produces a timeout, which
looks like a slow internet connection and is not.

**3. TLS agrees on a secret.** The server presents a certificate signed by an authority your
machine trusts. Both sides derive a key and encrypt everything after that. Two failure modes
matter: an expired certificate (your browser shows a warning; a script fails with a
verification error) and a name mismatch (the certificate is for `api.example.com`, you called
`www.example.com`).

**4. HTTP carries the request.** A request is a verb, a path, a set of headers, and sometimes
a body:

```http
GET /pricing HTTP/1.1
Host: example.com
Accept: text/html
```

The response is a status code, headers, and a body:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 14821
```

The status code is the first thing to read when debugging. `2xx` worked, `3xx` look elsewhere,
`4xx` you asked wrongly, `5xx` the server broke. A `401` means you are not authenticated; a
`403` means you are authenticated and not allowed; confusing the two costs people days.

**5. Render.** The browser parses HTML, fetches CSS, JavaScript and images, and paints
pixels. A page can be fully downloaded and still render wrongly because CSS failed, or render
blankly because JavaScript threw an error before drawing anything.

## Client, server, and the thing in between

The **client** asks; the **server** answers. The distinction is about roles, not machines:
your laptop is a server when it runs a local web server, and a cloud machine is a client when
it calls an API.

Between them may sit a **proxy**, a **load balancer**, a **CDN** or a **firewall**. Each one
can be the reason a request fails, and each one leaves a different fingerprint: a CDN usually
returns its own error page, a load balancer returns `502` when the backend is unreachable, a
firewall simply drops the connection.

`localhost` (or `127.0.0.1`) is the name a machine uses for itself. It never leaves the
machine. This is why a site can work at `localhost:8000` and be unreachable from a phone:
the phone is asking its own `localhost`, not yours.

:::box watch "It works on my machine"
The oldest joke in software, and a real category of bug. It means the environment differs:
a different version of Python, a missing environment variable, a database running locally but
not in the deployed environment, a file path with a capital letter that only matters on
Linux. The cure is to make the environment explicit — lock files, containers, documented
setup — which is most of what FDE-405 is about.
:::

## What you can see from the outside

You do not need permission to inspect a request. Your browser's developer tools show every
request, its headers, its status and its timing. In the Network tab, reload a page and look
at the first request: that is the HTML document. The rest are assets it asked for. The
waterfall tells you which one was slow.

From a terminal, the same information is available in one line:

```bash
curl -I https://example.com
```

That prints the status and headers without the body. `-v` shows the TLS handshake, which is
how you find out that a certificate expired rather than guessing.

## Why this matters for the job

Because customers describe symptoms in this vocabulary and you have to translate. "The site
is down" could be DNS, a firewall, an expired certificate, a crashed process, or a full
disk. The five moves give you an order to check them in, and each check takes seconds:

1. Does the name resolve? (`nslookup`, `dig`)
2. Does the port answer? (`curl -v`, `telnet`)
3. Is the certificate valid and current? (browser, `curl -v`)
4. What status code comes back? (`curl -I`)
5. Does the HTML match what they expect? (view source)

You will run this sequence in FDE-110, again in FDE-400, and for the rest of your career.

:::practice "Watch your own request"
1. Open developer tools (F12) on any site, go to Network, reload.
2. Find the first request. Note its status code, its size, and how long it took.
3. Sort by size. What is the largest thing on the page?
4. Open a terminal and run `curl -I https://example.com`. Compare the headers with what the
   browser showed.
5. Break it deliberately: request a URL that does not exist and note the status code.
:::

:::resources
WATCH | How the internet works in 5 minutes | https://www.youtube.com/results?search_query=how+the+internet+works+5+minutes | 5 min; a map, not the territory
WATCH | DNS explained | https://www.youtube.com/results?search_query=dns+explained+simply | 10 min; watch for the resolver, not the root servers
WATCH | HTTP crash course | https://www.youtube.com/results?search_query=http+crash+course+requests+responses | 20 min; the request/response format matters more than the history
READ | MDN, "How the web works" | https://developer.mozilla.org/en-US/docs/Learn/Getting_started_with_the_web/How_the_Web_works | The reference you will return to for years
:::
