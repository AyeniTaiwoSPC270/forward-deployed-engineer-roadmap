# The box model, and where the width goes

> "It is 100% wide and it overflows." It is 100% wide **plus** 24 px of padding and 2 px of border, and no amount of `max-width: 100%` fixes that until you know which box the percentage applies to.

Every element generates a rectangular box with four layers: content, padding, border, margin. The width you set applies to one of them depending on `box-sizing`, and that single property explains most layout bugs.

## The arithmetic

```
content-box (default):
  content width = width
  visible width = width + padding-left + padding-right + border-left + border-right
  occupied width = visible + margin-left + margin-right

border-box:
  visible width = width
  content width  = width − padding-left − padding-right − border-left − border-right
  occupied width = visible + margins
```

So `width: 100%; padding: 24px` overflows its parent by 48 px under `content-box`. With `box-sizing: border-box`, the padding comes out of the 100%.

```css
*, *::before, *::after { box-sizing: border-box; }
```

That one rule is the most common reset in modern CSS, precisely because it makes `width` mean what people assume.

## Percentages, and what they are a percentage *of*

- `width` and `padding` are percentages of the **containing block's width** — including the top and bottom padding, which surprises people.
- `height` percentages resolve against the containing block's height, which is `auto` by default, so `height: 100%` frequently does nothing until the parent has a height.
- `margin: auto` on a block with a fixed width centres it horizontally.
- `min-width` beats `width`; `max-width` beats both (roughly — `min` wins over `max` when they conflict).

## Height, and why `100vh` is a trap

`100vh` on mobile includes the area behind the browser's address bar, so content can be cut off until scroll. `100dvh` (dynamic viewport height) tracks the visible area; `100svh` is the smallest. Use `dvh` for full-screen layouts and test with the toolbar shown.

`height: auto` is content-driven. Flex and grid change how the free space is distributed, but the *default* is still content size.

## Margin collapsing

Vertical margins do not add — they collapse, and this is the behaviour most often mistaken for a bug.

1. **Adjacent siblings:** the bottom margin of one and the top margin of the next collapse to the **larger** of the two.
2. **Parent and first child:** the child's top margin collapses with the parent's top margin if nothing separates them (no border, no padding, no inline content, no `overflow` other than `visible`).
3. **Parent and last child:** the same at the bottom.
4. **Empty blocks:** a box with no height, padding, border or content collapses its own top and bottom margins.

Consequences: `p { margin: 24px 0 }` between paragraphs produces 24 px, not 48. A child's top margin can push the parent down, or leak out of it. And `display: flex` or `grid` on the parent **disables** margin collapsing between its children, which is why adding `display: flex` "fixes" spacing mysteriously.

Horizontal margins never collapse. Negative vertical margins do: a `-8px` top margin against a `24px` bottom margin gives 24 px; against another negative, the more negative wins.

## Sizing the whole page

```css
.container {
  width: min(100% - 2rem, 70rem);
  margin-inline: auto;
  padding-block: 2rem;
}
```

`min()` picks the smaller of "full width minus breathing room" and "70rem", so the container never overflows and never gets too wide. `margin-inline` and `padding-block` are logical properties: they follow the writing direction, so a right-to-left page works without a second stylesheet.

## Overflow

Overflow happens when the content box is smaller than the content, or when a child is wider than its parent. Diagnose in this order:

1. Is it a `width: 100%` plus padding and border? Fix with `box-sizing: border-box` (or `max-width: 100%`).
2. Is it a long unbreakable string (a URL, an id)? `overflow-wrap: anywhere` or `word-break: break-word`.
3. Is it a fixed-width child (an image, a table, a `min-width`)? `max-width: 100%` for images; `min-width: 0` on a flex child; a wrapper with `overflow-x: auto` for tables.
4. Is it a positioned element escaping its container? The containing block is the nearest positioned ancestor, not the parent.

:::box green "The box-model debugging ritual"
In DevTools, select the element and look at the coloured diagram (content, padding, border, margin). Then hover the box in the page. If the numbers do not match your mental arithmetic, decide which of `box-sizing`, percentage resolution or margin collapsing is responsible — those are the only three.
:::

:::practice "Do the arithmetic before you look"
1. A `div` with `width: 400px; padding: 20px; border: 2px solid;` — what is its occupied width with `content-box`, and with `border-box`? Verify.
2. Three paragraphs with `margin: 24px 0`. What is the gap between the first and second? Between the second and third? Then set the parent to `display: flex` and explain the change.
3. A child with `margin-top: 40px` inside a parent with no padding or border. Where does the space appear, and why?
4. Build a container that is centred, never wider than 1120 px, and has 16 px gutters at 320 px. Write it with `min()` and verify at both widths.
:::

The box model is arithmetic, not intuition. Once you know which layer `width` refers to and when margins collapse, "the layout is broken" becomes a specific, checkable claim.

:::resources
WATCH | The box model, and where the width goes — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+box+model+where+width+goes | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
