# The release train

> A release is a process with a schedule, not an event that happens when someone is brave enough. The client needs to know when fixes arrive, and so do you.

## Why a train

Mobile releases have long lead times: build, review, staged rollout, and a slow tail of users who never update. A release train makes that predictable:

- A fixed cadence: every two weeks, or monthly for a stable product.
- A cut-off: features merged by Monday, release candidate built Tuesday.
- A test window before submission.
- A staged rollout with a defined observation period.
- A named release manager for each train.

Predictability is the product. The client plans training and communications around it.

## The timeline for one train

A two-week cycle that works for a client app:

| Day | Activity |
|---|---|
| Mon (week 1) | Branch cut, version bumped, release notes drafted |
| Tue | Preview build to QA and the client |
| Wed–Thu | Regression on real devices, fix blocking bugs only |
| Fri | Release candidate, internal sign-off |
| Mon (week 2) | Submit to both stores |
| Tue–Thu | Review, respond to questions |
| Thu | Release to 10% of users |
| Fri | 50%, then 100% if metrics are clean |
| Following week | Monitor, hotfix only if needed |

Two weeks is not a rule; the rule is that the cycle is written down and repeated.

## What ships in a release

- The version and build number.
- A changelog written for users, not for engineers.
- A list of migrations that run on first launch, with the expected duration.
- Any server-side dependency: new endpoints, feature flags, minimum versions.
- A rollback plan, which for mobile means a version gate, not a revert.

That last point is the difference between web and mobile. You cannot roll back an installed app. You can gate it.

## Version gates

A version gate is a server-driven minimum version check:

```json
GET /v1/app-config
{ "min_supported": "1.4.0", "latest": "1.6.2",
  "message": "Please update to continue.",
  "force": false, "store_url": "https://..." }
```

Design it carefully:

- **Soft gate**: a dismissible banner, for features that changed.
- **Hard gate**: a blocking screen with an update button, for a security fix or a broken API.
- **Never gate to a version that does not exist** in the store yet; deploy the gate after the release is live.
- **Cache the response**, and keep the last known value so an offline user is not locked out by a network failure.
- **Test the gate** by raising the minimum to the current version.

A hard gate is the only real rollback for a bad client release. Without it, the client waits for users to update, which takes weeks.

## Staged rollout

Both stores support a gradual release, and it is the most valuable safety mechanism available:

- Release to 10%, watch crash-free sessions, API errors, and support contacts for 24 hours.
- Increase to 50%, then 100%.
- Halt on a threshold you defined in advance: for example, crash-free sessions below 99.5%, or a spike in failed syncs.
- On iOS, a phased release pauses automatically for 30 days if you do not act; you must resume it.

Write the halt thresholds down before the release. Deciding in the moment, with a client asking questions, produces bad decisions.

## Feature flags

Flags decouple deploy from release, which is essential when the fix cycle is two weeks:

- Ship code dark, enable per account or per percentage.
- Kill a feature in seconds without a store build.
- Keep flags few and short-lived; a flag that lives for a year is architecture debt.
- Never leave a flag that requires a specific client version to be safe.

The combination of a version gate and a feature flag covers almost every emergency. Test both before you need them.

## Hotfixes

A hotfix is an exception, with tighter rules:

- Branch from the released tag, not from main.
- Fix exactly one thing; do not slip in a refactor.
- Build the same version with a higher build number, or a patch version.
- Skip the full regression, run a focused one on the affected area plus startup.
- Submit with an expedited review request if the store supports it (and it is justified).
- Tell the client what changed and when to expect it.

If hotfixes happen more than once a month, the train is too slow or the testing is too thin.

## Release notes and the client

The release notes are for two audiences: users who see them in the store, and the client's support team who answer questions.

- One line per user-visible change, in plain language.
- A short "what to know" for support: new screens, changed behaviour, known issues.
- The version number and date.
- Not a list of commits.

The support team is the client's frontline; give them the information before the release goes live.

## After the release

The release is not over at 100%:

- Watch crash-free sessions, ANR rate on Android, API error rates, and sync failures for a week.
- Compare to the previous version; a small regression is still a regression.
- Collect the startup and memory numbers from the field.
- Write a two-paragraph retrospective: what went well, what to change next train.

That retrospective is what turns a release process into a reliable one.

:::practice "Plan one train"
1. Write the two-week table for your app, with real dates.
2. Add a version gate endpoint and a hard gate screen.
3. Define three halt thresholds for the staged rollout.
4. Write the release notes for the next release in user language.
5. Rehearse the gate by raising the minimum version on a preview build.
:::

:::resources
WATCH | The release train — cadence, staging, and version gates (search: mobile app release process staged rollout version gate) | https://www.youtube.com/results?search_query=mobile+app+release+process+staged+rollout+version+gate | write the halt thresholds
READ | Expo documentation, "EAS Submit" | — | check your store metadata
:::

:::checklist
- A fixed cadence with a cut-off and a named release manager exists.
- The changelog is written for users and for the client's support team.
- A version gate can stop or block an old client version.
- Staged rollout has pre-agreed halt thresholds.
- Every release ends with a short retrospective.
