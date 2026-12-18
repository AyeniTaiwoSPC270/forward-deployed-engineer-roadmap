# Startup, memory, and battery

> Users judge an app in the first three seconds and then forget it until it drains their battery. Both are measurable, and both are usually worse than the team believes.

## What happens between tap and first frame

A cold start runs, roughly in order:

1. The OS loads the binary and its native libraries.
2. The JavaScript engine initialises and runs the bundle.
3. The root component mounts.
4. Providers restore the session and open the database.
5. The first screen queries data and renders.
6. Fonts load, images decode, the first frame appears.

Each step can block the next, and the total is what the user experiences. On a mid-range Android device, a business app should reach a usable first screen in under three seconds warm and under five cold.

## Measuring startup

You need numbers per phase, not a single total:

- **Cold start to first render**: from the native launch timestamp to a marker in the root layout.
- **First paint to usable**: until the main list has data.
- **Warm start**: from the background, which should feel instant.

```ts
// record marks and ship them with the next sync
const t0 = performance.now();
// ... at first meaningful frame
analytics.track('startup', { ms: performance.now() - t0, cold: isCold });
```

Collect it from real devices. Simulator numbers are optimistic by a factor of two or more.

## The five things that slow startup

1. **Synchronous work before the first frame**: reading a large storage key, opening and migrating the database, decoding a big JSON file.
2. **Too many providers**: each context mounts and runs effects before children render.
3. **Fonts**: waiting for all weights before rendering text.
4. **Network on the critical path**: rendering only after a fetch.
5. **A large bundle**: parsing and executing megabytes of JavaScript.

Fixes, in order of impact:

- Defer non-critical initialisation after the first frame (`InteractionManager`, `requestIdleCallback`).
- Render the shell with local data, then hydrate.
- Load only the font weight used above the fold.
- Keep the root providers to session and theme.
- Split rare screens out of the initial bundle.

## Session and database at launch

Two launch tasks are unavoidable: restoring the session and opening the database. Make both fast:

- **Session**: one secure storage read, then a cache hit in memory. Do not validate the token over the network before rendering.
- **Database**: open lazily, run migrations only when the schema version differs, and measure the migration. A 200 ms migration is acceptable; two seconds is not.
- **Index creation**: create indexes once, not on every launch. Use `if not exists` and a version check.

A useful pattern is a "shell first" launch: render the tab bar and cached content, then complete initialisation in the background and update.

## Memory

Mobile memory is shared with the OS and other apps. Exceed it and the OS kills you, usually without a crash log the user recognises.

Common leaks and spikes:

- **Images**: decoded bitmaps are far larger than the file. A 4000×3000 photo is 48 MB in memory. Resize on decode.
- **Lists**: unbounded arrays of rows, or a `ScrollView` with hundreds of children.
- **Listeners**: subscriptions to notifications, network, and keyboard that are not removed on unmount.
- **Caches**: query caches and media metadata growing without a limit.
- **Timers**: intervals that keep working after the screen closes.

Measure with the platform profiler while exercising the app for ten minutes: open and close screens, scroll, rotate, background and foreground. Memory should return to a similar baseline, not climb.

A heap snapshot before and after a screen cycle is the fastest way to find a retention bug. React Native's dev menu can trigger one.

## Battery

Battery cost comes from the radio, the GPS, the CPU, and the screen, in that order for most apps.

Rules:

- Batch network requests; one request per minute is better than sixty.
- Do not poll on a timer. Use push as a hint and sync on foreground.
- Stop location updates when not needed; use significant-change or geofencing instead of continuous GPS where possible.
- Back off heavy work when the battery is low and not charging.
- Avoid wake locks you cannot justify; a wake lock is a promise the user pays for.

Measure with the platform's energy profiler over a realistic session, not a synthetic one.

## Thermal throttling

Phones slow down when hot. An app that works in a cool room can stutter after ten minutes of camera and GPS use on a sunny site. Test a 20-minute field session, and watch for dropped frames and increased sync latency. If it degrades, reduce concurrent work rather than pretending the device is at fault.

## The release budget

Write the numbers down and check them each release:

| Metric | Target |
|---|---|
| Cold start to usable | under 5 s on a mid-range Android |
| Warm start | under 1 s |
| Steady memory | under 250 MB |
| Battery, one hour of use | under 8% |
| Crashes per 1000 sessions | under 2 |

Numbers like these turn an argument about "feels slow" into a measurement, which is the only kind of performance conversation a forward deployed engineer should have with a client.

:::practice "Instrument startup"
1. Record cold start, warm start, and first-paint-to-usable on a real device.
2. Move one blocking initialisation after the first frame and re-measure.
3. Run a ten-minute session in the profiler and record steady memory.
4. Find one listener or timer that is not cleaned up and fix it.
5. Write the five budget numbers for your app.
:::

:::resources
WATCH | Startup, memory, and battery — measuring what users feel (search: react native app startup time memory profiling battery) | https://www.youtube.com/results?search_query=react+native+app+startup+time+memory+profiling+battery | list the five startup causes
READ | React Native documentation, "Performance" and platform profiler guides | — | record a baseline
:::

:::checklist
- Startup is measured per phase on a real mid-range device.
- Non-critical work runs after the first frame.
- Images are decoded at display size, and lists are bounded.
- Listeners and timers are cleaned up on unmount.
- Release budgets for startup, memory, battery, and crashes are written and checked.
