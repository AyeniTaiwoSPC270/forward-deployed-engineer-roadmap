# Handover: accounts, artefacts, and drills

> A mobile app is not handed over as a repository. It is handed over as a set of accounts, keys, builds, and processes that someone else can operate without you.

## What the client must own

Mobile delivery has more ownership surface than web, and each item is a way to be locked out later:

| Item | Why it matters |
|---|---|
| Apple Developer account | you cannot ship or update without it |
| Google Play developer account | same, plus app signing |
| App Store Connect API key | automated submission |
| Android upload keystore + Play App Signing | install base continuity |
| Expo account and project | builds and OTA updates |
| Bundle identifiers | identity, chosen once |
| Push credentials (APNs key, FCM project) | notifications stop if lost |
| Domain and associated-domain files | universal links |
| Crash and analytics projects | history and alerts |
| Backend environments and secrets | the app is useless without them |

The rule: **the client's organisation owns every account**, with at least two named administrators inside the client, not one person and not your agency's shared login. You get an engineer role, and you lose it at the end.

Many of these cannot be transferred later without cost: an app published under your account cannot move to the client's without a transfer, and a lost upload key cannot be recovered. Decide ownership before the first build.

## The handover pack

Write these documents, and keep them short enough to be read:

1. **Access sheet**: every account, who administers it, where the recovery email goes, and the second administrator.
2. **Build guide**: prerequisites, the exact commands, the profiles, and how to produce a store build.
3. **Release runbook**: the train, the gates, the rollout thresholds, and the rollback steps.
4. **Architecture note**: the stack, the data flow, the sync protocol, and the local schema.
5. **Operations guide**: how to change copy remotely, how to use the kill switch, how to read the dashboards.
6. **Known limits**: what does not work offline, what is not tested, what will break first.
7. **Support scripts**: the five most likely user problems and the first three checks for each.

Document six is the one engineers skip. It is also the one that keeps trust: a client who knows the limits does not feel deceived when one appears.

## Drills, not documents

A handover that has never been exercised is a hope. Run three drills with the client's team, each taking an hour:

- **Build drill**: they build a preview from a clean checkout on their machine, with you watching and not touching the keyboard.
- **Release drill**: they take a small change through the train: bump, build, submit to internal testing, promote.
- **Incident drill**: you simulate a bad release — raise the version gate, publish a rollback, and have them find the dashboards and confirm recovery.

Record each drill: who did it, how long it took, what blocked. Anything that blocked becomes a documentation fix and a second attempt.

## Secrets and credentials

- Rotate every credential you touched, at handover, so only the client's team holds current values.
- Remove your access from the client's systems, and confirm the client can still operate.
- Store secrets in a manager the client controls; not in a repository, not in a shared note.
- Delete local copies, including `.env` files and `eas.json` credentials, from your machines.

That last step is easy to skip and it is the difference between handover and a permanent back door.

## The repository

Make the repository usable by someone who was not there:

- README: what it is, how to run it, how to build it, who to contact.
- `docs/`: the architecture note, the sync protocol, the data model, the release guide.
- A populated `.env.example` with every variable and a comment.
- A `CHANGELOG.md` with the last six releases.
- A coding guide: conventions, folder rules, how to add a screen or an entity.
- Tests that run with one command, and a script that runs everything CI runs.

Then test it: ask someone who has not worked on the project to add a trivial screen by following the docs. The time they take is the quality of the handover.

## The transition period

Do not vanish on the last day. A short tail works better:

- Two weeks where you are available for questions, then one week where you respond to written questions once a day.
- The client's engineer leads; you review pull requests.
- A joint release where they run it and you watch.
- A final session walking through the dashboards and the incidents of the previous quarter.

A clean handover has an end date, stated at the start.

## What "done" means

The app is handed over when, without you:

- The client can build a release from a clean machine.
- The client can submit to both stores.
- The client can publish an OTA update and roll it back.
- The client can read the dashboards and recognise a regression.
- A new engineer can add a screen by following the docs.
- Every account and key is owned and administered by the client.
- The known limits are written down and accepted.

That list is the deliverable. The code is the easy part; the ability to operate it is what the client is paying for.

:::practice "Run the drills"
1. Write the seven documents as one-page files in `docs/`.
2. Fill the access sheet with real accounts and two administrators each.
3. Run the build drill with someone else at the keyboard and record the blockers.
4. Simulate a bad release: gate the version, roll back, confirm recovery.
5. Rotate your credentials and remove your access; confirm the client can still ship.
:::

:::resources
WATCH | Handover — accounts, artefacts, and drills (search: mobile app handover checklist accounts signing engineering) | https://www.youtube.com/results?search_query=mobile+app+handover+checklist+accounts+signing+engineering | list the accounts the client must own
READ | your own access sheet after the video | — | add the second administrator
:::

:::checklist
- The client owns every account and key, with two administrators each.
- The handover pack has seven short documents, including known limits.
- Three drills are run and recorded with the client's team.
- Credentials are rotated and your access is removed.
- A new engineer can ship by following the docs alone.
