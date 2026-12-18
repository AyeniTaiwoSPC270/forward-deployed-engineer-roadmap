# Expo and React Native

> Expo is not a toy layer over React Native. It is a build system, a native module set, and a release pipeline that removes most of the reasons mobile projects stall.

## What Expo actually is

Three things ship under one name, and knowing which is which prevents most confusion:

- **The Expo SDK.** A curated set of native modules — camera, notifications, SQLite, secure storage, location, file system, image manipulation — with one version number and a compatibility guarantee across each other.
- **Expo Router.** File-based routing on top of React Navigation, with typed routes, deep-link handling, and web output from the same tree.
- **EAS.** Expo Application Services: cloud builds, submission to the two stores, and over-the-air updates. Build locally too, but EAS is the default because it removes a Mac from the critical path.

The alternative is bare React Native with manually linked native modules. That gives maximum control and maximum maintenance: every SDK upgrade becomes a native integration project. Expo's prebuild system keeps that door open — you can generate the native projects and edit them — which is why the choice is no longer "managed or bare". It is "managed until you must".

## The shape of a project

A modern Expo project has a small surface you actually touch:

```text
app/                 # routes, one file per screen
  (tabs)/
    index.tsx
    orders/[id].tsx
  _layout.tsx        # providers, theme, auth gate
components/          # presentational pieces
lib/                 # db, outbox, api, formatting
assets/              # icons, splash, fonts
app.json             # identity, icons, permissions, plugins
package.json         # expo, react-native, and SDK modules
eas.json             # build profiles and submit config
```

The `app.json` (or `app.config.ts`) file is the contract with the stores. It holds the bundle identifier, the version, the icon set, the splash screen, the permission strings, and the config plugins that inject native settings. Treat it as source code: review it, diff it, and keep it in version control.

## Versions are a system, not a number

The single most common cause of a broken Expo project is a mismatched dependency set. Expo SDK versions pair with specific React Native and React versions. When you add a package with the wrong peer version, you get build errors that look unrelated to the package.

The rule: add libraries through `npx expo install`, not `npm install`. `expo install` resolves the version that matches your SDK. When something looks broken after an upgrade, run `npx expo-doctor` before you debug anything else. It checks version alignment, duplicate native dependencies, and config problems.

Keep the SDK upgrade cadence deliberate. Once per quarter, on a branch, with a full regression pass on a real device. Do not upgrade in the middle of a release week.

## The runtime model you must hold in your head

Two threads matter. JavaScript runs the app logic. The native side renders views and performs device work. When they talk, the call is asynchronous, and the cost of crossing that boundary is small per call but not free per frame.

Practical consequences:

- Do not animate by setting state on every frame. Use the animation libraries that drive native or UI-thread animations.
- Batch data work. One SQLite query returning 200 rows beats 200 calls.
- Keep the JavaScript thread clear during scroll; a long task there drops frames visibly.
- Assume heavy native calls can fail or time out. Wrap device APIs and handle refusal.

## The new architecture, in one paragraph

The old bridge serialised messages between JavaScript and native. The new architecture uses JSI, a direct C++ interface, plus Fabric for the renderer and TurboModules for native modules. It makes synchronous calls possible, reduces serialisation costs, and enables concurrent rendering.

You do not need to implement it to benefit from it; current Expo SDKs enable it by default. You do need to know it exists, because the guidance "avoid the bridge" now means "avoid unnecessary cross-thread calls", and because some older libraries are not yet compatible. `expo-doctor` will tell you which ones.

## What to keep out of the app

A forward deployed engineer working for a client should keep the app thin and push policy to the server:

- **No pricing, entitlement, or permission rules in the binary.** They change and you cannot ship fast enough. Fetch them.
- **No secrets.** An app binary is a public artefact; anyone can extract strings from it.
- **No long migration chains in code without tests.** Local database migrations run on real user devices you cannot reach.
- **No bespoke native code unless the product needs it.** Every line of native code is a line you cannot fix over the air.

The goal is a small native surface, a clear JavaScript domain, and a server that can change behaviour without a release.

## A working setup in twenty minutes

1. `npx create-expo-app@latest` with the TypeScript template.
2. Add `expo-router`, `react-native-safe-area-context`, `react-native-screens`.
3. Set the bundle identifiers and app name in `app.json`.
4. Install `expo-dev-client` so you can run native modules in development.
5. Run `npx expo start` and open on a physical device — not only a simulator.
6. Add one screen with a network call and one with a local query, then kill the app and reopen it.

If that loop works on a real phone in twenty minutes, the rest of the course is tractable. If it takes a day, fix it now; that friction taxes every later week.

:::practice "Stand up the shell"
1. Create the project and add Expo Router with two tabs and one detail screen.
2. Add `expo-sqlite` and create a table on first launch. Insert one row.
3. Kill the app from the OS task switcher, reopen, and prove the row is still there.
4. Run `npx expo-doctor` and fix every reported problem.
5. Write down the SDK version, React Native version, and the device you tested on.
:::

:::resources
WATCH | Expo and React Native — project shape, versions, and the runtime model (search: expo react native tutorial project structure expo router) | https://www.youtube.com/results?search_query=expo+react+native+tutorial+project+structure+expo+router | explain prebuild and expo install to someone else
READ | Expo documentation, "Development builds" and "expo-doctor" | — | run doctor on your project
:::

:::checklist
- The project uses `expo install` for every SDK package and `expo-doctor` passes.
- The SDK version is written down and the upgrade cadence is known.
- The native surface is small, and every native dependency has a reason.
- No secrets or business rules are in the binary.
- The app runs on a physical device, not only a simulator.
