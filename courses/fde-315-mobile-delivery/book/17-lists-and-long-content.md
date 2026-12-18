# Lists and long content

> A list is the most common screen in a mobile app and the most common source of jank. Treat it as a component with a contract, not a loop in JSX.

## Virtualisation is not optional

`FlatList` and its relatives render a window of items and recycle views. Mapping over 500 items does not: it mounts 500 views, allocates memory, and takes seconds.

Use the right list:

- **`FlatList`** for a homogeneous list.
- **`SectionList`** for grouped rows with sticky headers.
- **`FlashList`** for very long or variable-height lists; it recycles and is faster in practice, at the cost of an extra dependency.
- Avoid a `ScrollView` around a mapped list; it renders everything.

## The props that decide performance

A small set of props determines whether the list is smooth:

```tsx
<FlatList
  data={rows}
  keyExtractor={(r) => r.id}
  renderItem={renderRow}          // defined outside the component
  getItemLayout={getItemLayout}   // fixed heights only
  initialNumToRender={12}
  maxToRenderPerBatch={8}
  windowSize={7}
  removeClippedSubviews
  onEndReachedThreshold={0.5}
  onEndReached={loadMore}
/>
```

- **`keyExtractor`** must return a stable id. Index keys break reordering, deletion, and animations.
- **`getItemLayout`** removes measurement work, but only if heights are truly fixed.
- **`windowSize`** trades memory for blank space; smaller is smoother on weak devices, with a risk of visible gaps.
- **`removeClippedSubviews`** helps on Android; test it, because it can break absolute positioning.
- **`initialNumToRender`** should fill roughly one screen.

## Row components

A row should be cheap and pure:

- Memoise it with `React.memo` and give it primitive props.
- Avoid inline styles and inline callbacks; hoist them or use a stable handler with the id.
- Keep the row's own state minimal; a checkbox in the row is fine, a network call is not.
- Precompute display strings (dates, currency) at load time, not in render.
- Do not nest a virtualised list inside a row.

A useful pattern: the row receives the id and reads its own slice from a store with a selector, so the parent does not re-render every row when one changes.

## Pagination and offline

Lists pair with sync, and the pairing has rules:

- **Page locally first.** Query SQLite with `limit` and `offset`, and show results immediately.
- **Load from the server when the local page is exhausted**, then write to SQLite and re-query.
- **Do not double-fetch** when the user scrolls fast; guard `onEndReached` with a loading flag.
- **Preserve scroll position** when new items arrive at the top; otherwise the list jumps under the user's thumb.

Infinite scroll offline is honest only if the UI says "showing 50 of the 120 saved". A spinner that never ends is a bug.

## Search and filter on the device

Local search is a feature users notice, and SQLite handles it well:

```sql
select * from inspections
 where deleted_at is null
   and (notes like '%' || ?1 || '%' or site_name like '%' || ?1 || '%')
 order by updated_at desc limit 50;
```

- Debounce input at 200–300 ms.
- Use an index on the filtered columns; add a full-text table (`fts5`) if search matters.
- Show the result count.
- Never run a query that scans the whole table on every keystroke on a large dataset.

## Accessibility of long lists

- Give each row a meaningful accessibility label, not a concatenation of every field.
- Keep the row's tap target at least 44×44 points.
- Announce list changes ("3 new inspections") for screen reader users.
- Make sure focus does not jump when the list updates.

## Long content: forms, documents, detail screens

The same principle applies outside lists:

- **Long forms**: split into steps, keep state in one store, validate on blur. Do not render 80 fields at once if half are hidden.
- **Documents**: render text in chunks; a single 200-page text node is slow to lay out.
- **Detail screens**: load the header from local data immediately, and defer heavy sections (photos, maps, history) until visible.

A useful rule: no screen should do more than about 30 ms of JavaScript work before the first frame.

:::practice "Make a list fast"
1. Render 500 rows and record scroll performance on a real device.
2. Add `keyExtractor`, hoist `renderItem`, memoise the row, and measure again.
3. Add local pagination with a guard against double-fetch.
4. Add debounced local search over one column, with a count.
5. Add an accessibility label per row and test with a screen reader.
:::

:::resources
WATCH | Lists and long content — virtualisation, memoisation, and pagination (search: react native flatlist performance optimization flashlist) | https://www.youtube.com/results?search_query=react+native+flatlist+performance+optimization+flashlist | list the props that matter
READ | React Native documentation, "Optimizing FlatList configuration" | — | apply three of them
:::

:::checklist
- Lists are virtualised, with stable keys and hoisted render functions.
- Rows are memoised and receive primitive props where possible.
- Pagination reads local data first and guards against double fetches.
- Search is debounced and indexed for the dataset size.
- Rows have usable accessibility labels and tap targets.
