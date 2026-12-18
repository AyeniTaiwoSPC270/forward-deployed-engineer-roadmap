# FDE-210 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> Types must be valid, output must be exact, and the reason must name the mechanism. "Because React" earns nothing.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** An element is a plain object describing UI (`type`, `props`, `key`); a DOM node is a live object owned by the browser with layout and event behaviour. Elements are cheap, immutable descriptions; nodes are the result of committing them. One mark each.

**A2 (2).** React may call a component more than once and discard the result, so a side effect happens more often than the UI suggests; it also makes the output depend on something the diff cannot see. Concrete failure: setting `document.title` in render runs twice under StrictMode, or a `fetch` in render fires per render and races itself. One mark for the reason, one for a real consequence.

**A3 (2).** Each call closes over the same `count` from this render (say `0`), and each schedules the state to `1`. React batches them; the next render sees `1`, not `3`. The fix is the functional updater, which queues three increments. One mark for the shared snapshot, one for the updater.

**A4 (2).** A key tells React which element in the new list is the *same thing* as one in the previous list, so its instance and state are preserved across moves. The index changes when items are inserted, removed or reordered, so state follows a position instead of an entity. One mark each.

**A5 (2).** The input is read-only: typing shows nothing, because React re-renders the value it holds. React warns that a field with `value` but no `onChange` (or `readOnly`) is read-only. One mark for behaviour, one for the warning.

**A6 (2).** (i) The parent re-renders with the same props, and (ii) the props are shallow-equal to the previous render — which usually requires the parent to pass stable references. If either fails, `memo` does nothing. 1 mark each; "when props don't change" alone earns 1.

**A7 (2).** The dependency comparison is `Object.is` per element. An object literal is a new reference on every render, so the comparison always fails. Fix by depending on primitives or memoising the object where it is created. One mark for reference equality, one for the fix.

**A8 (2).** `fetch` rejects only on network failure; a 404 or 500 is a resolved response. The client must check `response.ok` (or `status`) and throw/return an error state itself, or `.json()` on an HTML error page produces a misleading parse error. One mark each.

**A9 (2).** When the *transitions* are the domain logic: several fields move together under invariants, and the set of legal events is a closed union. The criterion is "the reducer can be tested without React and its actions describe what happened". "When there are many fields" earns 0.

**A10 (2).** It preserves a function's identity across renders. It is almost always paired with `React.memo` (or a dependency array), because identity only matters to a consumer that compares props or dependencies. One mark each.

## Section B — Read the code (30 marks)

**B1 (8).**

1. (4) `count = 0` renders the **string `0`**: `0 && x` evaluates to `0`, and React renders numbers. The list renders two `<Row>` elements but React warns (in development) that each child lacks a key. 2 marks each.
2. (4) `{count > 0 && <Badge count={count} />}` (or a ternary), and `items.map((i) => <Row key={i.id} item={i} />)`. Full marks require the `key` in the second fix.

**B2 (8).**

- **Bug 1 (4):** the effect has `[]` but reads `query` and `invoices`, so it runs once with the initial empty query and never updates. Fix: derive `results` in render — `const results = invoices.filter((i) => i.id.includes(query))` — and delete the state and the effect. (Using the effect with `[invoices, query]` also works but is the inferior fix: it renders stale results for a frame.) 2 marks for the diagnosis, 2 for a fix that eliminates the stale read.
- **Bug 2 (4):** `clear()` sets `results` to `invoices` without filtering, so it disagrees with the query (now `""`) and with the derivation. Once `results` is derived, `clear` only needs `setQuery("")`. 2 marks for the inconsistency, 2 for removing the duplicate state.

**B3 (7).** Click invoice A (slow response), then B (fast). B's response renders B; A's response arrives later and calls `setInvoice` with A, so the detail pane shows A while the route still says B. (4) Guards: (i) cancel or ignore the previous request — an `AbortController` and/or an `alive` flag set false in cleanup — and (ii) ignore `AbortError` rather than rendering it as a failure. (3, split 2 + 1.)

