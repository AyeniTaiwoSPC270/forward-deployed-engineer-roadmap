# Tenants: one service, many customers

> Most FDE work is a multi-tenant SaaS. The architecture choice — shared schema, schema per tenant, or database per tenant — decides your cost, your isolation, and how painful the largest customer becomes.

## The three models

**Shared schema**: every row has a `tenant_id`. One database, one set of tables. Cheapest, easiest to operate, and the isolation is entirely logical.

**Schema per tenant**: one database, a schema per tenant, the same tables in each. Moderate isolation, moderate operations, and migrations run N times.

**Database per tenant**: physically separate. Strongest isolation, highest cost, and the only model some regulated clients will accept.

The decision is driven by: number of tenants (hundreds vs tens of thousands), regulatory requirements, noisy-neighbour tolerance, and whether tenants demand their own backups and encryption keys.

Most products start shared and move the largest tenants out when they justify it. Designing for that escape hatch from day one is the practical compromise.

## Shared schema done properly

The failure mode is a forgotten `WHERE tenant_id = ?`, which returns another customer's data. It happens once, and it is a breach notification.

Two layers, both required.

**Application layer**: every query goes through a repository that injects the tenant, not through ad-hoc SQL. A lint rule or a code-review checklist helps; a code path that constructs SQL by hand should be rare and reviewed.

**Database layer**: row-level security.

```sql
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON invoices
  USING (tenant_id = current_setting('app.tenant_id')::uuid);
```

```python
async with db.transaction():
    await db.execute("SET LOCAL app.tenant_id = $1", tenant_id)
    rows = await db.fetch("SELECT * FROM invoices")
```

`SET LOCAL` scopes the tenant to the transaction. Without `LOCAL`, the setting persists on the pooled connection and the next request inherits it — a cross-tenant leak that only appears under connection pooling, which is always.

## Resolving the tenant

Before any query, the request must know its tenant. Four sources.

**The JWT claim**: the token carries `tenant_id`, signed, so it cannot be forged. The default for authenticated APIs.

**The subdomain**: `acme.app.example.com`. Nice for branding; requires wildcard TLS and careful parsing (never trust the `Host` header without validation against known tenants).

**A path segment**: `/api/v1/tenants/{id}/...`. Explicit, easy to document, and easy to get wrong if the handler trusts the path over the token.

**A header**: `X-Tenant-Id`. Works, and must be checked against the token's tenant, never trusted alone.

The rule: **derive the tenant from the authenticated identity, and compare any other source against it.** A path tenant that differs from the token tenant is a 403, not a redirect.

## Per-tenant configuration

Tenants want different settings: feature flags, branding, retention, limits, timezone, locale.

Store them in a `tenant_settings` table with typed columns, not a JSON blob of everything, and cache per tenant with a short TTL.

```python
@dataclass
class TenantConfig:
    tenant_id: uuid.UUID
    plan: str
    features: set[str]
    rate_limit: int
    retention_days: int
    timezone: str
```

The trap: configuration read on every request from the database, adding 5 ms to everything. Cache it in-process with an invalidation channel (Redis pub/sub on change), and accept a few seconds of staleness.

## Noisy neighbours

One tenant with a bulk import can starve everyone else.

Four controls.

**Per-tenant rate limits**, from the plan.

**Per-tenant concurrency limits** on expensive operations: a semaphore keyed by tenant, so one import cannot occupy all workers.

**Background jobs with fair scheduling**: a single FIFO queue lets one tenant's 10,000 jobs delay another's password reset. Use per-tenant queues or weighted round-robin.

**Query limits**: a statement timeout, so one tenant's pathological query cannot hold a connection for minutes.

```python
await db.execute("SET LOCAL statement_timeout = '5s'")
```

The last is the cheapest and most effective: a timeout converts an unbounded problem into a bounded error.

## Migrations across tenants

**Shared schema**: one migration, as normal.

**Schema per tenant**: N migrations, run in a loop, idempotent, with a record per tenant so a partial rollout is visible and resumable.

```python
for tenant in tenants:
    if not applied(tenant, version):
        apply(tenant, version)
        record(tenant, version)
```

**Database per tenant**: N databases, and the deploy must handle the ones that are unreachable. Never let one failed tenant block the rest.

In all three, the code must tolerate mixed schema versions during the rollout — the same expand/contract discipline as a single database.

## Isolation you can prove

Clients and auditors ask "can tenant A see tenant B's data?" A test suite that answers it:

- For every resource, request it with tenant A's token using tenant B's id; assert 404.
- Search endpoints: assert results never include another tenant's rows.
- Aggregates: assert counts match the tenant's own data.
- Exports and reports: same.
- Background jobs: assert a job enqueued by A cannot process B's records.

That suite is a day's work and it is the artefact that closes the security questionnaire.

## Data deletion and export

Per-tenant deletion is a contractual obligation (GDPR, and most enterprise contracts). It must be:

- **Complete**: every table, every derived store, every backup policy considered.
- **Auditable**: a record of what was deleted and when.
- **Tested**: on a staging tenant, with a verification query per table.

For a shared schema, that is a delete by `tenant_id` across dozens of tables plus the derived stores (search index, cache, warehouse). Keep a registry of stores, or the one nobody remembered becomes the finding.

## Choosing, in one paragraph

Start shared-schema with RLS and a strict repository layer. Move a tenant to its own schema or database when a contract demands it, when it is large enough that its load affects others, or when its data volume dominates the table. Build the escape hatch — a tenant-to-database mapping — early, because retrofitting it under a deadline is the worst version of this project.

:::practice "Isolate one tenant"
1. Add `tenant_id` to three tables and enable RLS with a policy.
2. Set the tenant per transaction and prove a cross-tenant read returns nothing.
3. Add a per-tenant rate limit and a statement timeout.
4. Write the cross-tenant test suite for one resource.
5. Implement per-tenant settings with a cached config and an invalidation channel.
6. Write the deletion checklist: every store that holds tenant data.
:::

:::resources
WATCH | Tenants: one service, many customers — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+tenants+service+many+customers | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The tenant comes from the authenticated identity, and RLS enforces it in the database.
- Expensive operations are limited per tenant, with a statement timeout.
- A cross-tenant test suite runs in CI for every resource.
:::
