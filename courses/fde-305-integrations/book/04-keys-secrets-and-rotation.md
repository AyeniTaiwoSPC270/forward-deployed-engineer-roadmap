# Keys, secrets, and rotation

> Every integration is held together by credentials. The difference between a professional integration and a liability is whether those credentials can be rotated in an afternoon without telling anyone.

## Inventory first

You cannot rotate what you cannot list. Maintain a secret inventory:

| Secret | Owner | Used by | Environment | Rotates | Last rotated |
|---|---|---|---|---|---|
| Stripe secret key | finance | billing service | prod | 12 months | 2027-03-02 |
| Salesforce client secret | integration | sync worker | prod | 6 months | 2027-06-14 |
| Webhook signing key | platform | webhook receiver | prod | on compromise | 2027-01-20 |
| APNs key | mobile | notification service | prod | 12 months | 2026-11-09 |

The "last rotated" column is the one that turns into an incident when it is older than anyone expected.

## Where secrets live

Three acceptable places, and one unacceptable one.

- **A secret manager** (cloud provider's manager, Vault, 1Password Secrets Automation). The right default. Access is per-role, audited, and rotatable.
- **Environment variables injected at deploy**, from the manager. Fine for containers, as long as they are not baked into an image or a build artefact.
- **An encrypted file in the repository**, for local development only, with the key held separately. Acceptable with discipline; risky at scale.

The unacceptable one is a plaintext file in the repository, a `.env` committed by accident, a secret in a CI log, or a key in a mobile binary. Grep for these before every release; a scanner in CI is better.

## Per-integration, per-environment keys

Never share a key across purposes or environments:

- One key per integration, so a leak has a small blast radius.
- Separate keys for staging and production, so a test cannot touch real money or real customers.
- Separate keys per tenant where the vendor supports it.
- Named keys where possible ("billing-prod-2027-03") so a log line identifies the key without exposing it.

The cost is operational, and it is repaid the first time you need to revoke one integration without breaking the others.

## Rotation without downtime

Rotation is a two-key dance, and it must be rehearsed:

1. Create the new credential alongside the old.
2. Deploy code or config that can use either, preferring the new.
3. Verify the new credential works, on a real request.
4. Retire the old credential, and watch for failures.
5. Record the rotation in the inventory.

If the vendor supports overlapping validity, this is a five-minute change. If it does not, you need a maintenance window and a rollback plan, and you should know that before the day you need it.

Build the ability to select between two credentials into the integration from the start: a key id in configuration, a "current" and "previous" entry. That small design decision makes rotation routine.

## Rotation on compromise

When a secret leaks, speed matters more than elegance:

1. **Revoke first**, then investigate. A brief outage is better than continued exposure.
2. Rotate every credential that could have been exposed, including ones in the same file or environment.
3. Check logs for use of the old credential from unexpected sources.
4. Notify per the contract; client data incidents usually have a notification clock.
5. Write a short post-incident note.

The temptation is to investigate first. Do not. Revocation is reversible; data exfiltration is not.

## Signing keys and webhooks

Webhook signing keys deserve their own note because they are rotated rarely and used constantly:

- Keep two valid signing keys during rotation, and sign with one.
- The receiver accepts both while rotation is in progress.
- Rotate on a schedule even without suspicion, to prove the process works.
- Never log the key or the raw signature of a valid request.

(Lab 1 builds the verification side; Chapter 8 covers it in depth.)

## Secrets in build systems and mobile apps

- CI: secrets injected at runtime, masked in logs, unavailable to pull requests from forks.
- Mobile: assume the binary is public. A key in an app must be restricted by domain, bundle id, or referrer, and must grant only what is safe to expose.
- Frontend web: same as mobile; anything shipped to the browser is public.

The rule from the mobile book applies here: if this string were published tomorrow, what could an attacker do? Only keys whose answer is "nothing much" belong in a client.

## Auditing access

Log every access to a secret, not every use of it:

- Who read the secret, when, from where.
- Which deployment or job used it.
- Any failed access.

Alert on reads outside deployment windows. An unusual read is often the first sign of a compromised account, and it is invisible without an audit trail.

## The developer's local setup

Local development is where secrets leak most often:

- A `.env.example` with names and fake values, committed.
- A real `.env` in `.gitignore`, created by a script that pulls from the manager.
- Pre-commit hooks that block files matching secret patterns.
- A short onboarding doc: how to get development credentials, and what they cannot do.

Development credentials should be narrow, separate, and revocable, so that a laptop theft is not a production incident.

:::practice "Rotate one key"
1. Build the inventory table for your integration, with real dates.
2. Add support for a current and previous credential, selectable by config.
3. Create a second credential, switch traffic, and verify with a real request.
4. Retire the first credential and confirm nothing breaks.
5. Add a secret scan for committed `.env` files and tokens to CI.
:::

:::resources
WATCH | Secrets and rotation — inventory, rotation, and compromise response (search: secret management rotation best practices api keys) | https://www.youtube.com/results?search_query=secret+management+rotation+best+practices+api+keys | list the four inventory columns
READ | OWASP Secrets Management Cheat Sheet | — | add a rotation date to every key
:::

:::checklist
- Every secret is in an inventory with an owner and a rotation date.
- Secrets live in a manager, injected at deploy, never in the repository.
- Keys are per integration, per environment, and per tenant where possible.
- Rotation uses two valid credentials and is rehearsed.
- Compromise response starts with revocation, and access to secrets is audited.
