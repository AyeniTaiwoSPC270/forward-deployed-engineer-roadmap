# The browser is hostile ground

> Every line of your JavaScript runs in an environment where the user, an extension, and any script you included can read everything it can. Frontend security is about limiting what that reach costs.

## XSS: the one that matters

Cross-site scripting is injecting executable content into a page. React escapes text by default, so the risk is concentrated in a few APIs.

```tsx
<div dangerouslySetInnerHTML={{ __html: comment }} />   // dangerous by name
<a href={userUrl}>...</a>                               // javascript: URLs
<img src={userUrl} />                                   // onerror payloads
```

Rules:

**Never pass user content to `dangerouslySetInnerHTML`** without sanitising with a maintained library (DOMPurify), and prefer rendering structured content as elements.

**Validate URLs** to `http:` or `https:` before putting them in `href` or `src`.

```ts
const safe = (u: string) => /^https?:\/\//i.test(u) ? u : "#";
```

**Never `eval`, `new Function`, or `setTimeout("string")`.** They are remote code execution when any input reaches them.

**Markdown** is HTML in disguise. A markdown renderer that allows raw HTML is an XSS vector; disable it, or sanitise the output.

## Content Security Policy

CSP is the backstop for the XSS you missed. It tells the browser which sources may execute.

```http
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-{random}';
  style-src 'self' 'unsafe-inline';
  img-src 'self' data: https:;
  connect-src 'self' https://api.example.com;
  frame-ancestors 'none';
  base-uri 'none';
```

Roll it out in stages, because a strict policy breaks things:

1. **Report-only** (`Content-Security-Policy-Report-Only`) and collect violations.
2. Fix the inline scripts and the third-party domains that appear.
3. Enforce, starting with `frame-ancestors` and `object-src 'none'`.
4. Tighten `script-src` last, moving to nonces or hashes.

`'unsafe-inline'` on scripts defeats most of the protection; it is often left in because a framework injects inline code. Nonces are the fix.

## Where to keep tokens

Two options, and the honest trade.

**`localStorage`**: any XSS reads it. Simple, and common.

**`HttpOnly` cookie**: JavaScript cannot read it, so XSS cannot exfiltrate the token — but the XSS can still make authenticated requests as the user. It also needs CSRF protection (`SameSite=Lax` plus a token for cross-site cases).

**In-memory + refresh cookie**: the access token lives in a variable (lost on refresh), the refresh token is an `HttpOnly` cookie. Best of the three, and the most code.

None of these fixes XSS; they change what it costs. The priority order is: prevent XSS, then limit the blast radius.

## Third-party scripts

Every script you include can read the DOM, the storage, and the session. A tag manager is a remote code execution channel by design.

- **Load third parties only where needed**, not site-wide.
- **`integrity` hashes** on CDN scripts, so a compromised CDN cannot serve different code.
- **`sandbox` iframes** for embeds, and `allow` lists for what they may do.
- **A CSP `script-src` entry per vendor**, so an unlisted one is blocked.
- **Audit quarterly**: a vendor that was needed two years ago is still reading your pages.

```html
<script src="https://cdn.example.com/lib.js"
        integrity="sha384-..." crossorigin="anonymous"></script>
```

## Client-side authorisation is not authorisation

Hiding a button is not a permission check. The API must enforce every rule.

The frontend's job is to *reflect* permissions: hide actions the user cannot take, show a clear message, avoid offering a path that will 403. That is usability. The security is server-side, and a test with a lower-privileged token proves it.

The common bug: an admin page guarded by `if (user.role === "admin")` in React, with an API that accepts any authenticated user. The page is protected; the data is not.

## Secrets, keys, and the bundle

Everything in the bundle is public. That includes:

- API keys in `VITE_*` variables
- tokens in a config JSON
- internal URLs and feature flags you would rather not reveal
- comments and source maps

If a key must be used by the browser, it must be a key designed for public use (a publishable key with domain restrictions, a map token with referrer limits). A "secret" in frontend code is a leak with a delay.

## Clickjacking and framing

`frame-ancestors 'none'` (CSP) or `X-Frame-Options: DENY` stops your app being embedded in an attacker's page and overlaid with invisible buttons.

Also consider: `Cross-Origin-Opener-Policy` and `Cross-Origin-Resource-Policy` for isolation, especially once you use `SharedArrayBuffer` or high-resolution timers.

## Dependencies

The frontend supply chain is the largest attack surface most apps have.

- **Lockfile committed**, and `npm ci` in CI so builds are reproducible.
- **`npm audit`** on every build; fix high severity.
- **Dependabot or Renovate** with grouped updates, so patching is routine rather than an emergency.
- **Fewer dependencies**: every package is a maintainer, and some are compromised. The platform APIs chapter is a security chapter too.
- **Check the package before adding it**: downloads, last publish, whether it has a single maintainer and no tests.

## PostMessage and iframes

```js
window.addEventListener("message", (e) => {
  if (e.origin !== "https://trusted.example.com") return;   // exact origin
  handle(e.data);
});
```

Never use `"*"` as a target origin when the message contains anything sensitive, and never act on a message without checking `origin`. Validate the shape of `e.data` as you would any untrusted input.

## A pre-launch list

1. No `dangerouslySetInnerHTML` with unsanitised input.
2. URLs validated before use in `href`/`src`.
3. CSP enforcing, `frame-ancestors 'none'`.
4. No secrets in the bundle; public keys are domain-restricted.
5. Cookies `HttpOnly`, `Secure`, `SameSite`.
6. Third-party scripts minimised, hashed, and listed in CSP.
7. Authorisation enforced server-side, tested with a lower-privileged token.
8. Dependencies audited, lockfile committed.
9. Source maps private.
10. No `eval` or `new Function` on any path.

An hour with this list closes the findings that appear in every frontend security review.

:::practice "Attack your own app"
1. Find every `dangerouslySetInnerHTML` and attempt an injection with an `<img onerror>` payload.
2. Put a `javascript:` URL into a user-controlled link and observe.
3. Add a CSP in report-only mode, collect violations for a day, then enforce.
4. Check whether any token is in `localStorage`; describe the blast radius of an XSS.
5. Call an admin API with a member's token and confirm it is rejected.
6. Run `npm audit` and fix one high-severity issue.
:::

:::resources
WATCH | The browser is hostile ground — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+browser+hostile+ground | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- User content is never rendered as raw HTML without sanitising.
- CSP enforces `frame-ancestors 'none'`, and every third-party script is listed and hashed.
- Permissions are enforced by the API, and the frontend only reflects them.
:::
