# Scripts you did not write

> XSS is the bug where a page runs someone else's JavaScript in your users' session. It is common because the fix is one API choice in a hundred places, and the damage is total.

## Three kinds

**Stored**: the payload is saved on the server and served to everyone. A comment field, a profile name, a support ticket.

**Reflected**: the payload is in the request and echoed into the response. A search term rendered directly into "You searched for …".

**DOM-based**: the payload never reaches the server; client code writes it into the page from `location.hash` or `location.search`.

```js
// DOM-based XSS, no server involved
document.getElementById("greeting").innerHTML = `Hello ${new URLSearchParams(location.search).get("name")}`;
```

## The injection points

You are at risk wherever a string becomes code or markup.

```js
el.innerHTML = userInput;                 // parses markup, runs event handlers
el.outerHTML = userInput;
el.insertAdjacentHTML("beforeend", userInput);
document.write(userInput);
eval(userInput);
new Function(userInput);
setTimeout(userInput, 0);
el.setAttribute("href", userInput);       // javascript: URI
```

The last one is the one people miss: `<a href="javascript:alert(1)">` is executable.

## The fix: text, not markup

```js
el.textContent = userInput;               // never parses
el.setAttribute("title", userInput);      // attribute value, no markup
el.href = safeUrl(userInput);             // validate the scheme
```

For frameworks: React, Vue, and Svelte escape interpolated values automatically. The escapes are `dangerouslySetInnerHTML`, `v-html`, and `{@html}` — the names are honest, and each needs sanitising.

## Sanitising when HTML is required

Some features genuinely accept markup: a rich-text comment, a CMS body. Use a maintained sanitiser, allow an explicit list of tags, and strip everything else.

```js
import DOMPurify from "dompurify";
const clean = DOMPurify.sanitize(dirty, { ALLOWED_TAGS: ["b", "i", "a", "p", "ul", "li"] });
el.innerHTML = clean;
```

Rules: **allow-list, never block-list**; **sanitise on output**, not (only) on input; and keep the library updated, because sanitiser bypasses are found regularly.

## URLs

```js
function safeUrl(raw) {
  try {
    const u = new URL(raw, location.origin);
    return u.protocol === "http:" || u.protocol === "https:" ? u.href : null;
  } catch { return null; }
}
```

Apply it to anything user-controlled that becomes an `href`, `src`, or `srcset`. A `javascript:` or `data:text/html` URL is an XSS with an innocent-looking attribute.

## Context matters

The escaping that is right depends on where the value lands: HTML text, an attribute, a `<script>` block, a CSS context, a URL. A single "escape everything" function is always wrong somewhere.

```js
// wrong: HTML-escaping inside a script block
const json = "<script>const data = " + escapeHtml(JSON.stringify(x)) + "</script>";

// right: JSON with < escaped
const json = `<script>const data = ${JSON.stringify(x).replace(/</g, "\\u003c")}</script>`;
```

## Content Security Policy

CSP limits where scripts may come from, and it is the backstop for the injection you missed.

```http
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-r4nd0m'; object-src 'none'; base-uri 'none'
```

- **`'self'`** allows same-origin scripts only; an injected `<script src="https://evil.example">` is blocked.
- **Nonces** allow a specific inline script: `nonce="r4nd0m"`, generated per response.
- **Hashes** allow a specific inline script by content.
- **`'unsafe-inline'`** in `script-src` defeats almost all of the protection.
- **`object-src 'none'`** blocks plugin embedding; **`base-uri 'none'`** blocks `<base>` hijacking.

Roll out with `Content-Security-Policy-Report-Only` and a `report-uri`, fix what shows up, then enforce.

## The dangerous sink list

Search the codebase for these and audit each hit:

```bash
grep -rn "innerHTML\|outerHTML\|insertAdjacentHTML\|document.write\|dangerouslySetInnerHTML\|v-html" src/
```

Every hit needs a reason and, if it takes data, a sanitiser.

## Trusted Types

A newer defence: with `require-trusted-types-for 'script'`, assigning a plain string to `innerHTML` throws. You must pass a value created by a policy.

```js
const policy = trustedTypes.createPolicy("default", { createHTML: (s) => DOMPurify.sanitize(s) });
el.innerHTML = policy.createHTML(raw);
```

Browser support is Chromium-only, but the enforcement surfaces every sink in your code, which is valuable even as a test.

## Stored XSS is a backend problem too

The frontend fix does not protect other clients: an API serving unescaped user content to a mobile app, a PDF generator, or an email template is still vulnerable. Sanitise at the boundary where the data is rendered, in every client, and store the raw value once.

## Testing

- **A manual payload** in every text field: `<img src=x onerror=alert(1)>`. If an alert fires, you have a bug — in a test environment.
- **Automated scanning** in CI for the sink patterns.
- **A CSP report-only run** in staging, checked for violations from real usage.
- **A regression test** for each fixed sink: render the payload, assert it appears as text.

:::practice "Find and fix one"
1. Inject a payload into a search field and observe whether it executes.
2. Find every `innerHTML` in a project; classify each hit.
3. Replace a string-built list with `textContent` and DOM nodes.
4. Add DOMPurify to the one place that needs markup.
5. Validate a user-supplied URL before it becomes an `href`.
6. Add CSP in report-only mode, then enforce a nonce-based policy.
:::

:::resources
WATCH | Scripts you did not write — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+scripts+did+write | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- No user input reaches `innerHTML`, `eval`, or an attribute URL without sanitising or validating.
- A CSP with nonces enforces in production, and reports were reviewed before enforcement.
- Every dangerous sink in the codebase has been found and either fixed or justified.
:::
