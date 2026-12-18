# Over-the-air updates and their limits

> Over-the-air updates are the closest thing mobile has to a deploy. They are also the fastest way to brick an app at scale, because the code you push is code you cannot recall.

## What goes over the air

EAS Update ships JavaScript and assets, not native code. That means:

- **Can go over the air**: screens, business logic, copy, styles, data access, bug fixes in JavaScript.
- **Cannot go over the air**: a new native module, a permission addition, an SDK upgrade, a change to `app.json` that touches native configuration, a new native library.

The boundary is the runtime version. When the native interface changes, the runtime version changes, and the old binary stops accepting new updates. Get that wrong in one direction and updates stop silently; get it wrong in the other and the app crashes on launch.

## The update model

1. You publish an update to a channel (`production`, `preview`).
2. Installed apps check for an update on launch and in the background.
3. A compatible update downloads and applies on the next launch, or immediately with a reload.
4. The app runs the new bundle.

Rules for a safe rollout:

- **Test on a real device** from the previous build before promoting.
- **Promote gradually** when the tooling supports it; otherwise publish to an internal channel first and test that artefact.
- **Keep the previous bundle** so a rollback is possible.
- **Never publish on a Friday afternoon** without someone available for an hour.

## Rollback is not a revert

The instinct is to publish the old code again. That works only if you kept the exact artefact and the database did not migrate. Otherwise:

- A migration that ran cannot be undone by code.
- Users on the bad bundle may already have written data in a new shape.
- A rollback to a bundle that does not know the new shape crashes on read.

So design updates to be backwards compatible with the previous bundle for at least one release, and keep migrations additive. "Add a column, do not rename it" is a rule that makes rollback possible.

EAS Update supports republishing a previous bundle to a channel, which is faster and cleaner than rebuilding. Use it, and label the rollback in the release notes.

## What forces an update

Some fixes cannot wait for the store. The tools:

- **Version gate** (Chapter 21): block or warn by version.
- **Kill switch**: disable a feature server-side.
- **Update on next launch**: prompt, and if the fix is critical, block until the update applies.
- **Remote config**: change a threshold, an endpoint, or a copy string without any release.

The combination matters. A crash in a screen can be killed remotely by hiding the entry point while you ship the fix. A broken endpoint can be redirected. Neither requires a human to reinstall.

## Size and delivery

Updates are downloaded; treat the size as a product constraint:

- Deltas are downloaded when possible, but the first update after install is full.
- A 20 MB update on a metered connection is a cost to the user.
- Cache the downloaded bundle; do not re-download on every launch.
- Do not check for updates on every foreground event; once per launch and on a schedule is enough.

## Compliance and store rules

Both stores permit over-the-air JavaScript updates within limits, and both have rules that a client's legal team will ask about:

- The update must not change the app's primary purpose.
- It must not bypass review for new functionality in a way the guidelines prohibit.
- It must be delivered by your own update mechanism, not by downloading and executing arbitrary code from a third party.
- Privacy declarations must still be accurate after the update.

If the client asks "can we ship a whole new feature over the air?", the honest answer is: within the runtime, and within the guidelines, with review risks. Say that plainly rather than discovering it in a rejection.

## Security of the update channel

An update channel is a code delivery mechanism. Protect it:

- Only CI, using a scoped token, publishes to production.
- No developer laptop holds the production publish token.
- Updates are signed or verified by the platform's mechanism; do not disable checks.
- Access to the Expo project is limited and audited.
- A rollback requires the same access as a publish.

A compromised publishing token is a supply-chain incident: an attacker can send code to every install. Treat the token like a signing key.

## When not to use it

- Do not use OTA to avoid testing. The update reaches users faster than a store build and breaks them just as fast.
- Do not use OTA for database migrations you have not tested on old data.
- Do not use OTA to hide a native bug; fix the native code and ship a build.

The mature pattern: native changes monthly with the train, JavaScript fixes weekly or on demand, feature behaviour changed by config. Each layer has its own risk and its own speed.

:::practice "Rehearse an update and a rollback"
1. Publish a trivial copy change to an internal channel and apply it on a device.
2. Confirm the runtime version blocks an update when it does not match.
3. Republish the previous bundle and confirm the app returns to it.
4. Add a kill switch that hides one screen remotely, and test it offline.
5. Write the rule for what can and cannot go over the air in your project.
:::

:::resources
WATCH | Over-the-air updates — runtime versions, rollback, and limits (search: expo eas update runtime version rollback tutorial) | https://www.youtube.com/results?search_query=expo+eas+update+runtime+version+rollback+tutorial | explain what cannot go OTA
READ | Expo documentation, "EAS Update" and "Runtime versions" | — | check your channel setup
:::

:::checklist
- The OTA boundary is understood and the runtime version is bumped with native changes.
- Updates are tested on a real device before promotion.
- A rollback path exists and has been rehearsed.
- Migrations are additive so the previous bundle still works.
- Publishing access is limited to CI with a scoped token.
