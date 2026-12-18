# Chapter 5 — Derived state, reducers, and the single source of truth

The most common React bug is not a hook mistake. It is two pieces of state that are supposed to agree, drifting apart.

```tsx
const [invoices, setInvoices] = useState<Invoice[]>([]);
const [total, setTotal] = useState(0);        // derived, and now a second truth
```

Every handler must update both. The one that forgets — a delete, an import, an undo — leaves the footer wrong, and no type checker will notice, because both values have valid types. The fix is not discipline; it is deleting the second state.

```tsx
const total = invoices.reduce((sum, i) => sum + i.total, 0);
```

## Derive during render

If a value can be computed from props or state, compute it in the render. It cannot go stale, it costs one pass over an array whose length you already have, and there is nothing to keep in sync. This is not premature optimisation in reverse: recomputing a sum of fifty numbers per render is nanoseconds, and `useMemo` exists for when a measurement disagrees.

The same rule applies to filtered lists, counts, "is this form dirty", and validation results:

```tsx
const visible = invoices.filter((i) => i.status === filter);
const unpaid = invoices.reduce((n, i) => (i.status === "open" ? n + 1 : n), 0);
```

## When state genuinely is separate

Some values cannot be derived because they are *inputs*, not functions of inputs: the current filter, the text in an input, the id of the selected row, the fact that a dialog is open. Those are state. The test is a question: **if I threw this value away, could I compute it again from the other state and props?** If yes, it should not be state.

There is a second category: values that are derived but expensive, or derived and needed by an effect. Those get memoised (chapter 12), not duplicated.

## useReducer: when one event changes several fields

A line-item editor has a shape problem: quantity, price, discount and the computed line total move together, and the invariants between them are the interesting part.

```tsx
type State = { qty: number; price: number; discount: number };
type Action =
  | { type: "qty"; value: number }
  | { type: "price"; value: number }
  | { type: "discount"; value: number }
  | { type: "reset"; state: State };

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case "qty":
      return { ...state, qty: Math.max(1, Math.floor(action.value)) };
    case "price":
      return { ...state, price: Math.max(0, action.value) };
    case "discount":
      return { ...state, discount: Math.min(1, Math.max(0, action.value)) };
    case "reset":
      return action.state;
  }
}
```

Three things improve immediately. The transition rules live in one pure function that can be tested without React. The set of legal events is a closed union, so adding one produces a compile error everywhere it must be handled. And the component's handlers become one line each: `dispatch({ type: "qty", value: n })`.

`useReducer` is not "advanced `useState`". It is the right tool when the *transitions* are the domain logic and the component is just a view of them. A form with five independent fields is not that; a workflow with states and guards is.

## Lifting, not duplicating

When two siblings need the same value, move it to the parent and pass it down (chapter 3). When a child needs to reset because a prop changed, prefer a `key` over a `useEffect` that copies props into state:

```tsx
<Editor key={invoice.id} invoice={invoice} />
```

The key change destroys and remounts the editor, which is exactly "start fresh for a different invoice", with no effect, no render pass where the old draft is visible, and no dependency array to get wrong. The anti-pattern it replaces is:

```tsx
useEffect(() => setDraft(invoice), [invoice]);   // one frame of the old invoice
```

That effect runs *after* the render that already showed stale data. If the requirement is "reset when the id changes", the requirement is a key.

:::box warning "The duplicate-state smell"
Two `useState` calls whose values must move together, a `useEffect` whose body is mostly setters, or a prop copied into state. All three mean the same thing: one fact is stored twice.
:::

:::resources
WATCH | Chapter 5 — Derived state, reducers, and the single source of truth — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+5+derived+state+reducers+single+source+truth | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
