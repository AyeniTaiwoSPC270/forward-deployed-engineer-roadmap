# The frame budget

> At 60 frames per second you have 16.6 ms per frame. At 120, you have 8.3. Everything the app does on the frame must fit, or the user feels the device stutter.

## Where the time goes

A frame is produced by several stages, and a slow one blocks the rest:

- **JavaScript**: your component functions, state updates, data transforms.
- **Layout**: Yoga computes the flexbox tree.
- **Shadow tree commit**: React Native passes the new tree to native.
- **Native drawing**: the platform builds and rasterises layers.
- **GPU**: composites the layers onto the screen.

On the JavaScript thread you are competing with your own effects, timers, and database calls. On the UI thread you are competing with the platform.

The practical rule: keep the JavaScript work per frame under about 8 ms, leaving room for layout and drawing. On a mid-range Android phone, halve your expectations again.

## Measure before you optimise

Do not guess. Three measurements cover most cases:

1. **Frame rate during a scripted interaction.** Use the platform's profiler (Android Studio's profiler, Xcode Instruments) or React Native's performance monitor to watch dropped frames while you scroll a list and open a screen.
2. **Render counts.** A logger or the React DevTools profiler shows how often each component renders and why.
3. **Startup time**, measured as the time from process start to the first meaningful frame.

Record a baseline on a real mid-range device before any change. Optimisation without a baseline is theatre.

## The five common causes

1. **Re-rendering whole lists.** A parent state change re-renders every row. Fix with memoised rows, stable callbacks, and selectors.
2. **Inline object and function props.** `style={{...}}` and `onPress={() => ...}` create new references every render, defeating memoisation.
3. **Heavy work in render.** Sorting, filtering, and formatting in the component body, repeated on every render. Move to `useMemo`, or better, precompute.
4. **Animations driven by state.** `setState` at 60 Hz crosses the bridge or the JSI boundary and re-renders the tree. Use Reanimated or the native animation driver.
5. **Images decoded at full size.** A 4000 px photo in a 60 px avatar forces a large decode and a big texture.

Each of these is fixable in an afternoon, and each is visible on a cheap phone and invisible on a simulator.

## Animations that stay off the JS thread

The rule for smooth motion: animate properties the native side can interpolate without asking JavaScript each frame.

- Use Reanimated's worklets for gestures and transitions.
- Prefer `transform` and `opacity`; they avoid layout.
- Avoid animating `width`, `height`, `top`, `left` — they trigger layout every frame.
- Use the platform's native navigation transitions rather than building your own.

A 300 ms transition that drops frames feels slower than a 400 ms one that does not.

## Interaction budgets

Latency is felt at the interaction, not the frame:

| Interaction | Target |
|---|---|
| Tap feedback (pressed state) | under 100 ms |
| Screen transition | under 300 ms |
| Local list scroll | 60 fps, no visible jank |
| Save confirmation (local) | under 100 ms |
| Search results (local query) | under 150 ms |
| Network refresh | may take longer; show state |

The local ones are non-negotiable because they are entirely under your control.

## A worked example

A list of 500 inspections with a status chip, a relative time, and a thumbnail. It janks on scroll.

1. Measure: 32 ms frames on a Redmi-class device, JavaScript thread busy.
2. Find: the row formats a date with `Intl` on every render, and the parent creates a new `renderItem` each time.
3. Fix: precompute the formatted time when the row is loaded; hoist `renderItem`; memoise the row component; set `keyExtractor` to the id.
4. Measure again: 14 ms frames, smooth.
5. Record the before and after in the pull request, with the device model.

That last step matters. Performance claims without a device and a number are not claims.

## What not to do

- Do not add `useMemo` everywhere. It costs memory and comparison time and can be slower than the work it replaces. Measure.
- Do not lower image quality to fix jank that comes from re-renders.
- Do not test only on a flagship simulator. It will not show any of this.
- Do not optimise a screen nobody uses. Find the real hot path from analytics.

:::practice "Find your worst screen"
1. Pick the heaviest list in your app and record frames per second while scrolling on a mid-range Android device.
2. Log render counts for rows and find the component rendering most often.
3. Fix one cause: precompute, memoise, or move work out of render.
4. Re-measure and write down before and after.
5. Repeat for the screen with the slowest first paint.
:::

:::resources
WATCH | The frame budget — rendering, layout, and measuring jank (search: react native performance profiling frame rate optimization) | https://www.youtube.com/results?search_query=react+native+performance+profiling+frame+rate+optimization | state the 60 fps budget
READ | React Native documentation, "Performance" | — | record one baseline
:::

:::checklist
- A real mid-range device is used for every performance measurement.
- Frame rate and render counts are recorded before any optimisation.
- Animations use the native driver or Reanimated, and transform/opacity only.
- Local interactions respond in under 100 ms.
- Before-and-after numbers are written in the change description.
