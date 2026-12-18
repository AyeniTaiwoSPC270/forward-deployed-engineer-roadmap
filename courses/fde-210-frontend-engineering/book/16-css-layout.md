# Layout: why it looks wrong

> Most "the design is broken" bugs are one of five layout misunderstandings: flow, flex, grid, positioning, or the box model. Learn those five and the rest is detail.

## The box model, once

Every element is a content box, plus padding, border, and margin.

```css
.card {
  box-sizing: border-box;   /* width includes padding and border */
  width: 320px;
  padding: 16px;
  border: 1px solid #d7dbe0;
  margin: 12px;
}
```

Without `border-box`, `width: 320px` plus 32 px of padding is 352 px wide, and nothing lines up with the design. Set `box-sizing: border-box` globally:

```css
*, *::before, *::after { box-sizing: border-box; }
```

**Margin collapse** is the second surprise: vertical margins between block siblings collapse to the larger, so a 24 px and a 16 px margin produce 24 px, not 40. Inside flex and grid containers, margins do not collapse.

## Normal flow

Block elements stack vertically; inline elements flow along the text baseline. That is the default, and most layout is choosing one of the three tools that override it.

## Flexbox: one dimension

Flex lays out children along one axis.

```css
.toolbar { display: flex; align-items: center; gap: 12px; }
.toolbar .spacer { margin-left: auto; }   /* pushes the rest right */
```

The properties that matter:

- **`justify-content`**: distribution along the main axis.
- **`align-items`**: alignment on the cross axis.
- **`gap`**: spacing, better than margins because it does not add outer space.
- **`flex: 1 1 0`**: grow, shrink, base size. `flex: 1` on one child makes it fill the remaining space.

The classic bug: `flex: 1` on a child containing long text with `min-width: auto` prevents shrinking below the content width, so the layout overflows. Fix with `min-width: 0` on the flexible child.

```css
.sidebar { display: flex; }
.sidebar .main { flex: 1; min-width: 0; }   /* allows text truncation */
```

## Grid: two dimensions

Grid lays out rows and columns, and it is the right tool for page structure and card galleries.

```css
.page {
  display: grid;
  grid-template-columns: 240px 1fr;
  grid-template-rows: auto 1fr;
  grid-template-areas:
    "sidebar header"
    "sidebar main";
  min-height: 100vh;
}
```

`fr` units distribute free space; `minmax(0, 1fr)` prevents the same overflow problem as flex. `auto-fit` with `minmax` gives a responsive gallery with no media query:

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}
```

That single rule replaces most breakpoint-specific grid code, and it is the most useful line of CSS in this chapter.

## Positioning

`position: static` is the default. The other values take an element out of flow.

- **relative**: stays in flow, offsets visually, and establishes a containing block for absolute children.
- **absolute**: positioned against the nearest positioned ancestor. Requires a `position: relative` parent, or it escapes to the page.
- **fixed**: against the viewport.
- **sticky**: relative until a threshold, then fixed within its container.

```css
.header { position: sticky; top: 0; z-index: 10; }
```

Sticky fails silently when an ancestor has `overflow: hidden` or `overflow: auto` — a very common bug with a scroll container.

## Stacking contexts

`z-index` only works within a stacking context, and new contexts are created by `position` with `z-index`, `transform`, `filter`, `opacity < 1`, `will-change`, and `isolation: isolate`.

The symptom: a modal with `z-index: 9999` renders behind a header with `z-index: 10`, because the modal is inside a stacking context with a lower value.

The fix: render modals into a portal at the document root, and use a small, documented scale of z-index values (0, 10, 20, 30, 40) rather than fighting with 9999.

## Units

- **rem**: relative to root font size; use for typography and spacing so user font-size preferences work.
- **px**: borders, hairlines, and anything that should not scale.
- **%**: relative to the parent, useful for widths.
- **vh/vw**: viewport; `100vh` on mobile includes the browser chrome, which causes a scroll. Use `100dvh` (dynamic viewport height) where supported.
- **em**: relative to the element's own font size; useful for component-local spacing that scales with text.

A working default: `rem` for spacing and type, `px` for borders, `%` or `fr` for layout, `dvh` for full-height screens.

## Responsive without breakpoints everywhere

Mobile-first means base styles for small screens, then `min-width` media queries that add complexity.

```css
.grid { display: grid; gap: 12px; grid-template-columns: 1fr; }
@media (min-width: 640px) { .grid { grid-template-columns: repeat(2, 1fr); } }
@media (min-width: 1024px) { .grid { grid-template-columns: repeat(3, 1fr); } }
```

Container queries are the better tool when a component's layout depends on its container, not the viewport:

```css
.card-wrap { container-type: inline-size; }
@container (min-width: 400px) { .card { display: flex; } }
```

That makes a card adapt in a sidebar and a main column without knowing the viewport.

## Typography that reads

- **Line length**: 60–75 characters. `max-width: 65ch` on prose.
- **Line height**: 1.5–1.7 for body, 1.1–1.3 for headings.
- **Scale**: a consistent ratio (1.2 or 1.25) between levels, not arbitrary sizes.
- **Contrast**: 4.5:1 for body text, 3:1 for large text. This is also the WCAG requirement.
- **Fluid type**: `clamp(1rem, 2.5vw, 1.25rem)` avoids a dozen breakpoints for headings.

```css
:root {
  --text-base: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
  --space-3: 0.75rem;
}
```

## Utility CSS, and when it helps

Tailwind-style utilities trade semantic class names for composition in markup. They are fast for teams that know the scale, and unreadable for anyone who does not have the config open.

The rules that make them work: a defined spacing and colour scale (no arbitrary values in the markup), components extracted when a pattern repeats three times, and a `cn` helper for conditional classes.

The failure mode: 40-class strings duplicated across files, with no component boundary, so a design change is a search-and-replace.

## Debugging a layout

Four steps.

1. **Outline everything**: `* { outline: 1px solid red; }` shows the boxes.
2. **Check the computed styles** in devtools, especially `width`, `min-width`, `overflow`, and `position` on ancestors.
3. **Look for the overflow**: which element is wider than its container, and why (`min-width: auto`, a fixed width, a long unbreakable string).
4. **Simplify**: delete rules until the layout behaves, then add back the ones that matter.

The third step explains most "it overflows on mobile" reports: a flex or grid child without `min-width: 0`, or a table with a fixed width.

:::practice "Build three layouts"
1. A sticky header plus a two-column page using grid areas.
2. A toolbar with flex, a spacer, and a `min-width: 0` truncating label.
3. A responsive card grid with `auto-fit` and no media queries.
4. A modal in a portal that renders above a sticky header.
5. A prose column at 65ch with a 1.5 line height and a fluid heading scale.
6. Debug an intentional overflow with the outline trick and `min-width: 0`.
:::

:::resources
WATCH | Layout: why it looks wrong — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+layout+looks+wrong | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- `border-box` is global, and spacing uses a defined scale.
- Layout uses flex for one axis, grid for two, and `minmax(0, 1fr)` where content should shrink.
- Modals render in a portal, and z-index values come from a small documented scale.
:::
