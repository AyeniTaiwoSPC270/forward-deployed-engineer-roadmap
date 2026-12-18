# HTTPS and the trip across the network

> Between your server and the user sits a dozen devices you do not control. HTTPS is the only reason any of them cannot read or modify the page, and DNS, TCP, and TLS decide how long the first byte takes.

## What TLS actually gives you

- **Confidentiality**: the bytes are encrypted.
- **Integrity**: they cannot be silently modified in transit.
- **Authentication**: the certificate proves you are talking to the domain you asked for.

Without it: an airport Wi-Fi can inject ads, an ISP can rewrite the page, and a password is readable on the wire.

## The handshake, in the time it takes

1. **DNS**: resolve `example.com` to an IP.
2. **TCP**: three-way handshake (one round trip).
3. **TLS**: keys agreed; TLS 1.3 needs one round trip.
4. **HTTP**: the request. The response starts.

That is roughly three round trips before the first byte of HTML. On a 100 ms connection, TTFB is 300 ms before your server has done anything.

Reductions: **HTTP/2 or 3** (multiplexed, and QUIC folds TCP and TLS together), **connection reuse**, **preconnect** to critical origins, and a **CDN** to shorten the distance.

```html
<link rel="preconnect" href="https://fonts.example.com" crossorigin>
<link rel="dns-prefetch" href="https://api.example.com">
```

## Mixed content

An HTTPS page loading an `http://` script is blocked by modern browsers; an `http://` image is upgraded or blocked. The fix is to serve everything over HTTPS, including third parties.

```html
<!-- blocked -->
<script src="http://cdn.example.com/lib.js"></script>
<!-- fine -->
<script src="https://cdn.example.com/lib.js" integrity="sha384-..." crossorigin="anonymous"></script>
```

Use protocol-relative URLs (`//`) only for legacy support; absolute `https://` is clearer.

## HSTS

```http
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
```

HSTS tells the browser to never try HTTP for this domain again. It closes the window where the first request is plaintext and can be redirected.

Caution: it is sticky. If you enable it with `includeSubDomains` and a subdomain only speaks HTTP, that subdomain breaks for every returning visitor. Roll it out without preload first.

## Certificates, practically

- **Let's Encrypt** or a CDN provides certificates for free, with automatic renewal.
- **Expiry** is an outage: monitor it, and alert 30 days out.
- **Chain**: serve the intermediate certificates, or some clients fail while browsers succeed.
- **Wildcards** cover one level (`*.example.com`), not `a.b.example.com`.

Terminate TLS at the CDN or load balancer, and use HTTPS internally too — the "trusted network" assumption is how internal traffic gets sniffed.

## Redirects, and doing them once

```http
# permanent, cached by the browser forever
301 Moved Permanently
# temporary
302 Found
```

- **`www` to apex**: pick one canonical host and redirect the other. Redirecting both ways is a loop.
- **`http` to `https`**: one redirect, then HSTS means never again.
- **Trailing slash**: pick a convention; a redirect per navigation costs a round trip.

Check for chains: `https://example.com` → `http://www.example.com` → `https://www.example.com` is three round trips before HTML.

## Compression and protocols

```http
Accept-Encoding: gzip, br
Content-Encoding: br
```

Brotli beats gzip on text, and every CDN supports it. Do not compress images (already compressed) or tiny responses (overhead exceeds the gain).

**HTTP/2**: one connection, many streams, header compression. **HTTP/3 (QUIC)**: over UDP, faster on lossy mobile networks. Both are enabled at the CDN and need no application change — except that you should stop concatenating files, since multiplexing removed that reason.

## Security headers worth setting

```http
Content-Type: text/html; charset=utf-8
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
Content-Security-Policy: default-src 'self'; img-src 'self' data: https:; frame-ancestors 'none'
```

Each closes a class of bug:

- **`nosniff`** stops a browser guessing that a text file is a script.
- **`Referrer-Policy`** prevents leaking full URLs (with tokens) to third parties.
- **`Permissions-Policy`** disables powerful APIs you do not use.
- **`frame-ancestors`** stops clickjacking.
- **`CSP`** limits where scripts can come from.

## Cookies over HTTPS

`Secure` means the cookie never travels in plaintext. Set it on every cookie, and add `__Host-` prefix for the session cookie, which enforces `Secure`, `Path=/`, and no `Domain`:

```http
Set-Cookie: __Host-sid=abc; Path=/; Secure; HttpOnly; SameSite=Lax
```

## What to measure

- **TTFB**: server plus network. Over 600 ms is a problem.
- **TLS handshake time**: visible in devtools timing; a far-away origin shows here.
- **Redirect count**: zero is the target.
- **Protocol**: `h2` or `h3` in the Protocol column.

## The debugging order

When a page is slow or a request fails mysteriously:

1. **DNS resolves?** `nslookup example.com`, or the Timing tab.
2. **TCP connects?** Try `curl -v https://host`.
3. **TLS handshake?** A certificate or protocol error appears here.
4. **Redirect?** Follow with `curl -IL` and count hops.
5. **Headers correct?** `curl -sI`.
6. **Body?** Only then worry about the payload.

That order saves the classic mistake of debugging JavaScript for a certificate error.

:::practice "Audit the trip"
1. Use devtools Timing to break down TTFB into DNS, TCP, TLS, and server.
2. Add `preconnect` to an origin and measure the difference.
3. Run `curl -IL https://your-site` and count redirects; remove a chain.
4. Check for mixed content and fix it.
5. Add `nosniff`, `Referrer-Policy`, and `Permissions-Policy`; confirm with `curl -I`.
6. Add HSTS without preload, and verify the browser skips HTTP on the second visit.
:::

:::resources
WATCH | HTTPS and the trip across the network — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+https+trip+across+network | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Everything is HTTPS, with no mixed content and no redirect chains.
- HSTS is set, and certificates are monitored for expiry.
- Security headers are present: `nosniff`, `Referrer-Policy`, `Content-Security-Policy`, `frame-ancestors`.
:::
