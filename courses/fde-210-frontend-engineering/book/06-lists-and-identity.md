# Chapter 6 — Lists, keys, and why identity matters

Rendering a list is a `map`. The interesting part is the `key`, and the reason is that React's reconciliation compares children **by position** unless a key says otherwise.

```tsx
{invoices.map((invoice) => (
  <InvoiceRow key={invoice.id} invoice={invoice} />
))}
```

With keys, React matches the element whose key was `inv-2` last time with the element whose key is `inv-2` now, wherever it has moved to. Without a key, React matches the first child with the first child, and if you prepend an item, every row shifts down one position — and takes its state with it.

## The bug, concretely

A row contains an `<input>` holding a note. The list is `[A, B, C]`, the user types in A's input, then a new invoice is prepended.

- **No keys (index keys are the same thing):** position 0 was A, now it is New. React reuses the component instance at position 0 and changes its props. The typed note stays, now attached to New, and the rest shift. Every note is one row off.
- **Stable keys:** React sees a new key, mounts a new row at the top, and A keeps both its instance and its note.

The visible symptom is "the text jumped to the wrong row", but the cause is state attached to a position rather than a thing.

## What makes a key good

A key must be:

- **stable** across renders for the same entity,
- **unique** among siblings (not globally),
- **derived from the data**, not from the loop index.

`invoice.id` is right. `crypto.randomUUID()` in render is catastrophic: every render produces new keys, so every row unmounts and remounts, losing state and focus. `Math.random()` is the same bug with worse manners.

Index keys are acceptable only when the list is append-only, never reordered, never filtered, and items have no state. That is a narrow set of conditions, and "it is a static list" is the only one that survives review. If items can be inserted or deleted, use an id.

## Keys and component identity

Keys are not only for lists. They are React's mechanism for saying "this is a different thing, start over":

```tsx
<Editor key={invoice.id} invoice={invoice} />
```

Changing the key unmounts the old editor and mounts a new one: state reset, effects cleaned up, DOM replaced. That is the correct implementation of "switching invoices should discard the draft", and it is a single prop instead of an effect that copies props into state.

The same trick resets a form after submission: keep a `formVersion` number in state, increment it on success, and use it in the key.

## Rendering rules

1. `map` returns elements; do not forget the `key` on the outermost element of each item, and do not put a key on a fragment's children instead of the fragment.
2. Filter, sort and slice **before** mapping. Derived arrays belong in the render (chapter 5).
3. Never mutate the array you map. `items.sort()` sorts in place and mutates state; `[...items].sort()` does not.
4. An empty list is a state, not an absence: render "No invoices match this filter" rather than nothing, and make it a `<p>`, not a `div` with padding.

:::practice "Break it on purpose"
Build a list of three inputs with index keys, add a prepend button, type distinct notes, then prepend. Explain what you see using the words "position", "instance" and "state". Repeat with ids and confirm the difference.
:::

:::resources
WATCH | Chapter 6 — Lists, keys, and why identity matters — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+6+lists+keys+identity+matters | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
