# Versioning and schema drift

> Every API you depend on will change without asking. Versioning is how you make that change a scheduled task instead of an outage.

## The two directions of versioning

You version in both directions, and both need a policy:

- **Inbound**: your API is called by the client, by other systems, by a partner. You must not break them.
- **Outbound**: you call vendors whose APIs change on their schedule. You must not break when they do.

Most teams write the first policy and forget the second, then discover it during a vendor's deprecation window with three weeks' notice.

## Breaking versus non-breaking

A change is breaking if an existing correct client can fail or behave differently:

**Breaking**: removing a field; renaming; changing a type (`string` to `number`); making an optional field required; changing validation to reject previously accepted input; changing the meaning of an enum value; changing pagination defaults; changing error codes.

**Non-breaking**: adding an optional field; adding a new endpoint; adding an enum value (only if clients tolerate unknown values, which they often do not); relaxing validation; adding a response header.

The enum case is the trap. Adding `status: "on_hold"` is technically additive and practically breaking for a client with an exhaustive `switch`.

## Strategy for inbound APIs

- **URL versioning** (`/v1/`): simple, visible, and coarse. Most common for public APIs.
- **Header versioning** (`Accept: application/vnd.api+json; version=2`): cleaner URLs, harder to test with a browser.
- **Additive only**: never break within a version; deprecate with a timeline.

Regardless of the mechanism, the important parts are the deprecation policy and the sunset signal:

```http
Deprecation: Sat, 01 Mar 2028 00:00:00 GMT
Sunset: Sat, 01 Jun 2028 00:00:00 GMT
Link: <https://docs.example.com/v2>; rel="successor-version"
```

Plus: a changelog, an email to registered integrators, and a usage report showing which clients still call the old endpoints. You cannot deprecate what you cannot measure.

## Strategy for outbound APIs

You control less, so you need more defence:

1. **Pin the version in the request.** If the vendor offers a version header, send it explicitly. Do not rely on "latest".
2. **Record the version you expect**, in config, so an upgrade is a deliberate change.
3. **Run contract tests** against recorded fixtures on every build; a changed field fails the build before deployment.
4. **Tolerate additive changes**: ignore unknown fields, never fail on an extra key.
5. **Fail visibly on removed fields**: a null required field is an alert, not a silent default.
6. **Watch the vendor's changelog** and assign an owner.

A useful pattern: a weekly job fetches the vendor's OpenAPI document and diffs it against the stored copy, raising a ticket on a breaking difference.

## Schema drift in webhooks and events

Event payloads drift more than REST responses because there is no request you can pin. Defend with:

- A `version` field in every event you send, and a documented compatibility promise.
- A handler that switches on version and keeps the previous version working for a stated window.
- Contract tests with recorded events per version.
- A dead-letter path for events the handler cannot parse, with an alert.

Never assume the event shape. Validate it, and reject with a clear error rather than a stack trace.

## Storing data across schema changes

Your own database also drifts. Two habits keep it manageable:

- **Additive migrations**: add columns, backfill, switch reads, then remove in a later release. Never rename in one step.
- **Dual write during a transition**: write both the old and the new field until all readers use the new one.

This is what lets you roll back a release without a data incident, and it is the same rule that makes over-the-air updates safe in the mobile book.

## Deprecation as a project

Deprecating a version is work with a schedule:

1. Announce, with the sunset date and the migration guide.
2. Instrument usage by client and key, not just in aggregate.
3. Contact the heavy users directly, with the specific calls they make.
4. Set a soft deadline (warnings in responses) then a hard one.
5. Keep the old version running until usage is zero or the date passes, then remove it.
6. Publish a post-mortem of the migration: what broke, who was late, what to do differently.

The last step is the one that makes the next deprecation cheaper.

## When you must break

Sometimes a break is unavoidable: a security issue, a fundamentally wrong model, a vendor forcing a change.

Then:

- Announce early, with a migration path and code examples.
- Provide a compatibility shim where possible, translating the old shape for a window.
- Offer a support window with an engineer, not just documentation.
- Track migration progress per client and escalate.

Clients accept a planned break with support; they do not accept a surprise.

:::practice "Version one thing"
1. Add a version to one of your event types, and handle two versions in the consumer.
2. Write the breaking versus non-breaking list for your own API.
3. Add a contract test that fails when a recorded fixture changes shape.
4. Add a diff job against the vendor's OpenAPI document.
5. Write a deprecation notice with dates and a migration example.
:::

:::resources
WATCH | Versioning and schema drift — contracts, deprecation, and tolerance (search: api versioning deprecation strategy breaking changes) | https://www.youtube.com/results?search_query=api+versioning+deprecation+strategy+breaking+changes | list three breaking changes
READ | your vendor's changelog, once, in full | — | assign an owner for it
:::

:::checklist
- Inbound changes are additive within a version, with a stated deprecation policy.
- Outbound calls pin a version and record the expected one.
- Contract tests run on every build and fail on a shape change.
- Events carry a version, and consumers handle at least two.
- Deprecation is a scheduled project with usage measured per client.
