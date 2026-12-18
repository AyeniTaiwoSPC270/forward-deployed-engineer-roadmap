# Testing the state matrix on real devices

> A mobile app has more states than a web app, and most of them are invisible in a simulator. The test plan is a matrix: platform, network, lifecycle, permission, and data volume.

## The dimensions that matter

Five axes produce the states that break:

1. **Platform**: iOS and Android, plus one old version of each that the client still supports.
2. **Network**: online fast, online slow (3G), offline, flapping, captive portal.
3. **Lifecycle**: cold start, warm start, background, killed mid-task, updated while installed.
4. **Permission**: granted, denied, revoked while running, limited (photos, approximate location).
5. **Data**: empty, one page, ten pages, a large photo set, a long offline period.

You cannot test the full cross product. You test the combinations that are plausible for the product, and you automate the ones that are cheap.

## The test pyramid for mobile

- **Unit tests**: pure logic — parsers, version comparison, deep-link matching, conflict policy. Fast, run on every commit.
- **Component tests**: rendering and interaction with React Native Testing Library. Cover empty, error, and pending states.
- **Integration tests on a device**: the sync loop, the outbox, database migrations, secure storage. Run in CI on a device farm or a local device.
- **Manual exploratory passes**: gestures, keyboard, permissions, real network conditions. Not automatable, and not optional.

The labs in this course are shaped like the unit layer: pure functions with hidden tests. That is deliberate — the logic that fails in the field is usually pure and testable, and writing it that way makes the device testing about integration, not arithmetic.

## Testing the outbox and sync

The most valuable automated tests in a mobile project are around sync. Build a fake server that can be told to fail:

- Fail the response after committing (duplicate risk).
- Return 409 with a changed record.
- Return an invalid cursor and demand a full resync.
- Delay past the client timeout.
- Return tombstones for records the client has.

Then assert the local database after each run: row counts, versions, cursor, outbox states. These tests catch the bugs that generate support calls, and they run in seconds.

## Migrations need old data

A migration tested on an empty database proves nothing. Keep fixture databases from previous releases, in the repository, with realistic rows. Run every migration against each fixture and assert the schema and a few sample values.

If you have already shipped, add a step to the release checklist: restore a real (anonymised) database from the previous version and run the update.

## Device testing is not optional

Simulators lie about:

- Performance, by a factor of two to five.
- Memory pressure.
- Camera and Bluetooth.
- Push delivery (simulators often cannot receive real push).
- Keyboard behaviour and safe areas.
- Background execution and OEM killers.

Keep at least three physical devices: a recent iPhone, a recent Android flagship, and a cheap Android phone. The cheap one finds the bugs the client will report.

## The regression script

Write a script a non-engineer can follow, and run it before each release. Fifteen minutes, twenty steps:

1. Cold launch, offline, from a fresh install: what appears?
2. Sign in, open the primary screen, confirm the data is correct.
3. Press the home button mid-form, reopen: is the draft intact?
4. Airplane mode, complete one write, reconnect: does it send once?
5. Kill the app during sync, reopen: no duplicates, no loss.
6. Deny the camera: can the task still be completed?
7. Tap a notification from a cold start: correct screen?
8. Rotate the device on the main screen: layout intact?
9. Enable large text at 200%: still usable?
10. Update the app over the previous version: data intact?

That script catches most release blockers in a quarter of an hour.

## Accessibility and the state matrix

The states multiply for assistive technology too: a pending row, a failed sync, a stale banner. Each needs a sensible announcement.

- Run a screen reader through the primary flow once per release.
- Check that dynamic updates are announced, not silent.
- Test large text, bold text, and reduce motion settings.
- Check contrast in the pending and error states, which are often the least designed.

## Automating the build-level checks

Some checks belong in CI, not in a person's memory:

- TypeScript and lint.
- Unit and component tests.
- A bundle-size check with a budget.
- `expo-doctor`, to catch version drift.
- A build of the preview profile on every pull request that touches native configuration.
- A device smoke test on a cloud device farm, if the budget allows.

The rule: if a check has failed twice for the same reason, automate it.

:::practice "Build the matrix"
1. Write the five axes for your app and mark the combinations you must test.
2. Build a fake server that can fail after commit and return a conflict.
3. Write three sync tests that assert the database, not the UI.
4. Restore a previous-version database fixture and run your migration.
5. Write the twenty-step regression script and time it.
:::

:::resources
WATCH | Testing the state matrix — sync tests, migrations, and real devices (search: react native testing offline sync sqlite migrations) | https://www.youtube.com/results?search_query=react+native+testing+offline+sync+sqlite+migrations | write the five axes
READ | React Native Testing Library documentation, "Getting started" | — | test one empty state
:::

:::checklist
- The five test axes are written, with the combinations that matter chosen.
- Sync and the outbox have automated tests against a fake server that fails.
- Migrations are tested on real data from the previous version.
- Three physical devices are used, including a cheap Android phone.
- A twenty-step regression script exists and is run before every release.
