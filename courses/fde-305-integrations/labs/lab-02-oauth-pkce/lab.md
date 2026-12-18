# Lab 2 — OAuth 2.0 with PKCE

**4 hours · 21 hidden tests · pass 70**

Build `oauth.py`: verifier and S256 challenge generation, an authorization URL, callback parsing, the token request form, and expiry with a refresh skew.

## Interface

```python
def code_verifier(seed=0, length=64) -> str
def challenge(verifier) -> str
def authorize_url(base, client_id, redirect_uri, scope, state, verifier) -> str
def parse_callback(url) -> dict
def token_form(client_id, code, redirect_uri, verifier) -> dict
def is_expired(expires_at, now, skew=60) -> bool
```

## Rules

- Verifier: 43–128 characters from `A-Z a-z 0-9 - . _ ~`, deterministic from an integer seed.
- Challenge: base64url of SHA-256, padding removed.
- URL includes `response_type=code`, `client_id`, `redirect_uri`, `scope`, `state`, `code_challenge`, `code_challenge_method=S256`; encodes the redirect; appends to an existing query.
- `parse_callback` raises on `error`, and requires both `code` and `state`.
- Token form returns the five standard fields, including `code_verifier`.
- `is_expired` is true when `now >= expires_at - skew`; skew non-negative.

## Tests check

Length, charset, determinism and seed sensitivity; the exact base64url digest; padding; required params; query encoding and appending; callback success/error/missing; the form; and the expiry boundary at exactly the skew.

:::checklist
- I can explain what PKCE prevents and what `state` prevents.
- No token ever appears in a URL or a log.
- I refresh before expiry, not after a 401.
:::
