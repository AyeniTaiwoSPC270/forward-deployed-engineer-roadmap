# Motion: the feedback layer

> Animation is not decoration. It tells the user where a panel came from, that a save succeeded, and that the app heard them. Motion that does none of those things is cost.

## The four jobs of motion

1. **Continuity**: a panel slides from the button that opened it, so the user knows where it came from and where it went.
2. **Feedback**: a press, a save, a success state. Under 100 ms or it is not perceived as a response.
3. **Attention**: a toast, an error shake, a new row highlight. Used sparingly, or nothing draws attention.
4. **Transition**: a route change or a list reorder that would otherwise be a jump cut.

If an animation does none of the four, delete it. Decorative motion is the main cause of "the app feels slow".

## Timing

Motion has a grammar, and it is short.

- **100 ms**: a hover or press response.
- **150–200 ms**: a tooltip, a dropdown, a small expansion.
- **250–300 ms**: a drawer, a modal, a route transition.
- **400 ms+**: almost always too slow for UI.

**Easing**: `ease-out` for entering elements (fast start, gentle stop), `ease-in` for exiting, `ease-in-out` for moving within the screen. Linear is only for progress bars and spinners.

```css
:root {
  --dur-fast: 120ms;
  --dur-base: 200ms;
  --dur-slow: 280ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
}
```

Using tokens means every transition feels like the same product, rather than each developer's taste.

## Animate transform and opacity

Only `transform` and `opacity` are cheap: they are composited on the GPU without layout or paint.

```css
.drawer {
  transition: transform var(--dur-slow) var(--ease-out);
  transform: translateX(100%);
}
.drawer.open { transform: translateX(0); }
```

Animating `width`, `height`, `top`, `left`, or `margin` triggers layout on every frame and drops frames on a mid-range phone.

**Animating height** is the common hard case (accordions). Three workable answers:

```css
/* modern */
.panel { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 200ms var(--ease-out); }
.panel.open { grid-template-rows: 1fr; }
.panel > div { overflow: hidden; }
```

```js
// measure and animate explicitly
el.style.height = `${el.scrollHeight}px`;
```

The third is a library (`framer-motion`'s `AnimatePresence`, or CSS `@starting-style` plus `allow-discrete` for dialogs).

## Enter and exit

Exits are the hard part: the element must stay mounted until the animation ends.

```tsx
<AnimatePresence>
  {open && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} />}
</AnimatePresence>
```

In CSS-only code, a transition on a boolean works for entering; exiting needs the `transitionend` event or a `closing` state with a timeout matching the duration.

## Lists and reordering

When a row is added, moved, or removed, a flash of background is enough: it says "this is what changed" without a jump.

```css
.row-new { animation: flash 1.2s ease-out; }
@keyframes flash { from { background: var(--color-highlight); } to { background: transparent; } }
```

Full layout animations for reordering are impressive and expensive; use them for a kanban drag, not for a table sort.

## Drag and drop, briefly

Pointer events plus a transform is enough for simple reordering, and native HTML5 DnD is fine for file drops. A library earns its weight for multi-container drag, keyboard support, and touch.

Whatever the implementation:

- **Keyboard alternative**: move up/down buttons, or arrow keys with a modifier.
- **Announce** the new position with a live region.
- **Touch**: native DnD does not work on mobile; use pointer events.

An inaccessible drag-and-drop is a feature that half the users cannot use.

## Reduced motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Reduced motion does not mean no feedback: keep the state change and drop the movement (fade instead of slide, instant instead of animated).

Vestibular disorders make large parallax and zoom motion genuinely nauseating, which is why this is a requirement rather than a preference.

## View transitions

The View Transitions API crossfades between DOM states, including across route changes in supported browsers.

```ts
document.startViewTransition(() => updateDom());
```

```css
::view-transition-old(root) { animation: fade-out 150ms; }
::view-transition-new(root) { animation: fade-in 150ms; }
```

Progressive enhancement: unsupported browsers get the instant swap, which is fine.

## Motion in a design system

Encode the scale as tokens, and ship a few named transitions rather than letting each component invent one.

- `fade`, `slide-up`, `scale-in` for entering surfaces.
- `press` for buttons: `transform: scale(0.98)` on `:active`, 80 ms.
- `expand` for disclosures.
- `toast-in` from the edge, 200 ms.

A component that animates on mount should not animate when the page first loads as a wall of motion: stagger or skip the initial animation.

## What to remove

- **Long intro animations** on a dashboard the user sees ten times a day.
- **Loading spinners over skeletons**: skeletons do not move the layout.
- **Hover effects on touch devices**: they stick after a tap.
- **Animation on every state change**, including text that fades between values.
- **Parallax** on anything functional.

The test: use the app for an hour and note what you stopped noticing. That is decoration, and it is costing frames.

:::practice "Add motion with a reason"
1. Add a press state to buttons at 80 ms and check it on a slow device.
2. Build a drawer that slides in with `transform` and closes on Escape.
3. Animate an accordion with `grid-template-rows` and verify 60 fps.
4. Flash a newly added row, and only that row.
5. Add a `prefers-reduced-motion` path and verify the state changes still communicate.
6. Remove one animation that does none of the four jobs.
:::

:::resources
WATCH | Motion: the feedback layer — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+motion+feedback+layer | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Only `transform` and `opacity` are animated, with durations from a shared scale.
- Every motion does feedback, continuity, attention, or transition — nothing decorative.
- `prefers-reduced-motion` keeps the state change and drops the movement.
:::
