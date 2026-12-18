# Authorization: scopes, roles, and least privilege

> Authentication tells you who called. Authorization decides what they may do — and in an integration, it is the only thing standing between a bug and another tenant's data.

## Two layers of permission

An integration has two independent permission systems, and confusing them produces real incidents:

- **The token's scope**: what the vendor allows this credential to do at all.
- **The user or tenant's rights**: what this account may do within your system.

A token with `invoices:write` still must not write an invoice for a tenant the caller does not own. Scope is a ceiling; tenancy is a filter. Both are checked on every request.

## Model the permissions explicitly

Write permissions as data, not as scattered `if` statements:

```text
resource:invoice  action:read   roles: [billing, admin]
resource:invoice  action:write  roles: [billing, admin]
resource:customer action:read   roles: [support, admin]
resource:api_key  action:write  roles: [admin]
```

A table like this has four benefits: it is reviewable, it can be tested, it can be rendered in an admin UI, and it can be audited. Ad-hoc checks end up inconsistent, and the inconsistency is the vulnerability.

## Tenant isolation is not optional

Every data access in a multi-tenant integration must be filtered by the tenant, and the filter must not be optional:

- Put the tenant id in the session or the job context, not in the request body.
- Apply the filter in one place: a repository, a query builder, or database row-level security.
- Never accept `tenant_id` from the client as the authority for access.
- Test with two tenants: a call as A must never return B's row.

Row-level security in Postgres is a strong default: even a forgotten `where` clause cannot leak, because the database enforces it. Where it is not available, use a repository layer with a required tenant scope and a lint rule or type that prevents raw queries.

## Service-to-service identity

When a backend calls another service or a vendor on behalf of a user, decide how identity travels:

- **Pass-through**: forward the user's token. Simple, and it means the downstream must accept that provider's tokens.
- **Exchange**: swap the user's token for a short-lived token scoped to the downstream. Stronger and cleaner; requires provider support.
- **Act-as with an audit claim**: the service's own credential plus a claim naming the user. Common in internal platforms; needs careful logging.

Whatever you choose, the downstream must be able to log "who did this, on whose behalf". An integration that acts as a superuser and forgets the user is unauditable.

## Scopes in practice

Vendor scopes vary wildly: some are coarse (`read`, `write`), some are per-resource, some are per-field. Trade rules:

- Request the smallest set that makes the feature work, and document the mapping from feature to scope.
- If a vendor's only option is broad, isolate that credential: one integration, one purpose, one key.
- When a scope is missing at runtime, fail with a message a human can act on: "Reconnect Salesforce and grant `read:accounts`".
- Do not silently degrade: a partial permission that returns empty data looks like "no records", which is a lie.

## Delegated and customer credentials

Sometimes the client's customer must connect their own account to your app:

1. The customer starts the flow from your UI.
2. You redirect to the provider with your client id and the customer's consent.
3. You store the resulting tokens against that customer's record, encrypted.
4. Every later call uses that customer's tokens, and every failure marks that connection as needing attention.

Design the connection as an entity with a state: `connected`, `needs_reauth`, `revoked`, `error`. Show the state, the account name, and the last successful call. Notifications for `needs_reauth` should reach the customer, not only your logs.

## The admin surface

Integrations need an operator view, and it must be protected:

- Who can see and change credentials: an explicit role, not "anyone with portal access".
- Every change is audited: who, when, what changed, no secret values in the log.
- Test and revoke actions, with confirmation.
- A "last used" timestamp per credential, so stale keys can be removed.

That last feature enables housekeeping, and housekeeping is how keys get rotated.

## Common authorization defects

From real client audits:

1. **IDOR**: an endpoint takes an object id and does not check ownership. Fix with tenant-filtered lookups.
2. **Trusting the client's role**: a role in the JWT or the request body that the server accepts. Derive roles server-side.
3. **Webhook endpoints with no verification**: anyone can post an event. Verify signatures and check the tenant.
4. **Admin endpoints hidden in the UI**: the route exists and is callable. Authorise on the server, always.
5. **Broad service keys**: one key for everything, in every environment. Split them.
6. **No audit of credential changes**: a compromised key leaves no trace.

Each is cheap to prevent and expensive to discover in a security review.

## Proving it

Authorisation needs tests, and the tests must be adversarial:

- For each endpoint, a test that an unauthorised role gets `403`, not `200` with empty data.
- A test that tenant A cannot read or write tenant B's record, by id.
- A test that an expired or revoked token gets `401`, not a fallback.
- A test that a webhook with a bad signature is rejected before any processing.
- A test that the audit log records a credential change.

These five tests per integration catch the defects above, and they are the evidence a client's security team asks for.

:::practice "Write the permission table"
1. List the resources and actions in your integration.
2. Map each to roles, in a table, in the repository.
3. Implement one tenant-filtered repository and prove A cannot read B.
4. Add one adversarial test per endpoint: wrong role, wrong tenant, bad token.
5. Add an audit entry for a credential change and a "last used" field.
:::

:::resources
WATCH | Authorization — scopes, roles, tenancy, and least privilege (search: authorization rbac multi tenant api least privilege) | https://www.youtube.com/results?search_query=authorization+rbac+multi+tenant+api+least+privilege | list the two permission layers
READ | OWASP Authorization Cheat Sheet | — | find one IDOR in your own code
:::

:::checklist
- Permissions are a table in the repository, not scattered checks.
- Tenant filtering happens in one enforced place.
- Identity travels to downstream services with an auditable claim.
- Scopes are minimal and mapped to features; missing scopes fail loudly.
- Adversarial authorisation tests exist for each endpoint.
