# Hardening: the defaults that are wrong

> A framework's defaults are chosen for a tutorial, not for a service holding a client's data. Hardening is the short list of things to change before anyone else can reach the deployment.

## CORS, precisely

A browser blocks cross-origin reads unless the server allows them. The dangerous configuration is the convenient one:

```python
# do not ship this
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
```

`*` with credentials is invalid in the spec and some servers echo the origin instead, which means any site can make authenticated requests with the user's cookies. That is a full account takeover.

The correct configuration:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.example.com"],   # explicit list
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["authorization", "content-type"],
    max_age=600,
)
```

Rules: an explicit origin list; no wildcard with credentials; and allow only the methods and headers you use. `allow_origins` values must be exact — `https://*.example.com` is not supported and silently fails, which leads people to `*`.

## Security headers

Four headers, one middleware, meaningful protection:

```python
@app.middleware("http")
async def headers(request, call_next):
    r = await call_next(request)
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    r.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    return r
```

- **nosniff**: stops the browser guessing a content type, which turns an uploaded text file into executable HTML.
- **X-Frame-Options / frame-ancestors**: prevents clickjacking.
- **Referrer-Policy**: stops leaking URLs (which may contain tokens) to third parties.
- **CSP**: the strongest and most disruptive. For an API returning JSON it is nearly free; for a server-rendered app, start in report-only mode and tighten.

Add `Strict-Transport-Security` once HTTPS is reliable, and `max-age` long. Removing HSTS is painful, so get the domain list right first.

## Cookies and sessions

If you use cookies:

```python
response.set_cookie(
    "session", token,
    httponly=True,      # not readable by JavaScript
    secure=True,        # HTTPS only
    samesite="lax",     # not sent on cross-site POST
    max_age=3600,
    path="/",
)
```

`SameSite=Lax` stops most CSRF; `None` requires `Secure` and reopens CSRF, so pair it with a token. `HttpOnly` means an XSS bug cannot steal the session directly — it can still act as the user, so it is a mitigation, not a fix.

Sessions must be revocable: store them server-side, or use short-lived tokens with a refresh token that can be revoked. A JWT valid for 24 hours cannot be logged out.

## Trusting headers

Behind a proxy, `request.client.host` is the proxy. Use the forwarded headers, and only from a proxy you control:

```python
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["10.0.0.0/8"])
```

Without the trust list, a client sets `X-Forwarded-For: 127.0.0.1` and bypasses any IP-based rule, including your rate limiter and your admin allow-list. This is a real bypass, not a theoretical one.

## The debug surface

Never ship with debug on.

- **Stack traces in responses** leak file paths, library versions and sometimes environment variables.
- **Interactive docs** (`/docs`) should be disabled or protected in production if the API is not public.
- **`/metrics`, `/health`, `/debug`** must not be internet-facing without authentication. The admin endpoints are the ones that get scanned.
- **Verbose error messages** ("user with email x not found") are enumeration oracles.

```python
@app.exception_handler(Exception)
async def unhandled(request, exc):
    rid = ctx.get()["request_id"]
    logger.exception("unhandled", extra={"request_id": rid})
    return JSONResponse({"detail": "internal error", "request_id": rid}, status_code=500)
```

The id lets support find the detail in the logs; the response says nothing.

## Dependency and configuration hygiene

- **Pin dependencies** with a lockfile and audit them in CI.
- **Secrets from the environment or a manager**, never defaults in code. A default `SECRET_KEY = "changeme"` is a forgeable session in production.
- **Fail fast on missing configuration**: validate at startup, crash rather than run with a wrong default.

```python
class Settings(BaseSettings):
    database_url: PostgresDsn
    secret_key: SecretStr = Field(min_length=32)
    model_config = SettingsConfigDict(extra="forbid")
```

`min_length=32` and `extra="forbid"` catch the placeholder and the typo at boot, which is far cheaper than at 3 a.m.

## Request size and parsing

- **Limit body size** at the proxy and in the app.
- **Limit JSON depth**: a deeply nested payload can exhaust the parser's stack.
- **Reject unknown fields** where the schema is strict (`extra="forbid"`), which also blocks mass assignment of `role` or `is_admin`.
- **Validate before authorising**? No — authorise first, then validate, and return 404 rather than 400 when the resource is not visible to the caller, or the error becomes an existence oracle.

## The authorisation check that is always missing

For every route with an `{id}`, ask: does this handler verify the object belongs to the caller?

```python
@app.get("/invoices/{id}")
async def get_invoice(id: int, user: User = Depends(current_user), db: Db = Depends(get_db)):
    inv = await db.fetchrow("SELECT * FROM invoices WHERE id=$1", id)
    if inv is None or inv["tenant_id"] != user.tenant_id:
        raise HTTPException(404)
    return inv
```

The `or` is the whole fix. Fetching by id and returning it is the IDOR bug, and it is the most common serious vulnerability in business applications. Write a test per resource with a second tenant's id asserting 404.

## A pre-launch checklist

Twelve items, each a line:

1. CORS: explicit origins, no wildcard with credentials.
2. Security headers set.
3. Cookies HttpOnly, Secure, SameSite.
4. Debug off; docs protected.
5. Stack traces never in responses.
6. Body size and JSON depth limited.
7. Rate limits on auth and expensive endpoints.
8. Every `{id}` route checks ownership.
9. Secrets from the environment, validated at startup.
10. Dependencies audited; no high-severity known issues.
11. HTTPS enforced, HSTS set.
12. Logs redact secrets and personal data.

An hour's work on a small service, and it removes the findings that fill a security review.

:::practice "Harden one service"
1. Replace a wildcard CORS configuration with an explicit origin list and test a cross-origin preflight.
2. Add the four security headers and check them with `curl -I`.
3. Set cookies HttpOnly, Secure, SameSite and verify the flags.
4. Turn off debug and protect `/docs`; confirm no stack trace on a forced error.
5. Add a body size limit and send a 100 MB request.
6. Write the ownership test for one resource and confirm it fails before the fix.
:::

:::resources
WATCH | Hardening: the defaults that are wrong — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+hardening+defaults+wrong | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- CORS lists explicit origins, and credentials never combine with a wildcard.
- Debug, docs and admin endpoints are closed to the internet.
- Every route with an id verifies ownership, with a test using a second tenant.
:::