**B4 (7).**

1. (3) `visible` recomputes when `items` changes by reference. Because `items` comes from `useState`, that means when `setItems` is called with a new array. A re-render with the same `items` reference reuses the memo.
2. (4) If the parent re-creates `items` on every render, the memo never hits: each render has a new dependency, so the filter runs every time and the memo is pure overhead. The fix belongs at the source — stabilise `items` (state, `useMemo` in the owner, or pass a stable reference) — not in a second memo here. 2 marks for "never hits", 2 for fixing identity at the source.

## Section C — Diagnose (25 marks)

**C1 (8).** With `key={index}`, the row that was at index 0 was A and is now the new invoice. React matches by key `0`, so it reuses the same instance, changes its `invoice` prop, and the typed text stays with the position — every note is one row off, and the last row's state is discarded. Fix: `key={invoice.id}`. Mechanism 4, symptom 2, fix 2.

**C2 (9).**

1. **No cleanup (3):** the interval is never cleared, so it keeps ticking after unmount (and doubles under StrictMode). Fix: `return () => clearInterval(id);`.
2. **Stale closure (3):** the effect closes over the first render's `count`, so the title is always `0 items` (or the mount value) regardless of ticks. Fix: derive the title in a separate effect with `[count]`, or update the title where the state changes.
3. **Empty deps with a read value (3):** `count` is read but not declared; adding it to this effect's deps would recreate the interval on every tick. Fix: split the effects — one for the interval, one for the title. A student who only adds `[count]` to the single effect loses the third mark: the interval then resets every second.

**C3 (8).** Fixes: (i) invalidate the list query/cache after a successful save so it refetches; (ii) optimistically insert the returned invoice into the cached list (or update local state with the server's response), then revalidate. 3 marks each. Which first: invalidation, because it is correct by construction and cannot show an entity the server rejected; optimistic insertion needs rollback and id reconciliation. 2 marks for a reasoned choice (either is defensible if the reason is about correctness/consistency).

## Section D — Write code (25 marks)

**D1 (9).**

```tsx
function useDebounced<T>(value: T, ms: number): T {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), ms);
    return () => clearTimeout(id);
  }, [value, ms]);

  return debounced;
}
```

Marks: state initialised to `value` (2); effect with `[value, ms]` (2); cleanup clears the timer (3); returns the debounced value (2). A version that debounces the setter instead of the value is acceptable only if the signature matches.

**D2 (8).**

```tsx
function useInvoiceSearch(invoices: Invoice[]) {
  const [query, setQuery] = useState("");
  const results = useMemo(
    () => invoices.filter((i) => i.id.toLowerCase().includes(query.toLowerCase())),
    [invoices, query],
  );
  return { query, setQuery, results };
}
```

Marks: query state and setter returned (2); `results` derived, not stored (3); case-insensitive match (2); memo dependencies correct (1).

**D3 (8).**

```tsx
function StatusFilter({ status, onChange }: {
  status: Status | "all";
  onChange: (next: Status | "all") => void;
}) {
  const options: Array<Status | "all"> = ["all", "open", "paid", "void"];
  return (
    <fieldset>
      <legend>Status</legend>
      {options.map((option) => (
        <label key={option}>
          <input
            type="radio"
            name="status"
            value={option}
            checked={status === option}
            onChange={() => onChange(option)}
          />
          {option === "all" ? "All" : option[0].toUpperCase() + option.slice(1)}
        </label>
      ))}
    </fieldset>
  );
}
```

Marks: `fieldset`/`legend` labelled group (2); four options with stable keys and a controlled `checked` (3); `onChange` receives the option typed as `Status | "all"` (2); each input inside its label so the text is the accessible name (1).

## Section E — Judgement (0 marks)

Look for: ask for a profile first (an interaction, a flame graph, a before/after number); expect most of the `memo`/`useCallback` to disappear once the real cause is fixed (state placed too high, an unmemoised object at the source, a huge list rendered eagerly); and expect the remaining memoisation to be confined to the components the profile named.
