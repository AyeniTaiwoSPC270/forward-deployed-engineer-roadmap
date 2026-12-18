# Authentication and authorization

> Authentication asks who you are. Authorization asks what you may do. Confusing them produces an API that lets any logged-in user read everyone's data — which is most breaches.

## Passwords

```python
from passlib.context import CryptContext
pwd = CryptContext(schemes=["argon2"], deprecated="auto")

hashed = pwd.hash("correct horse battery staple")
ok = pwd.verify(candidate, hashed)
```

Rules that are not negotiable:

- **Argon2id or bcrypt.** Not SHA-256, not MD5, not "SHA-256 with a salt" — those are fast by design, which is the opposite of what you want.
- **Never log or return a password**, including inside a validation error's `input`.
- **Compare in constant time** for tokens and API keys (`hmac.compare_digest`). `==` leaks length and prefix through timing.
- **Rehash on login** when the cost factor changes; `deprecated="auto"` plus `needs_update` does this for you.

## Tokens, with their costs

| Scheme | State | Revoke | Use when |
|---|---|---|---|
| opaque session id in a cookie | server-side store | delete the row — instant | browser clients, you control the front end |
| JWT access token | none | not until expiry (unless a denylist) | service-to-service, short-lived (5–15 min) |
| JWT + refresh token | refresh row | revoke the refresh | mobile/SPA needing long sessions |
| API key | hashed row | delete/rotate the row | machine clients, server-to-server |

A JWT is signed, not encrypted: anyone can read the payload. Putting an email or a role in it is fine; putting anything confidential is not. And a JWT cannot be revoked before expiry without state — so keep the lifetime short and treat the refresh token as the real credential.

```python
from jose import jwt, JWTError

def issue(user: User) -> str:
    return jwt.encode({"sub": str(user.id), "scopes": user.scopes,
                       "exp": now() + timedelta(minutes=10)},
                      settings.jwt_secret, algorithm="HS256")

def current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except JWTError:
        raise HTTPException(401, "invalid token", headers={"WWW-Authenticate": "Bearer"})
    ...
```

`algorithms=["HS256"]` must be explicit. The `alg: none` attack and the RS256→HS256 confusion attack both work on code that lets the token choose the algorithm. This is a two-word fix for a critical vulnerability.

:::box warn "401 must carry `WWW-Authenticate`"
RFC 9110 requires it on `401`. Without it some clients will not re-authenticate, and some proxies treat the response as malformed. One header, and chapter 12 asks you for it again.
:::

## Cookies, if you have a browser client

```
Set-Cookie: session=...; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600
```

`HttpOnly` stops JavaScript reading it (XSS cannot steal it directly). `Secure` stops it travelling over HTTP. `SameSite=Lax` blocks cross-site `POST`s — the CSRF defence that costs nothing. `SameSite=None` requires `Secure` and reopens CSRF, so if you need it, add a CSRF token.

## Authorization: three models

1. **Ownership** — `resource.owner_id == user.id`. Cheapest, and the one people forget on the `PUT` path after adding it to `GET`.
2. **Scopes/roles** — `user.scopes` contains `tickets:write`. Coarse but auditable.
3. **Policy** — a rule over the resource's attributes (`user.id == ticket.assignee_id or user.role == "admin"`). Necessary once "who can see this" depends on the data.

The failure mode of all three is the same: the check exists on the list endpoint and not on the detail endpoint, or on `GET` and not on `PATCH`. The structural fix is to put the check in the dependency that *produces* the object:

```python
def owned_ticket(ticket_id: int, user: User = Depends(current_user),
                 db: DBSession = ...) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None or ticket.owner_id != user.id:
        raise HTTPException(404, "ticket not found")     # not 403: no existence oracle
    return ticket

@app.patch("/tickets/{ticket_id}")
def patch(ticket: Ticket = Depends(owned_ticket)): ...
```

Now there is no way to write a handler on that resource that skips the check, because the ticket arrives only through the guarded dependency.

## The checks that catch real attacks

- **Object-level authorization on every route**, including nested ones (`/teams/{id}/members/{uid}` — check the team *and* the member).
- **Mass assignment**: a `TicketIn` that includes `owner_id` lets a client reassign. Request models should contain only fields a client may set.
- **Token in a URL**: tokens in query strings end up in logs, referrers and browser history. Header or cookie only.
- **Rate limit login** by IP *and* by account, with a constant response time whether or not the account exists.
- **Enumeration**: identical response for "no such user" and "wrong password".

:::practice "Break your own endpoint"
Build a two-user API with one owned resource. Log in as user A, then try to read, patch and delete user B's resource by id. Record the status for each. If any is `200`, you have found the bug this chapter exists to prevent. Then check whether your `PATCH` model lets A set `owner_id`.
:::

:::resources
WATCH | Authentication and authorization — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+authentication+authorization | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Passwords are Argon2/bcrypt, never in logs or error bodies.
- `algorithms=[...]` is explicit on every `jwt.decode`.
- The ownership check is inside the dependency that loads the object.
- Login is rate limited and does not reveal whether an account exists.
:::

:::newpage
:::
