# Progressive enhancement, and why it still matters

> Build the page so it works with HTML, improves with CSS, and becomes an app with JavaScript. That ordering is not nostalgia; it is the reason a page survives a slow network, a disabled script, and a crawler.

## The three layers

```html
<!-- works: a form that posts to the server -->
<form action="/orders" method="post">
  <label for="q">Find an order</label>
  <input id="q" name="q" required>
  <button>Search</button>
</form>
```

Then CSS makes it look right, then JavaScript intercepts the submit and updates the page without a reload. If the script fails, the form still works.

The failure mode of the opposite approach — render nothing, then hydrate — is a blank page when the bundle fails to load, which is exactly the situation (a bad connection) where a fallback would be most valuable.

## What degrades gracefully

- **Links** that are real `<a href>` before a router intercepts them.
- **Forms** that `POST` before `preventDefault`.
- **Details** that open with `<details>`, styled with CSS, no script.
- **Validation** with HTML attributes, enhanced by script messages.
- **Images** with `alt` before a lazy-loading library touches them.

```html
<a href="/orders/8821" data-client-link>Order 8821</a>
```

```js
document.addEventListener("click", (e) => {
  const a = e.target.closest("[data-client-link]");
  if (!a || e.metaKey || e.ctrlKey || a.target === "_blank") return;   // let the browser do its job
  e.preventDefault();
  navigate(a.href);
});
```

That modifier-key check is the difference between a router that respects users and one that breaks open-in-new-tab.

## The noscript reality

Most users have JavaScript. The users who do not include crawlers, some assistive tools, locked-down corporate browsers, and anyone on a connection where the bundle never arrived.

You do not need a full no-JS app. You need the *content* and the *critical action* to survive:

```html
<noscript><p>Search is still available in the basic form below.</p></noscript>
```

## Performance is the real argument

Progressive enhancement is a performance strategy.

- The HTML arrives first and paints.
- CSS is small and cached.
- JavaScript is deferred, and its absence does not block the content.

A server-rendered page with 50 KB of HTML often beats a 300 KB bundle that must parse before anything appears. That is why server rendering returned.

## Islands and partial hydration

The modern form: render HTML on the server, and hydrate only the interactive parts.

```html
<search-box data-endpoint="/api/search"></search-box>
<script type="module" src="/islands/search-box.js"></script>
```

Each island is a separate script that finds its element and attaches behaviour. The rest of the page is static, and costs nothing to load.

This is the architecture of Astro, and of many hand-rolled sites: static by default, interactive where needed.

## Feature detection, not browser detection

```js
if ("IntersectionObserver" in window) { observe(); } else { loadAll(); }
```

User-agent sniffing is wrong for every browser that lies, and every one does. Detect the capability, provide the fallback.

Two patterns:

**Polyfill** when the behaviour is essential and a polyfill exists.

```html
<script type="module" src="/polyfills/dialog.js"></script>
```

**Progressive fallback** when it is not: `content-visibility` unsupported means the list is simply fully rendered.

## Cut the mustard

Older pattern, still useful: decide whether to load the enhanced bundle at all.

```js
if ("fetch" in window && "Intl" in window && "Promise" in window) {
  import("/app.js");
} else {
  document.documentElement.classList.add("legacy");
}
```

A legacy path can be plain HTML and a form post. The cost is maintaining two paths; the benefit is not shipping a megabyte of polyfills to everyone.

## CSS as enhancement that cannot fail

- **Grid and flex with sensible fallbacks**: an unsupported property is ignored, and block layout remains readable.
- **`@supports`** for optional effects:

```css
@supports (display: grid) {
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }
}
```

- **Container queries** with a media-query fallback for older browsers.
- **`aspect-ratio`** with a padding-top fallback only if you support very old browsers.

## Testing the degradation

1. **Disable JavaScript** in devtools and reload. The content should be there, and the primary form should still submit.
2. **Block the bundle** (Network → block request URL) and confirm the page is usable.
3. **Throttle to Slow 3G** and watch what appears first.
4. **Turn off images** and check the layout and alt text.
5. **Use the page with a keyboard only.**

Five checks, and each one surfaces a different class of fragility.

## When enhancement is not worth it

A dashboard that is useless without live data from an authenticated API may legitimately require JavaScript. The honest position: state the requirement, and design the loading and error states carefully rather than pretending.

The rule of thumb: **content pages and forms** should work without script; **applications** may require it, and must then degrade well when the script loads slowly.

## A checklist

- Every navigation is a real link, with modifier keys respected.
- Primary forms work without JavaScript.
- Content is in the server response, not injected after hydration.
- Capability detection replaces user-agent checks.
- The page was tested with JavaScript disabled and the bundle blocked.

:::practice "Degrade a page"
1. Disable JavaScript and record every broken action on a content page.
2. Convert one link-driven interaction to a real `<a href>` with an enhancement.
3. Make a search form work as a plain POST, then enhance it.
4. Block the bundle and confirm the page still renders and submits.
5. Add `@supports` around a modern layout and check the fallback.
6. Replace a user-agent check with a capability check.
:::

:::resources
WATCH | Progressive enhancement, and why it still matters — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+progressive+enhancement+still+matters | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Content and the primary action work with JavaScript disabled.
- Navigation uses real links that respect modifier keys.
- Capability detection is used instead of user-agent sniffing.
:::
