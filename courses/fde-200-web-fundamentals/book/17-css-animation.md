# Custom properties, transitions, and animation

> CSS animations are cheap when they move the right properties and expensive when they move the wrong ones. Custom properties turn a stylesheet from a list of values into a small system.

## Custom properties

```css
:root {
  --brand: #1f5fd6;
  --space: 8px;
  --radius: 6px;
}

.card { border-radius: var(--radius); padding: calc(var(--space) * 2); }
```

They cascade and inherit like any property, which is what makes them useful: set `--brand` on a subtree and everything inside follows. They also work in `calc()`, and can be changed at runtime:

```js
document.documentElement.style.setProperty("--brand", "#b42318");
```

**Fallbacks**: `var(--brand, #1f5fd6)` for values that may be missing.

**Typed values matter**: a custom property is a token, not a number. `--space: 8px` cannot be multiplied by 2 without `calc(var(--space) * 2)`; `--space: 8` can. Choose one convention and keep it.

**Register for animation**: an unregistered custom property animates discretely (it jumps). Registering gives it a type and a default:

```css
@property --angle {
  syntax: "<angle>";
  inherits: false;
  initial-value: 0deg;
}
```

## Transitions

A transition interpolates between two states.

```css
.button {
  background: var(--brand);
  transition: background-color 150ms ease-out, transform 80ms ease-out;
}
.button:hover { background: #174bb0; }
.button:active { transform: scale(0.98); }
```

Rules that avoid most transition bugs:

- **Name the properties**, do not use `all`. `all` animates layout-triggering properties you did not mean to, and makes debugging impossible.
- **Transition the state you have**, not one you do not. A transition on `display` does nothing; `display` is discrete.
- **Enter and exit need different easings**: `ease-out` in, `ease-in` out.

## Keyframes

```css
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.skeleton { animation: pulse 1.6s ease-in-out infinite; }
```

- **`animation-fill-mode: both`** keeps the first frame before it starts and the last after it ends.
- **`animation-play-state: paused`** is useful for a reduced-motion fallback that keeps the end state.
- **Stagger** with `animation-delay` per child using `:nth-child`, or a custom property set inline.

## What is cheap

`transform` and `opacity` are composited: the browser can animate them without layout or paint.

```css
.menu { transform: translateY(8px); opacity: 0; transition: transform 150ms ease-out, opacity 150ms ease-out; }
.menu.open { transform: translateY(0); opacity: 1; }
```

`width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`, `box-shadow` all trigger layout or paint on every frame. A 60 fps budget is 16 ms per frame; layout on 200 elements blows it.

`will-change: transform` hints the compositor to promote the layer, but using it everywhere exhausts memory. Add it on interaction, remove it after.

## The `@starting-style` and `allow-discrete` era

Modern CSS can animate elements that are entering the DOM, which used to require JavaScript.

```css
dialog {
  opacity: 0;
  transform: translateY(8px);
  transition: opacity 200ms, transform 200ms, display 200ms allow-discrete;
}
dialog[open] { opacity: 1; transform: none; }
@starting-style { dialog[open] { opacity: 0; } }
```

That is a modal that fades in and out natively, with no library.

## Reduced motion and preferences

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Other queries worth knowing:

- **`prefers-color-scheme`** for dark mode, usually combined with a manual override.
- **`prefers-contrast`** for higher-contrast palettes.
- **`prefers-reduced-transparency`** for glass effects.

Each is a media query, and each should have a sane default rather than a broken fallback.

## Scrolling effects

```css
@keyframes fade-in { from { opacity: 0; transform: translateY(12px); } }

.reveal { animation: fade-in linear both; animation-timeline: view(); animation-range: entry 20% cover 40%; }
```

Scroll-driven animations are supported in Chromium and degrading gracefully elsewhere. The safer pattern for a reveal is an `IntersectionObserver` that adds a class; the animation is CSS, the trigger is JS.

```css
html { scroll-behavior: smooth; }
:target { scroll-margin-top: 80px; }   /* anchor links under a sticky header */
```

## Performance checks

1. Record a Performance trace while triggering the animation.
2. Look for green (paint) or purple (layout) blocks per frame.
3. If you see them, the animated property is wrong: switch to `transform`/`opacity`.
4. Throttle the CPU 4× and re-record; a janky animation on a mid-range phone is the real result.

## A small motion system

```css
:root {
  --dur-fast: 120ms;
  --dur-base: 200ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in: cubic-bezier(0.7, 0, 0.84, 0);
}

.enter { animation: enter var(--dur-base) var(--ease-out) both; }
```

Tokens stop each component inventing its own timing, which is what makes an interface feel coherent.

## What to delete

- Animations over 400 ms on repeated interactions.
- Hover effects that stick on touch.
- Layout-animating effects on lists.
- Multiple competing animations on one element.
- Decorative motion with no feedback purpose.

The test: after a week of use, if you cannot remember an animation, it is decoration.

:::practice "Animate deliberately"
1. Move three hard-coded values into custom properties and use them.
2. Build a hover and press state with named transitions under 200 ms.
3. Animate a panel with `transform` only, and confirm 60 fps on a 4× CPU throttle.
4. Add `@starting-style` to a dialog and open it with `showModal()`.
5. Add a reduced-motion path and verify the end state still communicates.
6. Find one layout-animating transition and replace it with `transform`.
:::

:::resources
WATCH | Custom properties, transitions, and animation — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+custom+properties+transitions+animation | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Transitions name their properties and use timing tokens.
- Animation touches only `transform` and `opacity` on repeated interactions.
- `prefers-reduced-motion` is handled, and the state change survives it.
:::
