# The path of a page

> This is the chapter you will be asked to explain, out loud, to somebody who is not technical. Learn it well enough to draw it on a napkin.

:::figure assets/path-of-a-page.svg "The path of a page, from a URL to a rendered screen. Amber marks the wire; green is a machine."
:::

Everything below happens in under a second on a good connection, and it happens in the
same order every time. Learn the order, and every "the site is down" conversation becomes
a diagnosis instead of a guess.

## One: a name becomes an address

Computers find each other by **IP address** — four numbers like `93.184.216.34`, or the
longer IPv6 form. Humans use names. **DNS** is the telephone directory that translates
one into the other.

Your machine asks a **resolver** (usually your ISP's, or `8.8.8.8`), which walks down
from the root: who handles `.com`? who handles `example.com`? what is `www`? The answer
comes back with a **TTL** — a number of seconds anyone may cache it. That cache is why a
change you made to DNS "hasn't taken effect": somewhere, a resolver is still holding the
old answer, and you have to wait.

:::box note "The FDE failure mode"
Customer says "we changed the DNS an hour ago". The old server is still receiving
traffic. Nothing is broken; a TTL has not expired. Knowing this turns a two-hour
incident call into a five-minute explanation.
:::

## Two: an address becomes a connection

**TCP** opens a connection: a three-step handshake that establishes that both sides can
send and receive, and gives each byte a position so nothing arrives scrambled.

**TLS** then turns that connection into an encrypted one — the `https` in the URL — and
checks that the server really is who it claims. That check is a **certificate**: a
document signed by an authority your browser already trusts. This is why an expired
certificate takes a site down completely, and why "we'll fix the cert later" is the most
expensive sentence in this book.

Ports finish the story: a machine has one address and 65,535 doors. `443` is HTTPS,
`80` is HTTP, `5432` is Postgres, `22` is SSH. "Connection refused" means the address
answered but nobody was listening at that door — the service is not running. "Connection
timed out" means nobody answered at all — usually a firewall.

## Three: a request becomes a response

**HTTP** is the language spoken over the connection. It is text, and it is small enough
to read.

:::terminal
GET /courses/fde-101 HTTP/1.1
Host: example.com
Accept: text/html
User-Agent: Mozilla/5.0

HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Cache-Control: max-age=3600

<!doctype html> ...
:::

Three things to read in that exchange, and they are the three things you check in the
devtools on a customer's machine:

- **the method and path** — `GET /courses/fde-101`. What was asked for.
- **the status code** — `200` means fine. `301`/`302` moved. `401`/`403` you are not
  allowed. `404` not there. `500` their code broke. Learn these six numbers and you can
  read a Network tab without reading the body.
- **the headers** — metadata about the response. `Content-Type` tells the browser how to
  treat the bytes. Get it wrong and the browser renders JSON as plain text, or refuses
  to run a script.

## Four: bytes become a screen

The browser parses the HTML into a tree (the **DOM**), parses the CSS into rules, then
computes which rule applies to which node, lays the result out, and paints pixels. Scripts
run during this and can change everything after the fact. Images and fonts arrive as
separate requests — which is why a page can look "half loaded", and why one slow font can
block text you can already see.

A JSON response skips all of this: it is data, and something else — a script, a mobile app,
another server — decides how to display it.

## Five: what an API is, without the word API

An API is an agreed way to ask a system for something and a promise about the shape of
the answer. That is all. When you fetch
`https://api.example.com/v1/orders?limit=10` and get back JSON, you are using one.

The promise is the important part. A good API promises: these paths exist, they take
these parameters, they return these fields, and errors look like this. When a vendor
changes the shape without telling you, your integration breaks at 3 a.m., and that is
why version numbers live in URLs.

:::practice "Inspect a real request"
1. Open devtools → Network, reload any site, and find the first HTML request. Write down
   its status, its `Content-Type`, and how many other requests it triggered.
2. Find one request that returned a `4xx`. What did the site do about it?
3. Fetch `https://api.github.com/users/torvalds` in a terminal (`curl`) and in the address
   bar. Explain the difference in what you see in the two places.
4. Draw the whole path from memory: DNS, connection, request, server, database, response,
   render. Photograph it. That photograph is the seed of `P1`.
:::

## Where this shows up in the job

Week one of a deployment, the customer's IT team asks you to justify opening a port. You
now know exactly what to say: which host, which port, in which direction, for what
protocol, and what breaks if it is closed. Every sentence after that is a negotiation
about risk rather than a request for permission, and those are different conversations.
