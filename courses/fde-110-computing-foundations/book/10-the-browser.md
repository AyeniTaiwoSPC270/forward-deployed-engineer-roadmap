# The browser is a runtime

> The browser is not a viewer. It is an operating system with a rendering engine, a JavaScript VM, a network stack, a storage layer and a security model — and it is the machine most of your users actually run.

An FDE ships software that people use through a browser, usually on a laptop older and slower than yours, often on a corporate network with a proxy, sometimes on a phone. Understanding what the browser does with your bytes is the difference between "it works on my machine" and "it works".

This chapter is a tour of the runtime, not a web development tutorial. FDE-200 builds the pages; this chapter explains the machine that runs them.

## The four processes that matter

Modern browsers are multi-process, for isolation and stability:

| Process | Job | What happens when it dies |
|---|---|---|
| Browser (main) | tabs, windows, menus, network coordination | everything |
| Renderer | one per tab (roughly): HTML, CSS, layout, paint, JS | that tab ("Aw, snap") |
| GPU | compositing, video decode, acceleration | rendering falls back to software, gets slow |
| Network service | sockets, DNS, TLS, cache | requests stall |

That division is why one bad tab does not take the browser down, and why a tab running an infinite loop can still make the *whole* machine feel slow: the renderer is a real process, competing for the same cores and memory as everything else.

## The rendering pipeline

When HTML arrives, the browser does this, in order:

```
HTML bytes → parse → DOM
CSS bytes  → parse → CSSOM
        DOM + CSSOM → render tree
        render tree → layout (geometry)
        layout → paint (pixels)
        paint → composite (layers, GPU)
```

Each stage can be the bottleneck, and the stages have very different costs:

- **Parsing** is fast until the HTML is enormous (megabytes of markup) or the parser is blocked by a synchronous `<script>`.
- **Layout** is expensive when the page has many elements or when something changes size repeatedly (a "layout thrash").
- **Paint** is expensive with large images, shadows, blurs, and many layers.
- **Composite** is usually cheap and runs on the GPU — which is why `transform` and `opacity` animations are smooth while `top`/`left`/`width` animations stutter.

The practical rule: animating geometry causes layout and paint every frame; animating `transform` and `opacity` usually only composites. This is why every performance guide says the same thing, and why it is true.

## JavaScript: one thread, one queue

Each renderer has one main thread that runs your JavaScript *and* does layout and paint. Long JavaScript blocks rendering: a 300 ms function means 300 ms of frozen UI. The event loop is the mechanism:

```
call stack empty? → take next task from the queue → run it to completion → repeat
```

There is no preemption. A `while (true)` freezes the tab. `await` does not create a thread; it yields to the loop, which then runs other tasks. That is why "async" code can still block, and why CPU-heavy work (parsing a 20 MB CSV in the browser) freezes the page.

Three escape hatches, in order of cost:

1. **Chunk the work** — process 1,000 rows, `await new Promise(r => setTimeout(r, 0))`, repeat. Keeps the UI alive.
2. **Web Workers** — a real background thread, no DOM access, communicates by messages.
3. **Do it on the server** — the correct answer more often than beginners expect.

## The security model, in one page

The browser's job is to run untrusted code from strangers without letting it read your bank. Three mechanisms do most of that work:

**Same-origin policy.** A page from `https://app.example.com` may not read responses from `https://api.other.com` unless the other server explicitly allows it. The "origin" is scheme + host + port; `http` and `https` are different origins.

**CORS.** The escape hatch: the server sends `Access-Control-Allow-Origin: https://app.example.com`, and the browser permits the read. Preflight `OPTIONS` requests exist because some requests are too dangerous to send before asking.

**Content Security Policy.** A response header listing which scripts may run. `default-src 'self'` blocks inline scripts and third-party loads, which turns an XSS injection from a compromise into a broken page.

Two consequences for your work:

- **CORS errors are server-side errors.** The fix is a header on the API, never a browser setting. When a developer says "it's a CORS problem" and edits the frontend, they are about to waste a day.
- **A proxy or extension changes the origin.** Corporate TLS interception, ad blockers and privacy extensions can break a working app in ways you cannot reproduce. Ask for the browser console screenshot early.

## Storage: five places data can live

| Store | Size | Lifetime | Use |
|---|---|---|---|
| Cookies | ~4 KB each | until expiry | session tokens |
| `localStorage` | ~5–10 MB | until cleared | preferences, drafts |
| `sessionStorage` | same | until tab closes | per-tab state |
| IndexedDB | hundreds of MB | until cleared | offline data, caches |
| Cache API | large | until cleared | offline assets (service workers) |

The security rule that matters: **never put a long-lived secret in `localStorage`**. Any script on the page can read it, and XSS is common. Session cookies with `HttpOnly` are safer because JavaScript cannot touch them.

## The cache, and the reload you think you did

Browsers cache aggressively, at several layers: memory cache, disk cache, service worker cache, and the HTTP cache governed by `Cache-Control` and `ETag`. "I cleared the cache" often means only one of those.

The reliable sequence when a change does not appear:

1. DevTools open → Network → **Disable cache** checked → reload.
2. If it is still stale: hard reload (Ctrl+Shift+R), or DevTools → Application → Clear storage.
3. If it is *still* stale: a service worker is serving it. Application → Service Workers → Unregister.
4. If it is still stale, it is not the browser; check the CDN and the server.

That escalation is worth memorising, because "the deploy did not work" is a browser cache more often than a deployment.

## DevTools: the five panels that earn their place

| Panel | Question it answers |
|---|---|
| Network | what was requested, in what order, how long each phase took, what came back |
| Console | what the page logged, and what it threw |
| Elements | what the DOM actually is (not what the HTML source says) |
| Application | cookies, storage, service workers, manifest |
| Performance | where the time went: scripting, layout, paint, idle |

The Network panel is the one an FDE lives in. It shows the waterfall — DNS, connect, TLS, waiting (TTFB), download — per request. A page that takes four seconds shows exactly which of forty requests is the four-second one, and whether the delay is the server (long "waiting") or the transfer (long "content download").

## What this means for the customer's laptop

Three constraints you will meet, all of them invisible on a developer machine:

- **CPU.** A low-end laptop renders the same page three to five times slower. A dashboard with 50 charts and animations is unusable there, and fine on yours.
- **Memory.** Thirty tabs plus your app plus the corporate security agent can exhaust 4 GB. Your app's memory footprint is part of the customer's budget.
- **Network.** High latency and packet loss make the handshake-dominated parts (many domains, many connections) hurt disproportionately. Fewer requests beats smaller requests.

The FDE habit: test on the worst machine you can find — or simulate it. DevTools → Performance → CPU throttling ×6, Network → "Slow 4G". If the page is still usable, it will survive a real customer.

:::practice "Watch a page being built"
Open DevTools on a heavy page (a news site is perfect), Network tab, disable cache, reload, and sort by duration. Find the slowest request and read its timing breakdown. Then open the Performance panel and record two seconds of scrolling. Write down the largest colour band: scripting (yellow), layout (purple), or paint (green). That band is the bottleneck, and each one has a different fix.
:::

## The FDE framing

The browser is the only runtime you ship to that you do not control: unknown version, unknown extensions, unknown network, unknown hardware. That is not a reason to avoid it — it is why the web won. It is a reason to keep pages small, requests few, and error handling visible: a blank white screen with a console error is the worst user experience in software, and it is almost always a JavaScript exception that nobody caught.

The next chapter puts the whole path together — from URL to pixels — and names where each stage fails.

:::resources
WATCH | The browser is a runtime — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+browser+runtime | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
