# Who can see what

> The database is the last line of defence for authorisation. Application bugs are common; a grant that should not exist is permanent, and it is the thing an auditor asks about first.

## Roles, not users

Grant to roles, assign roles to users. A grant to an individual is unmanageable the moment that person leaves.

```sql
CREATE ROLE app_read;
CREATE ROLE app_write;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO app_read;
GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_write;
GRANT app_read TO app_write;

CREATE ROLE svc_api LOGIN PASSWORD '...';
GRANT app_write TO svc_api;
```

Three principles, all violated constantly.

**Least privilege**: the API service does not need `DROP TABLE`, and the reporting user does not need `DELETE`.

**Separation by function**: migrations run as an owner role; the application runs as a role that cannot alter the schema. This single split prevents a whole class of incident in which a compromised app drops a table.

**No shared superuser**: if everyone connects as `postgres`, the audit log names nobody and revocation is impossible.

```sql
-- the migration role, used only by the deploy
CREATE ROLE migrator;
ALTER DATABASE mydb OWNER TO migrator;
-- the app connects as svc_api, which cannot DDL
```

## Default privileges

`GRANT ... ON ALL TABLES` applies to existing tables only. New tables created by the migrator are not accessible to the app role unless you set default privileges.

```sql
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_write;
```

Forgetting this produces the "works in staging, permission denied in production after the migration" bug, and it is the most common access-control mistake in Postgres.

## Row-level security

When different tenants share a table, the application filters by `tenant_id`. One forgotten `WHERE` is a cross-tenant data leak. Row-level security (RLS) enforces the filter in the database.

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON orders
  USING (tenant_id = current_setting('app.tenant_id')::int);
```

The application sets the tenant per request:

```python
with conn.transaction():
    conn.execute("SET LOCAL app.tenant_id = %s", (tenant_id,))
    rows = conn.execute("SELECT * FROM orders").fetchall()
```

`SET LOCAL` scopes it to the transaction, which prevents leaking a tenant across a pooled connection. Without `LOCAL`, the setting persists on the connection and the next request inherits it — a serious bug in any pooler.

Caveats: RLS adds a predicate to every query, so index `tenant_id`; the owner role bypasses RLS unless `FORCE ROW LEVEL SECURITY`; and policies are easy to get subtly wrong. Test them: a query as tenant A must return zero rows of tenant B.

## Column-level and view-based restrictions

Sometimes a role needs a table but not a column — support staff need orders without the card token.

```sql
GRANT SELECT (id, customer_id, total, status) ON orders TO support_role;
```

Column grants are awkward to maintain. A view is often clearer:

```sql
CREATE VIEW orders_support AS
  SELECT id, customer_id, total, status FROM orders;
GRANT SELECT ON orders_support TO support_role;
```

Views also document what the role is for, which is worth more than the technical mechanism.

## The application-level checks that must still exist

RLS and grants are a second line, not a replacement for authorisation in the application. Two reasons.

**Not every request has a database role per user.** A single service role with RLS is the pattern above; a single service role without RLS cannot enforce per-user rules.

**Business rules are not expressible as grants.** "A manager can approve an expense under £5,000 in their own department" is application logic.

The correct layering: the application authorises the action, and the database enforces that the application cannot exceed its role. Both, not either.

## Auditing

Who changed this row, and when?

Three levels.

**Application audit table**: an `audit_log` written in the same transaction as the change. Captures the business actor, which the database cannot know.

**Trigger-based history**: a trigger writes the old and new row to a history table. Reliable, and it catches writes from scripts and psql.

```sql
CREATE TABLE orders_history (LIKE orders, changed_at timestamptz, changed_by text);

CREATE OR REPLACE FUNCTION log_order_change() RETURNS trigger AS $$
BEGIN
  INSERT INTO orders_history SELECT NEW.*, now(), current_user;
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER orders_audit AFTER INSERT OR UPDATE ON orders
FOR EACH ROW EXECUTE FUNCTION log_order_change();
```

**Database logging**: `log_statement = 'all'` on a sensitive database, shipped off-box. Expensive and blunt, but the only record that survives application compromise.

For regulated data, the question is not "do we have logs" but "can we answer who accessed this customer's record last month". Design for that question.

## Credentials

**Never in code**, never in an image, never in a repository. Environment variables are the minimum; a secrets manager is better.

**Rotate on a schedule** and after any suspected exposure. Rotation must be possible without downtime, which means the application reads the credential at startup or on refresh, and two credentials can be valid briefly.

**One credential per service.** Shared credentials make revocation a coordinated outage.

**TLS everywhere**, including inside the VPC, because a compromised network segment is how credentials are captured.

## The audit an FDE will face

A client's security review will ask, in roughly this order:

1. Who has access to production data, and is it individual?
2. Is the application role least-privilege?
3. Are credentials rotated?
4. Is access logged, and retained for how long?
5. Can you prove a former employee has no access?
6. Is data encrypted at rest and in transit?
7. Are backups protected to the same standard?

Seven questions, each answerable in a paragraph if the design is right, and each a project if it is not. Building the answer in advance is cheaper than the remediation after the review.

:::practice "Lock one database down"
1. Create separate roles for migration and application; verify the app cannot DDL.
2. Set default privileges for new tables; create a table and check access.
3. Enable RLS on a tenant table and test that tenant A cannot see tenant B.
4. Verify `SET LOCAL` does not leak across pooled connections.
5. Create a support view that excludes sensitive columns.
6. Write the seven answers for a security review.
:::

:::resources
WATCH | Who can see what — lecture (search: databases sql) | https://www.youtube.com/results?search_query=databases+sql+who+can+see | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Application, migration and human roles are separate, and the app cannot alter the schema.
- Tenant isolation is enforced in the database as well as the application.
- Every credential is per service, rotated, and never in code.
:::
