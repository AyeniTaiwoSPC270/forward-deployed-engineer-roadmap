# Background work and its limits

> The operating system owns your app's background time. You get windows, not a service, and every window can close without warning.

## What the platforms allow

Both platforms run background work under strict limits, and both change those limits between versions and in response to user behaviour.

- **iOS** offers `BGTaskScheduler` with two kinds of task: app refresh (opportunistic, maybe dozens of times a day, maybe none) and processing (longer, usually overnight, when charging). The system learns the user's habits and may stop scheduling an app that misbehaves.
- **Android** offers WorkManager, which is more reliable but still subject to Doze, battery optimisation, and OEM killers. Several manufacturers are aggressive; a Xiaomi or Huawei device may kill background work with no warning.
- **Expo** exposes a subset through `expo-background-task` (or `expo-background-fetch` on older SDKs), with a minimum interval that the OS treats as a hint, not a promise.

The first design decision is to accept that background execution is best effort. If the product needs a guaranteed sync, it needs a foreground sync and a server-side push, not a background worker.

## Where background work helps

- **Opportunistic sync**: drain the outbox while the phone is charging overnight.
- **Media upload**: finish sending photos when a Wi-Fi network appears.
- **Geofence or location tracking**: with the right permission and a visible indicator.
- **Notification handling**: data-only messages while in the background, where the platform allows.
- **Log upload and cache maintenance**: housekeeping that is fine to delay.

Where it does not help: anything the user expects within seconds. Show a progress state in the foreground and let the background task catch up later.

## The task contract

A background task must be short, idempotent, and safe to kill at any moment:

```ts
TaskManager.defineTask('sync', async () => {
  try {
    await drainOutbox({ max: 25, budgetMs: 20_000 });
    await pullChanges({ maxPages: 2 });
    return BackgroundTaskResult.Success;
  } catch {
    return BackgroundTaskResult.Failed;
  }
});
```

Rules:

- **Budget your time.** The OS grants seconds, not minutes. Stop before the budget and return success so the next window can continue.
- **Never show UI.** A background task cannot present a screen, and a prompt from the background is a crash or a no-op.
- **Never prompt for permission.** Permissions from background tasks are refused.
- **Persist before you sleep**: writes, cursors, and attempt counts, so the next window resumes.
- **Return the correct result.** Repeated failures cause the OS to stop scheduling you.

## Doze, standby, and OEMs

Android's Doze mode batches network access and defers jobs when the phone is idle. Battery optimisation can exclude your app only if the user allows it, and asking for that exemption is a store-review conversation. Some manufacturers kill background processes regardless.

Practical response:

- Lower your expectations on Android; sync more when foregrounded.
- Show the user a clear "last synced" time, so they know whether to open the app.
- Do not build a product whose core promise depends on a background job firing on time.
- Test on a cheap, aggressive OEM device, not just a Pixel.

## The foreground is your real worker

Most reliable mobile sync happens while the user is looking at the screen. Design for that:

- Sync on launch and on foreground.
- Drain the outbox when a write is made and when the network returns.
- Show a subtle "sending" state so the user knows work is in flight and can wait two seconds.
- Keep the drain fast: small batches, parallel per entity, no giant uploads unless the user asked.

A foreground-first design means background tasks are a bonus, not a dependency.

## Battery is a product feature

Users blame the app for battery drain, even when the OS is at fault. Keep the cost low:

- Batch network calls; each wake of the radio costs more than the bytes.
- Avoid polling; use push as a hint and sync on foreground.
- Stop location updates when the screen is off, unless tracking is the product.
- Use `expo-battery` to back off when the phone is below 20% and not charging.
- Do not keep timers alive in the background; they rarely run and they drain when they do.

Consider a "low power mode" in the app that reduces sync frequency and image quality, and say so in the UI.

## Debugging background work is hard on purpose

You cannot attach a debugger to a background task on a real device, and you cannot see the logs from yesterday. Instrument instead:

- Write a log row in SQLite for every task run: start, end, result, items processed.
- Upload those rows on next foreground, so support can see why nothing synced.
- Add a hidden diagnostics screen showing the last ten runs.
- Include device model and OS version, because the failures cluster by OEM.

That diagnostics screen has saved more client escalations than any analytics dashboard.

:::practice "Budget a background task"
1. Register a background task that drains at most ten outbox rows within 15 seconds.
2. Log every run to a local table with result and duration.
3. Kill the app during the task and confirm no row is lost or double-sent.
4. Show the last five runs on a diagnostics screen.
5. Test on an aggressive Android OEM device and record what happened.
:::

:::resources
WATCH | Background work — limits, budgets, and diagnostics (search: expo background task background fetch ios android limits) | https://www.youtube.com/results?search_query=expo+background+task+background+fetch+ios+android+limits | list three things a background task must not do
READ | Expo documentation, "Background tasks" | — | check your task's return value
:::

:::checklist
- Background work is treated as best effort, with a foreground path that always works.
- Every task has a time budget and stops cleanly before it.
- Tasks never show UI or request permission.
- Runs are logged locally and visible on a diagnostics screen.
- Battery impact is measured on a real device, including one aggressive OEM.
