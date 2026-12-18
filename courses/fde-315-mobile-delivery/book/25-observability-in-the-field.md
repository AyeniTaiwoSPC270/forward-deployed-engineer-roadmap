# Observability in the field

> A phone you cannot reach is a black box. Telemetry is how you find out that sync has been failing for 12% of users since Tuesday.

## The questions you must be able to answer

- Is the app crashing, and on which screens, versions, and devices?
- Is sync succeeding? How long does it take? How many items fail?
- Which permission is being denied, at what rate?
- How long does startup take in the field, not in your office?
- Which API calls are failing, with what status, for how many users?
- Can support find one user's specific problem in under a minute?

If any of these has no answer, the app is not observable, and every incident becomes a guessing game.

## Crashes and errors

Use a crash reporter (Sentry, Bugsnag, Crashlytics) and configure it deliberately:

- Source maps uploaded at build time so stack traces are readable.
- Release and version tags on every event.
- Device model, OS version, free memory, and app state attached.
- Breadcrumbs for navigation and network, with personal data scrubbed.
- A sampling rate for performance; 100% for errors in early releases.

Test the integration: throw a deliberate error in a preview build and confirm it arrives with a readable stack.

## Sync telemetry

This is the part most teams skip, and it is where mobile products actually fail:

- Sync pass started, finished, duration, items pushed and pulled.
- Outbox depth at launch, at end, and the oldest pending item's age.
- Failed items by error class: 4xx, 5xx, timeout, conflict.
- Full resyncs, by reason.
- Conflict counts per entity.

One graph — "oldest pending item age, p95" — tells you more about product health than any engagement metric. If it climbs, users are working offline and their work is not reaching the server.

## Events you should not send

Telemetry is a privacy surface. Do not send:

- Free-text from forms, or notes from inspections.
- Names, addresses, phone numbers, or photos.
- Tokens, headers, or request bodies.
- Precise location, unless the product needs it and the policy says so.

Use ids and counts. "Inspection saved, 3 photos" is useful; the inspection's notes are not.

## Support without remote access

You cannot attach a debugger to a user's phone. Give support a way to get the truth:

- A diagnostics screen: app version, device, last sync, outbox count, cache size, permission states, recent log rows.
- A "send diagnostics" button that builds a JSON file and shares it, with the user's consent.
- An in-app log ring buffer, capped at a few hundred rows, with no personal data.
- A support id (a short hash of the account and install) that appears in every report.

That combination turns "it doesn't work" into "the outbox has 3 items stuck since 09:41 because the API returned 422".

## Dashboards and alerts

Keep it small and honest:

- Crash-free sessions by version.
- ANR rate on Android.
- API error rate by endpoint.
- Sync success rate and oldest pending age.
- Startup p95 by device class.

Alert on thresholds that mean a person must act: crash-free below 99.5% after a release, sync failures above 2%, a new error class appearing. Do not alert on everything; an alert nobody reads is worse than none.

## Release comparison

Every release should be measured against the previous one:

- Crashes, ANRs, startup, sync, and API errors, for the first week.
- Segment by version so a regression is visible even when totals look flat.
- Record the numbers in the release retrospective.

This is how a team learns which changes cost quality, and it is the only way to catch a slow regression that never produces a single dramatic incident.

## Log volume and cost

Mobile telemetry is metered and can cost real money at scale. Control it:

- Sample performance traces; keep all errors.
- Drop debug logs in production.
- Batch events and send on Wi-Fi when possible.
- Cap the local buffer so a stuck upload does not grow without bound.
- Review vendor pricing before the client's user count grows tenfold.

:::practice "Instrument sync"
1. Add events for sync start, finish, duration, and items.
2. Add a metric for the oldest pending outbox item.
3. Build a diagnostics screen with version, sync state, and outbox counts.
4. Add a "send diagnostics" export with consent.
5. Trigger a deliberate crash in a preview build and confirm the stack trace is readable.
:::

:::resources
WATCH | Observability — crashes, sync metrics, and diagnostics screens (search: react native sentry crash reporting performance monitoring) | https://www.youtube.com/results?search_query=react+native+sentry+crash+reporting+performance+monitoring | list three sync metrics
READ | Sentry documentation, "React Native" | — | upload source maps
:::

:::checklist
- Crashes are reported with readable stack traces and version tags.
- Sync has metrics: duration, failures, and the age of the oldest pending item.
- No personal or free-text data leaves the device in telemetry.
- A diagnostics screen and export exist for support.
- Every release is compared to the previous one for a week.
