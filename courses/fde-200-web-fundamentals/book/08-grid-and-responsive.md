# Grid, breakpoints, and responsive layout

> Grid is the layout tool for two dimensions. Responsive design is not a set of device widths; it is a set of content decisions about what may break, stack or disappear.

CSS grid defines rows and columns, then places items into them. Unlike flex, it lets you size in two axes at once, which makes page layout, dashboards and card grids straightforward.

## Defining a grid

```css
.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}
```

`1fr` is a fraction of the **free space** after gaps and fixed tracks. `repeat(3, 1fr)` is three equal tracks. `minmax(240px, 1fr)` says "at least 240 px, then share the remainder" — the basis of the responsive card grid:

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}
```

`auto-fit` creates as many columns as fit and collapses empty ones; `auto-fill` keeps the empty tracks. With 1000 px and a 16 px gap, five 240 px tracks do not fit (5·240 + 4·16 = 1264), four do not either (4·240 + 3·16 = 1008), so three tracks of about 322 px. Change the viewport and the count changes — no media query needed.

## Placement

- `grid-column: 1 / 3` spans from line 1 to line 3 (two tracks).
- `grid-column: span 2` spans two tracks.
- Named lines and `grid-template-areas` make the layout readable:

```css
.page {
  display: grid;
  grid-template-areas:
    "header header"
    "sidebar main"
    "footer footer";
  grid-template-columns: 240px 1fr;
  gap: 24px;
}
.page > header { grid-area: header; }
.page > aside  { grid-area: sidebar; }
.page > main   { grid-area: main; }
.page > footer { grid-area: footer; }
```

Read the ASCII layout: it is the design. This is why grid replaced float layouts for page chrome.

`auto-rows` and `grid-auto-flow: dense` fill holes; use dense carefully, because it can reorder items visually.

## Responsive design: content first, breakpoints second

A breakpoint is where the design stops working, not where a device category begins. The method:

1. Start at the smallest width with a single column.
2. Widen until something looks wrong (a line too long, a card too narrow, a table cramped).
3. Add a `min-width` media query at that width and adjust.
4. Repeat.

That is **mobile-first**: base styles for narrow, `min-width` queries for wider. It produces less CSS and degrades better.

```css
.cards { grid-template-columns: 1fr; }

@media (min-width: 40rem) {
  .cards { grid-template-columns: repeat(2, 1fr); }
}

@media (min-width: 64rem) {
  .cards { grid-template-columns: repeat(3, 1fr); }
}
```

`rem` in a media query is relative to the **root font size set by the browser**, not your page's `html { font-size }` — which means a user who increases their default font gets larger breakpoints, which is usually what they want.

Range syntax makes the intent clear:

```css
@media (30rem <= width < 60rem) { … }
@media (prefers-color-scheme: dark) { … }
```

## Fluid sizing without breakpoints

```css
h1 { font-size: clamp(1.75rem, 1.2rem + 2.5vw, 3rem); }
```

`clamp(min, preferred, max)` scales with the viewport between two bounds. A little of this replaces a lot of font-size media queries — but overuse makes text unpredictable, so clamp the few display sizes and leave body text fixed.

## Images and media

```css
img { max-width: 100%; height: auto; display: block; }
```

- `display: block` removes the inline baseline gap under images.
- `srcset` and `sizes` let the browser choose a resolution; `loading="lazy"` defers offscreen images.
- `aspect-ratio: 16 / 9` reserves space before the image loads, preventing layout shift.
- `<picture>` with `<source media>` serves different crops, not just resolutions.

## Container queries

Media queries respond to the viewport; **container queries** respond to the component's container, which is the correct unit for a card that appears in a sidebar and in a main column.

```css
.card-wrap { container-type: inline-size; }

@container (min-width: 30rem) {
  .card { display: grid; grid-template-columns: 120px 1fr; }
}
```

If a component looks different in two places on the same page, container queries are the tool; media queries cannot express that.

:::box "Breakpoints that outlive the redesign"
Choose them from content: "the three-column card row collapses below 720 px" is a rule that survives a device change. "Breakpoint at 768 px because iPad" is folklore that will be wrong with the next phone.
:::

:::practice "One layout, three widths"
1. Build a card grid with `auto-fit` + `minmax(240px, 1fr)`. At 320, 768 and 1200 px, how many columns and what width?
2. Build the page layout with `grid-template-areas` and, at 40rem, collapse the sidebar under the main content. Keep the DOM order sensible for keyboard users.
3. Replace two font-size media queries with one `clamp()`. Check the extremes at 320 px and 1440 px.
4. Make a card component switch from stacked to horizontal with a container query, and show it in two different containers on the same page.
:::

Responsive layout is a sequence of decisions about content, written as a few rules. Grid gives you the two-dimensional tool; the discipline is choosing breakpoints where the content, not the device, says so.

:::resources
WATCH | Grid, breakpoints, and responsive layout — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+grid+breakpoints+responsive+layout | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
