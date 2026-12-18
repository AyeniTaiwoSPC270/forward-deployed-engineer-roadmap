# Authentication: OAuth 2.0 and OIDC

> Authentication answers "who is this". In integrations the answer is rarely a password: it is a token issued by an identity provider, with a lifetime, a scope, and a revocation story.

## The four flows you will meet

OAuth 2.0 defines several ways to get a token. Three matter in practice, and one is a trap.

**Authorization code with PKCE.** For apps where a user signs in: mobile, desktop, single-page web. The client sends the user to the provider, receives a code, and exchanges it with a code verifier. PKCE stops an attacker who intercepts the redirect from using the code.

**Client credentials.** For machine-to-machine calls with no user. The service authenticates with its own id and secret and receives a token for its own permissions. This is the right flow for backend integrations.

**Device code.** For devices with no browser or keyboard: TVs, kiosks, CLI tools. The user approves on a phone.

**Implicit.** Deprecated. It returns a token in the URL fragment, where it leaks into history, logs, and referrers. Do not use it, and do not let a vendor talk you into it.

## The code flow, step by step

```text
1. Client generates state (random) and code_verifier (random).
2. code_challenge = base64url(sha256(code_verifier)).
3. Redirect to /authorize?response_type=code&client_id=...&redirect_uri=...
     &scope=...&state=...&code_challenge=...&code_challenge_method=S256
4. User authenticates; provider redirects to redirect_uri?code=...&state=...
5. Client checks state matches, then POSTs code + code_verifier to /token.
6. Provider returns access_token, refresh_token, expires_in, id_token.
```

Details that are actually load-bearing:

- **State** prevents cross-site request forgery on the redirect. Compare it exactly; do not skip it because "it is only an app".
- **PKCE** is required for public clients and recommended everywhere.
- **Redirect URI** must be registered exactly, with no wildcards, and checked by the provider. For mobile, prefer the system browser with a claimed https link over an embedded web view.
- **The token endpoint** is called server-side or from the app without a secret; public clients have no client secret worth defending.

## Tokens: access, refresh, ID

- **Access token** authorises API calls. Short-lived: minutes to an hour. Treat it as opaque even when it is a JWT you could parse.
- **Refresh token** gets a new access token. Long-lived, rotate on use, and store it as a secret.
- **ID token** (OIDC) proves the user's identity to the client. It is a JWT with `sub`, `iss`, `aud`, `exp`, and often name and email. Validate signature, issuer, audience, and expiry before trusting any claim.

The common mistake is using an access token as proof of identity. It is proof of authorisation, and it may be a token with no user behind it.

## Scopes and least privilege

A scope is a promise of what a token can do. Request the minimum:

- Split read and write.
- Separate administrative scopes; never request them for a normal integration.
- Do not reuse one token for everything; a leaked token should have a small blast radius.
- Record which scope each operation needs, in the code and in the contract.

The test: if this token leaked, what could an attacker do? If the answer includes "read every customer's data", the scope is too broad.

## Token storage and handling

- Backend integrations: store client secrets in a secret manager, inject at runtime, never in the repository or an image.
- Mobile: refresh token in secure storage, access token in memory.
- Logs: never log the token, the code, or the code verifier. Scrub `Authorization` headers by default.
- URLs: never pass tokens in query strings; they land in logs, proxies, and analytics.

Rotation: assume every long-lived credential will be rotated, and build for it. A refresh token that cannot be rotated forces a manual reconnection, which is a support incident.

## Revocation and the failure modes

OAuth has three ways a token stops working, and clients must handle all of them:

1. **Expired**: refresh it.
2. **Revoked**: the user removed access, or an admin did. Refresh returns `invalid_grant`; the integration must mark itself disconnected and tell a human.
3. **Scope changed**: the token is valid but lacks a permission. Refresh, and if still missing, mark the integration as needing reconnection.

The disconnected state is a product state: show it in the admin UI, name the account, and give a reconnect button. An integration that silently reconnects forever after a revocation generates support tickets and security questions.

## Service accounts and key-based auth

Some vendors use API keys or signed requests instead of OAuth.

- **API key**: simple, long-lived, and dangerous. Scope it to the narrowest permission, one key per integration, and rotate on a schedule.
- **HMAC-signed requests**: a shared secret signs the method, path, timestamp, and body. This is strong if the timestamp window is short and the signature covers the body.
- **Mutual TLS**: client certificates. Strong, and painful to operate; use when contractually required.
- **JWT assertion** (client credentials with a signed assertion): common with Google and similar providers. Sign with a private key, keep the certificate current, and set short expiry.

Whatever the mechanism, record the owner, the rotation date, and the last use. A key nobody uses is a key nobody rotates.

## Multi-tenant and per-customer credentials

Client integrations usually mean per-customer credentials:

- Store them per tenant, encrypted at rest, with an audit trail of access.
- Use one credential per environment; never share production keys with staging.
- Support many credentials concurrently, because a client's customers connect on their own schedule.
- Design a re-consent flow: a customer can revoke access in their own settings, and your integration must recover.

This is where "it worked in the demo" meets "300 customers, 40 of whom rotated their password last month".

:::practice "Trace one token"
1. Implement the code flow with PKCE against a test provider, including state checks.
2. Log every step except the token and verifier; confirm they are absent from logs.
3. Request the narrowest scope that works, and prove a call fails without it.
4. Force a token expiry and a revocation; handle both differently.
5. Write the reconnect flow that a revoked integration needs.
:::

:::resources
WATCH | OAuth 2.0 and OIDC — code flow, PKCE, tokens, and scopes (search: oauth 2.0 pkce authorization code flow explained oidc) | https://www.youtube.com/results?search_query=oauth+2.0+pkce+authorization+code+flow+explained+oidc | explain why implicit is deprecated
READ | OAuth 2.0 Security Best Current Practice, sections 1–4 | — | check your redirect URI handling
:::

:::checklist
- The flow is chosen per client type: code with PKCE, client credentials, or device code.
- State is verified and PKCE is used for public clients.
- Scopes are minimal, and each operation's scope is documented.
- Expiry, revocation, and scope loss are handled as distinct states.
- Credentials are per tenant and per environment, encrypted, rotated, and audited.
