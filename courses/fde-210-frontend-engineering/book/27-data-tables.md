# Tables: the hardest ordinary component

> Every internal tool is 80% tables. They are also where sorting, filtering, selection, pagination, keyboard navigation and accessibility all intersect, which is why hand-rolled ones rot.

## Server-side or client-side

Decide first, because it changes everything.

**Client-side**: fetch all rows and sort, filter, and page in the browser. Fine under a few thousand rows, instant interaction, no request per keystroke.

**Server-side**: the server sorts, filters, and pages. Necessary for large datasets, and the only option when the data changes often.

```ts
const query = { page, pageSize, sort: "createdAt", dir: "desc", status, q };
```

Server-side means every interaction is a request, so debounce text filters, show a pending state that does not blank the previous rows, and keep the query in the URL.

## The URL is the table state

Sort, filter, page, and search belong in search params, so a view can be shared and the back button behaves.

```ts
const [params, setParams] = useSearchParams();
const page = Number(params.get("page") ?? 1);
const sort = params.get("sort") ?? "createdAt";
const dir = params.get("dir") === "asc" ? "asc" : "desc";
```

Reset the page when a filter or sort changes. That one line prevents "no results" on a filtered page 7.

## Sorting semantics

- **Three states or two?** Two (asc, desc) is simpler; a third "unsorted" is sometimes needed to return to the server default.
- **`aria-sort`** on the header cell tells screen readers the current order: `ascending`, `descending`, `none`. Without it, sorting is invisible to a screen reader.
- **Stable sorts**: tie-break by id, or pagination duplicates rows.
- **Type-aware comparison**: strings sort lexically, dates and numbers do not. `"10" < "9"` is true as a string.

```ts
rows.sort((a, b) => compare(a[key], b[key]) * (dir === "asc" ? 1 : -1) || a.id.localeCompare(b.id));
```

## Selection

- **A header checkbox** selects the current page, with an indeterminate state when some are selected.
- **Selection survives paging** only if the user expects it; if it does, keep ids in a set, not row objects.
- **Bulk actions** need a count and a confirmation, and must be disabled while running.
- **Clear selection** on filter change, or the user acts on invisible rows.

```tsx
const allOnPage = rows.every(r => selected.has(r.id));
<input type="checkbox" checked={allOnPage} ref={el => { if (el) el.indeterminate = some && !allOnPage; }} />
```

That indeterminate line is the detail everyone forgets.

## Columns and layout

- **Fixed table layout** with explicit widths, or columns jump when content loads.
- **Truncation** with `title` or a tooltip, never a silent cut.
- **Sticky header** for long lists: `position: sticky; top: 0` inside a scroll container.
- **Numeric columns right-aligned** with tabular figures (`font-variant-numeric: tabular-nums`) so digits line up.
- **Row height consistent**, and density options if the audience is power users.

```css
.table { width: 100%; table-layout: fixed; border-collapse: collapse; }
.table td.num { text-align: right; font-variant-numeric: tabular-nums; }
```

## Empty, loading, and error

Four states again, and the empty state needs to distinguish "no data at all" from "no data for this filter", because the actions differ: create versus clear the filter.

```tsx
if (isPending && !rows.length) return <TableSkeleton rows={pageSize} />;
if (error) return <ErrorState onRetry={refetch} />;
if (!rows.length) return filtered ? <NoMatches onClear={clear} /> : <Empty onCreate={...} />;
```

Keep the previous rows visible during a refetch, dimmed, rather than replacing them with a spinner. The table stops flickering and the user keeps their place.

## Virtualisation

At a few thousand rendered rows, the browser struggles. Virtualisation renders only the visible window.

```tsx
const virtualizer = useVirtualizer({
  count: rows.length,
  getScrollElement: () => ref.current,
  estimateSize: () => 44,
  overscan: 8,
});
```

Constraints: fixed or measurable row heights, and `role="row"`/`aria-rowcount` maintained manually, because virtualised rows break the accessibility tree if done carelessly. Prefer server-side pagination unless the UX genuinely needs one long scroll.

## Keyboard and accessibility

A data grid is a composite widget with real expectations.

- **`role="grid"`** (or a native `<table>` for read-only data) with `aria-rowcount` and `aria-colcount`.
- **Arrow keys** move between cells, Home/End to the row edges, PageUp/PageDown by page.
- **Enter** activates the row action.
- **Focus visible** on the focused cell, not the whole table.
- **Headers are `<th scope="col">`**, so a screen reader announces the column with each cell.
- **Row actions** must be reachable without a mouse; a hover-only action menu is inaccessible.

If that is a lot, it is: a native `<table>` with sortable `<th>` buttons covers read-only tables and is accessible for free. Reach for `role="grid"` only when cells are editable.

## Row actions and detail

- **The whole row clickable** needs a real link inside it (the id) for keyboard and middle-click, with the row click as an enhancement.
- **A row menu** should open on click and on Enter, and close on Escape.
- **Detail as a panel or a route**: a route is shareable and survives refresh. Prefer it.

## Column configuration

Once a table has twelve columns, users want to hide some. Persist the choice per user, not in `localStorage` per browser, and keep a required minimum (the identity column).

```ts
const visible = columns.filter(c => prefs.visible.includes(c.key) || c.required);
```

## A checklist

- Sort, filter, page, and search are in the URL, and changing a filter resets the page.
- `aria-sort` and `<th scope="col">` are present; the header checkbox shows indeterminate.
- Loading keeps previous rows visible; empty distinguishes no-data from no-matches.
- Numeric columns are right-aligned with tabular figures.
- Row actions work without a mouse.

:::practice "Build a table properly"
1. Implement server-side sort, filter, and pagination with the query in the URL.
2. Add `aria-sort` and header buttons for keyboard sorting.
3. Add selection with an indeterminate header checkbox and a bulk action.
4. Keep previous rows visible during refetch and add a skeleton for the first load.
5. Split the empty state into no-data and no-matches.
6. Run a keyboard-only pass: sort, filter, select, and open a row.
:::

:::resources
WATCH | Tables: the hardest ordinary component — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+tables+hardest+ordinary+component | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Table state lives in the URL, and a filter change resets pagination.
- Sorting is announced with `aria-sort`, and headers use `scope="col"`.
- Loading, empty, and error states are distinct, and no action requires hover.
:::
