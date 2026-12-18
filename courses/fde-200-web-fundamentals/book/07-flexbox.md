# Flexbox: one axis at a time

> Flexbox is not "float, but better". It is a distribution algorithm: measure the items, compare the total with the container, then grow or shrink the free space according to declared factors.

Once you see flex as a three-step calculation, `flex: 1` stops being folklore.

## Axes and directions

`display: flex` makes the container a flex formatting context. Its children become **flex items** laid out along the **main axis**, aligned on the **cross axis**.

- `flex-direction: row` (default): main axis horizontal, cross vertical.
- `flex-direction: column`: main axis vertical.
- `flex-wrap: wrap` allows multiple lines; without it, items shrink or overflow.

`row-reverse` and `column-reverse` flip the visual order without changing the DOM order — which is a trap for keyboard users, because Tab follows the DOM, not the visual order.

## Sizing: base, then grow and shrink

Each item has a **flex base size**: `flex-basis` if set, otherwise its `width`/`height`, otherwise its content size. Then:

```
free = container_main_size − gap_total − Σ(base sizes)

if free > 0 and Σgrow > 0:
    item gets base + free × (grow_i / Σgrow)

if free < 0 and Σ(shrink_i × base_i) > 0:
    item loses |free| × (shrink_i × base_i) / Σ(shrink_j × base_j)
```

The shrink formula weights by size, so a bigger item gives up more. `flex: 1` means `flex-grow: 1; flex-shrink: 1; flex-basis: 0%` — the base is zero, so all the space is distributed by grow. `flex: auto` means `1 1 auto`, so the item starts at its content size and then shares the remainder. That difference is why two `flex: 1` items are equal width while two `flex: auto` items are not.

`min-width: auto` is the default for flex items and prevents shrinking below the content's min-content size. It is the cause of the "flex item will not shrink" bug; `min-width: 0` (or `overflow: hidden`) fixes it.

## Alignment

Main axis: `justify-content` — `flex-start`, `center`, `flex-end`, `space-between`, `space-around`, `space-evenly`. Cross axis: `align-items` for all items, `align-self` for one. With wrapping, `align-content` distributes the lines.

`gap` adds space between items only, never at the edges: `gap: 16px` or `row-gap`/`column-gap`. It is included in free-space calculation, so it does not cause overflow the way margins on the edges do.

## The three layouts flexbox is actually for

**Toolbar:** items grouped left and right.

```css
.toolbar { display: flex; align-items: center; gap: 8px; }
.toolbar .spacer { flex: 1; }
```

**Media object:** image plus text that fills.

```css
.media { display: flex; gap: 16px; align-items: flex-start; }
.media img { flex: 0 0 64px; }
.media .body { flex: 1; min-width: 0; }
```

Without `min-width: 0`, a long word in `.body` expands the item and breaks the layout — the classic flex bug.

**Centring:** `display: flex; place-content: center;` on the parent centres a single child on both axes. It is the shortest correct centring in CSS.

## What flexbox is bad at

- **Two-dimensional alignment.** Rows *and* columns that must line up: that is grid (chapter 8). Flex wrapping creates lines whose items do not align across lines.
- **Equal-height cards in a grid with content-driven rows**: grid's `1fr` handles this better.
- **Page layout.** Flex for page chrome is possible and awkward; grid is the tool.

## Order, and the accessibility caveat

`order` changes visual order, not DOM order. A screen reader and the keyboard follow the DOM. Using `order` to move a destructive action visually to the end while it is first in the DOM means a keyboard user tabs to "Delete" before "Save". Use `order` only when the visual reordering is cosmetic, and never to fix a source-order mistake.

:::practice "Predict the pixels"
1. Container 600 px, `gap: 0`, two items with `flex: 1` and `flex: 1`. Widths? Then change the second to `flex: 2`. Predict, then verify.
2. Container 500 px, two items with `flex-basis: 300px` and `flex-shrink: 0` on both. What happens, and what would `flex-shrink: 1` change?
3. Build the media object with a long URL in the text column. Reproduce the overflow, then fix it with `min-width: 0`.
4. `justify-content: space-between` with three items and `gap: 16px` — how many gaps are there, and where is the space?
:::

Flexbox is one algorithm with six or seven properties. The algorithm is above; everything else is choosing which of its three use cases you are in.

:::resources
WATCH | Flexbox: one axis at a time — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+flexbox+axis+time | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
