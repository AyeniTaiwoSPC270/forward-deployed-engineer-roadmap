# How a page actually arrives

> One URL, nine steps, and every one of them can fail in a way that looks like "the site is down".

This chapter assembles Parts One and Two into a single sequence. If you can recite it and attach a failure to each step, you can diagnose almost any web problem with a browser and `curl`, before you have looked at a single line of code.

## The sequence

```
1. URL parsed           https://shop.example.com/orders?day=today
2. Cache checked        is there a fresh copy already?
3. DNS resolved         shop.example.com → 93.184.216.34
4. TCP connected        93.184.216.34:443, three-way handshake
5. TLS established      certificate verified, keys exchanged
6. HTTP request sent    GET /orders?day=today
7. Server processes     routing, auth, database, template
8. Response returned    200 OK, HTML or JSON, headers
9. Browser renders      parse, fetch subresources, layout, paint
```

Nine steps. Now the failures, each with its signature:

| Step | Failure looks like | First check |
|---|---|---|
| 1 | nothing happens; bad URL in the address bar | read the URL |
| 2 | stale content | hard reload, DevTools cache disabled |
| 3 | "server not found" instantly | `nslookup` |
| 4 | hangs, then timeout; or "refused" fast | `curl -v`, `ping` |
| 5 | certificate warning; API client TLS error | `openssl s_client` |
| 6 | 400/401/403/404 in the Network tab | the request headers |
| 7 | 500, or long "waiting (TTFB)" | server logs |
| 8 | wrong data, empty list | the response body |
| 9 | blank page, console error, layout broken | DevTools console |

The value of the table is that it is ordered. Diagnose from the top, and stop at the first failure: a DNS problem makes everything after it untestable, and engineers who jump to step 9 waste hours reading JavaScript when the name never resolved.

## Step 3 in detail: the name

The browser asks the operating system, which checks its cache, the hosts file, then the configured resolver. On a corporate machine there may be a proxy in between (see step 4), and the proxy may do its own DNS — which is why "it resolves on my machine" and "it resolves in the browser" can both be true and disagree.

Fast failure with "server not found" is DNS. A long pause before failure is usually TCP (firewall dropping packets silently).

## Steps 4–5: the connection

TCP connects to the IP on port 443. Three outcomes:

- **Connected** — proceed.
- **Refused immediately** — something is listening but said no, or nothing is listening and the host actively rejected. Usually the service is down or on the wrong port.
- **Timed out** — packets are being dropped: firewall, wrong IP, host down, network path broken.

Then TLS. The client sends SNI (`shop.example.com`), the server picks a certificate, the client verifies chain, name and dates. Failures here are loud in a browser (an interstitial page) and quiet in code (an exception with a long message). A certificate error is a *hard stop*: nothing after it is testable, and no amount of retrying helps.

## Step 6: the request the browser builds

The browser adds headers you did not write: `Host`, `User-Agent`, `Accept`, `Accept-Encoding`, `Cookie`, and often `Referer` and `Origin`. Then there are the subresources: one HTML request is followed by CSS, JavaScript, images, fonts, and API calls. A typical page is 40–100 requests.

This is why "the API is fine, the page is slow" is a coherent sentence: the first request may take 100 ms while the page as a whole takes four seconds, because of what it triggers.

## Step 7: the server

The server does four things, and each is a place to look:

1. **Route** the request — which handler?
2. **Authenticate and authorise** — who is asking, may they?
3. **Do the work** — query the database, call another service, read a file.
4. **Serialise** — template to HTML, or object to JSON.

The timing breakdown in `curl -w` separates them: a long `time_starttransfer` with a fast connect means the server is slow, and the server's own logs should show which of the four took the time. If the logs show the handler completed in 20 ms but the client waited two seconds, the delay is in the network or a proxy — a fact worth knowing before you optimise a query that was never the problem.

## Step 8: the response

Two things to read, always: the status and the body. A 200 with `{"error": "..."}` is a design smell but common; a 500 with an HTML error page from a proxy is not your application's 500. The `Server` and `Via` headers tell you who answered.

## Step 9: rendering

Covered in chapter 10. The one thing to add here: the browser discovers subresources *while parsing*, so a blocking `<script>` in the `<head>` delays discovery of everything after it. That is why "move scripts to the end" and `defer` were the first performance advice on the web, and why a page can be slow with a fast server.

## Putting it together: three outages, three steps

**"The site is down."** `nslookup` resolves, `curl -v` connects and completes in 80 ms, browser shows the page. Step 9 or the user's cache. Ask for a screenshot; the site is not down.

**"The site is down for everyone in the office."** `nslookup` works outside, fails inside. Step 3, corporate DNS or proxy. The site is not down either.

**"The site is down and curl gets a 502."** Steps 1–6 are fine; step 7 or the proxy in front of it. Now you look at the backend process, which is what "down" usually means.

Three identical reports, three different steps. The sequence is the skill.

:::box blue "The 60-second triage"
When someone says "it's broken", run these four commands before touching anything: `nslookup <host>`, `curl -v -o /dev/null <url>`, `curl -i <url>` (read the status), and open the site in a private window. That is 60 seconds, and it places the failure on the nine-step map. Almost every hour-long debugging session that goes nowhere skipped this.
:::

## Static and dynamic, and why it matters

A **static** page is bytes on disk, sent as-is: fast, cacheable, cheap, and impossible to personalise. A **dynamic** page is generated per request by a program: personal, and slower, and it can fail in ways static files cannot.

Most real systems are a mix: a CDN serves the static shell and assets, an application server renders or returns data for the parts that differ per user. The boundary between them is a design decision with big consequences for cost and speed, and it is one you will make in Term 3. For now, note that "make it static" is the most underrated performance fix in the industry.

## What to build from this

The exercise for this chapter is chapter 13: serve a page from your laptop and reach it from your phone. Every step in this chapter becomes visible — DNS (or its absence), TCP, HTTP, and the render — and the failures you hit while doing it are the same failures you will diagnose for customers for the rest of your career.

Before that, one chapter on the machines at the other end: servers, hosting, and what "the cloud" actually sells.

:::resources
WATCH | How a page actually arrives — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+page+arrives | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
