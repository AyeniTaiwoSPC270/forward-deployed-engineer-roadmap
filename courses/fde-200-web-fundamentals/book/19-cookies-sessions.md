# Cookies, sessions, and being logged in

> "Logged in" is a small piece of state the browser sends with every request. Getting its flags right is the difference between a session that survives a reboot and one an attacker can steal.

## What a cookie is

A name-value pair the server asks the browser to store and to send on matching requests.

```http
Set-Cookie: sid=abc123; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=86400
```

```http
Cookie: sid=abc123
```

The attributes:

| Attribute | Effect |
|---|---|
| `HttpOnly` | JavaScript cannot read it (blocks most XSS theft) |
| `Secure` | HTTPS only |
| `SameSite=Lax` | not sent on cross-site POSTs or subresource loads |
| `SameSite=Strict` | not sent on any cross-site request |
| `SameSite=None` | cross-site allowed; requires `Secure` |
| `Path=/` | sent on all paths under `/` |
| `Domain=.example.com` | shared with subdomains |
| `Max-Age=86400` | lifetime in seconds; omit for a session cookie |

A cookie without `HttpOnly` is readable by `document.cookie`, which means any XSS steals the session.

## SameSite, and why it exists

CSRF is the attack where another site makes your browser POST to your bank. `SameSite=Lax` blocks the cookie on cross-site POSTs, which stops the attack for most forms.

`Lax` still sends the cookie on top-level GET navigation, which is why a link from an email logs you in.

`SameSite=None` is needed for genuinely cross-site embedding (a widget on another domain). It is a deliberate weakening, so use it only where required, and pair it with an explicit CSRF token.

## Sessions versus tokens

**Server session**: the cookie holds an opaque id, the server looks up the session in a store.

- Revocable immediately (delete the session).
- Trivial logout, and a "log out everywhere" button.
- Needs a shared store when there are many servers.

**Signed token (JWT)**: the cookie or header contains claims signed by the server.

- No store lookup; any server can verify.
- Hard to revoke before expiry (needs a deny list, which is a store again).
- Easy to over-trust: a JWT is encoded, not encrypted, and readable by anyone.

For a normal web app, a server session with an `HttpOnly` cookie is simpler and safer. Use tokens when a third-party API must verify identity without calling you.

## Where the cookie goes

```ts
res.cookie("sid", sessionId, {
  httpOnly: true,
  secure: true,
  sameSite: "lax",
  path: "/",
  maxAge: 24 * 60 * 60 * 1000,
});
```

Rules:

- **Never put a token in `localStorage`** if an `HttpOnly` cookie can do the job; storage is readable by any script on the page.
- **`Domain`**: omit it to keep the cookie on the exact host; a parent domain shares with every subdomain, including ones you do not control.
- **`Path=/api`** limits exposure if the session is only needed for the API.

## CSRF, concretely

If the cookie is `SameSite=Lax` (or `Strict`), most CSRF is prevented. For the remaining cases — cross-site embedding, older browsers — use a double-submit token.

```html
<meta name="csrf-token" content="...">
```

```js
fetch("/api/orders", {
  method: "POST",
  headers: { "X-CSRF-Token": document.querySelector("meta[name=csrf-token]").content },
});
```

The server compares the header against the cookie or session, and rejects mismatches. An attacker's site can cause a request but cannot read the token.

Also: state-changing requests must never be `GET`. A link prefetch or an image tag can issue a GET from anywhere.

## Login, refresh, logout

A working flow:

1. **Login**: verify credentials, create a session with a random 128-bit id, set the cookie, rotate the id.
2. **Every request**: middleware loads the session; sliding expiry updates `Max-Age` if activity continues.
3. **Refresh**: the same cookie, rotated on a schedule, with the old id invalidated (prevents fixation).
4. **Logout**: delete the server-side session, then clear the cookie with `Max-Age=0`.

```ts
res.clearCookie("sid", { path: "/", httpOnly: true, secure: true, sameSite: "lax" });
```

Clearing the cookie alone is not logout: the token is still valid if someone has a copy. Delete the session server-side.

## Session fixation and rotation

If an attacker can set a victim's session id before login, they share the session afterwards. The fix: **rotate the id at login and at privilege changes**, and never accept a session id from a URL parameter.

## Duration and idle timeouts

- **Absolute lifetime**: 7–30 days for consumer apps, shorter for admin.
- **Idle timeout**: 30 minutes for a bank, 12 hours for a shop.
- **Remember me**: a separate long-lived token, revocable, and never the same as the session.

```ts
const expired = session.createdAt + ABSOLUTE_MS < Date.now() || session.lastSeen + IDLE_MS < Date.now();
```

## Reading cookies in the browser

```js
document.cookie;   // "theme=dark; other=1"
```

Parse it; the string is not an object. And remember: `HttpOnly` cookies do not appear here at all. A frontend that "checks whether the user is logged in" by looking for a cookie needs a session endpoint instead:

```ts
const me = await fetch("/api/me").then(r => r.ok ? r.json() : null);
```

## Consent and categories

Consent banners exist because of cookies used for tracking, not because of cookies in general. Essential cookies (session, CSRF, load balancing) do not need consent in most regimes; analytics and advertising do.

Practical rules: do not set non-essential cookies before consent, and never block the page render on a consent script (a common LCP killer).

## A checklist

- Session cookie is `HttpOnly`, `Secure`, `SameSite=Lax`, with no `Domain` unless needed.
- Session ids are random, rotated at login, and stored server-side.
- Logout deletes the session, not just the cookie.
- State-changing requests are POST/PUT/DELETE with a CSRF token where cross-site is possible.
- Tokens are not in `localStorage`, and the frontend uses `/api/me` for auth state.
- Absolute and idle timeouts are configured.

:::practice "Build a session"
1. Implement login that sets an `HttpOnly` cookie and a server-side session.
2. Verify `document.cookie` cannot see it.
3. Rotate the id at login and show an old id is rejected.
4. Add a double-submit CSRF token and prove a cross-site POST is rejected.
5. Add an idle timeout and a sliding refresh.
6. Implement logout that deletes the session and clears the cookie.
:::

:::resources
WATCH | Cookies, sessions, and being logged in — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+cookies+sessions+being+logged | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The session cookie is `HttpOnly`, `Secure`, and appropriately `SameSite`.
- Session ids rotate at login, and logout invalidates server-side state.
- No token lives in `localStorage`, and CSRF is handled explicitly where cross-site.
:::
