# Versioning and evolution

> An API is a promise with a clock on it. Versioning is how you keep the promise while the system underneath changes.

## Why APIs must change

- The product adds a field, a state, or a flow.
- A model was wrong and must be corrected.
- A dependency changes and its shape leaks.
- Performance work changes how data is fetched.

You cannot freeze an API and also improve the product. So the job is to change without breaking callers you cannot see.

## Additive first

Most changes can be additive:

- A new optional field in a response: safe.
- A new optional field in a request: safe.
- A new endpoint: safe.
- A new enum value: **not** safe for exhaustive clients, which is why clients must be told to handle unknown values.
- A new required field: breaking.
- A changed type: breaking.
- A changed default: usually breaking.

A written rule ("clients must ignore unknown fields and tolerate unknown enum values") turns half of the breaking changes into safe ones. Put it in the contract, and test it.

## Mechanisms

**URL versioning** (`/v1/`): visible, easy to route and to log. Coarse; a whole version changes for one field.

**Header versioning**: keeps URLs clean, harder to debug with a browser, and often mismatched with caching.

**Media type versioning**: precise, verbose, rarely worth the complexity.

**Additive only, no version**: works for internal APIs with coordinated deploys; fails the moment there is a mobile client or a partner.

For client work with a mobile app or a third party, URL versioning plus an additive rule is usually the right combination.

## The deprecation policy

- Announce at least 6 months ahead for external, 1 month for internal.
- Return `Deprecation` and `Sunset` headers on the old version.
- Provide a migration guide with code examples.
- Measure usage per client and version.
- Contact heavy users directly.
- Remove only when usage is zero or the date passes.

A policy without measurement is a hope. Instrument which client and which version calls each endpoint.

## Migrating clients

For a mobile app, the store's slow update tail means old versions live for months:

- Keep the old endpoint working while the old app is in use.
- Use a version gate to force updates for security fixes.
- Test the new app against the old server, and the old app against the new server, during the transition.

That second test catches most compatibility bugs and almost nobody runs it.

## Evolving data, not just the API

The database also evolves, and the same additive rule applies:

1. Add the new column, nullable.
2. Write to both old and new.
3. Backfill.
4. Read from the new.
5. Stop writing to the old.
6. Drop the old column, in a later release.

Never rename in one step. Never drop in the release that stops using it. The gap between steps is what makes rollback possible.

## Schema registries and compatibility modes

If you use a message broker with schemas, choose a compatibility mode deliberately:

- **Backward**: new consumers can read old data. The usual choice.
- **Forward**: old consumers can read new data. Needed for rolling deploys.
- **Full**: both. The safest and the most restrictive.

Document it, and make the CI check it. A schema change that violates the mode should fail the build, not production.

## Contracts for events

Events need more discipline than requests, because they are replayed:

- Include a version in every event.
- Never change the meaning of a field; add a new one.
- Keep consumers tolerant of unknown fields.
- Keep the previous version working for at least the longest consumer deploy.
- Store events immutably; a corrected event is a new event with a reason.

An event that changes shape retroactively rewrites history and breaks every replay.

## When you must break

- Security: a field leaks data, a token is unsafe.
- Correctness: the model produces wrong results.
- A dependency forces it.

Then:

- Announce early and specifically.
- Offer a compatibility shim that translates the old shape.
- Run a support window with an engineer.
- Track migration per client.
- Remove the shim on a published date.

Clients forgive a planned break with support. They do not forgive a surprise.

## The changelog

- One entry per change, dated, with the version affected.
- Marked additive or breaking.
- Linked to the docs.
- With a migration note for breaking changes.

A changelog that is written for engineers and read by clients is a trust artefact, not paperwork.

## Testing evolution

- Contract tests run against the previous version's fixtures.
- A shadow run: send production traffic to the new version, compare responses.
- A canary: a small percentage on the new version, with error and latency comparison.
- A rollback test: switch back, confirm nothing breaks.

Evolution without comparison is guessing.

:::practice "Version one endpoint"
1. Add a version prefix and one additive field.
2. Add `Deprecation` and `Sunset` headers to an old path.
3. Write the compatibility rule for clients in the contract.
4. Run the old client against the new server and fix what breaks.
5. Write the changelog entry with a migration note.
:::

:::resources
WATCH | API versioning and evolution — additive change and deprecation (search: api versioning strategy deprecation backward compatibility) | https://www.youtube.com/results?search_query=api+versioning+strategy+deprecation+backward+compatibility | list three breaking changes
READ | your own changelog | — | add the last three changes
:::

:::checklist
- The additive rule is written and enforced by tests.
- A versioning mechanism is chosen and applied consistently.
- Deprecation has dates, headers, a guide, and usage measurement.
- Database changes follow the additive sequence, with rollback possible.
- Old clients are tested against the new server during transitions.
