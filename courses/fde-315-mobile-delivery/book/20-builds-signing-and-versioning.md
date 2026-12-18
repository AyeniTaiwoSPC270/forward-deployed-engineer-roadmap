# Builds, signing, and versioning

> A build you cannot reproduce is a build you cannot trust. Signing keys are the client's property, version numbers are a contract, and both must outlive your involvement.

## Three numbers that mean different things

Mobile versioning confuses people because there are three identifiers:

- **Marketing version** (`1.4.0`): what users see and what the store displays.
- **Build number** (`1.4.0 (37)`): increments for every upload, even for the same marketing version. iOS uses `CFBundleVersion`, Android `versionCode`.
- **Runtime version** (`1.4` in EAS): determines which over-the-air updates a binary accepts.

Rules that prevent pain:

- The build number must increase on every store upload, always.
- The runtime version must match the native interface. Change a native module, and the runtime version changes.
- Never reuse a build number; the store will reject it and the confusion costs a day.

Automate all three. A script reads the version from `package.json` or `app.json`, increments the build number, and passes both to the build.

## Signing, in plain terms

Signing proves the app came from you and has not been modified. Lose the key and you cannot update the app — you must publish a new one and lose the install base.

- **Android**: a keystore plus an alias and two passwords. Keep a backup in two places, one of them not a laptop. Play App Signing lets Google hold the app signing key while you hold an upload key, which you can rotate if lost. Use it.
- **iOS**: a distribution certificate and a provisioning profile, managed by Apple. An App Store Connect API key allows automated submission without a Mac.
- **EAS**: stores credentials for you, encrypted, and can generate them. Export them to the client's own account at handover.

The handover rule: the client owns the accounts and the keys. Not you, not your agency's shared account, not a personal email. Chapter 26 makes this concrete.

## Reproducible builds

A build is reproducible when the same commit produces the same artefact, or at least the same behaviour, without manual steps.

- Lock the dependency tree (`package-lock.json` committed).
- Pin the Node version (`.nvmrc`, `engines`).
- Pin the SDK and native toolchain versions in `eas.json`.
- No secrets baked in at build time from a developer's machine.
- The build runs in CI from a clean checkout.
- The artefact is uploaded and linked to the commit.

Then the question "what is in the build the client has?" has an answer: a commit hash, a build number, and a downloadable file.

## Build profiles

Most teams need four:

```json
{
  "build": {
    "development": { "developmentClient": true, "distribution": "internal" },
    "preview":     { "distribution": "internal", "channel": "preview" },
    "production":  { "autoIncrement": true, "channel": "production" }
  }
}
```

- **development**: a dev client for engineers, with the bundler attached.
- **preview**: an internal build for QA and the client, installable by link.
- **production**: the store build.
- **a hotfix profile** if the release process needs one, pointing at the same production channel but with a separate branch.

Keep the profiles in version control and review changes to them like code.

## Environment separation

One binary should be able to talk to different backends, or you need separate apps. The choices:

- **One app, runtime config**: the environment is chosen at build time and baked in, or fetched from a config endpoint. Simplest to distribute; risky if the config is wrong.
- **Separate bundle ids per environment**: `com.client.app` and `com.client.app.staging`. Clear separation, more store entries for the staging one (use internal distribution, not the store).
- **Feature flags for risky behaviour**: independent of environment.

Whatever you choose, the app must show which environment it is talking to in a debug or about screen. "Which server was that?" is a question you do not want to answer from memory during an incident.

## Store builds and their gates

Each platform has checks that fail late and cost days:

- **iOS**: privacy manifest, usage description strings for every permission, no private APIs, correct icon sizes, no placeholder content, account deletion if the app creates accounts.
- **Android**: target SDK level, data safety form, permission declarations, 64-bit native libraries, app bundle format.
- **Both**: a demo account for the reviewer, a privacy policy URL, and a support URL that works.

Make a checklist and run it before every submission. The alternative is learning these rules one rejection at a time.

## Build time and cost

Cloud builds are minutes, local builds are tens of minutes, and both cost money or a laptop's afternoon. Keep the loop fast:

- Use a development client and the bundler for day-to-day work; do not build a release to test a screen.
- Use the preview profile for QA, built once per pull request or per day.
- Cache dependencies in CI.
- Build production only from a tagged commit.

A team that builds production ten times a day has a process problem, not a build problem.

:::practice "Make a reproducible release"
1. Add a script that increments the build number and writes both versions.
2. Configure development, preview, and production profiles.
3. Build a preview from a clean checkout on another machine.
4. Record the commit, build number, and artefact link.
5. Add the store checklist to your repository.
:::

:::resources
WATCH | Builds and versioning — build numbers, runtime versions, and signing (search: expo eas build versioning signing tutorial) | https://www.youtube.com/results?search_query=expo+eas+build+versioning+signing+tutorial | explain marketing versus build number
READ | Expo documentation, "App versioning" and "Build profiles" | — | check `autoIncrement`
:::

:::checklist
- Marketing version, build number, and runtime version are distinct and automated.
- Signing keys are backed up and owned by the client.
- Builds run from a clean checkout with pinned versions.
- Every build is traceable to a commit and a downloadable artefact.
- The store submission checklist exists and is run every time.
