# Chapter 1 — Why components, and what React promises

A user interface is a function of state. Given the same data, it should look the same; given new data, it should change in exactly the places the data changed. Every framework is an argument about how to make that true cheaply.

The browser's own model is imperative. You find a node, you set `textContent`, you add a class, you remove a row. That model is fast and completely unconstrained: after a hundred event handlers, the DOM is whatever the sum of those handlers left behind, and nothing in the system can tell you what it *should* be. Bugs of the form "the badge says 3 but the table has 4 rows" are not logic errors; they are two writers disagreeing.

React's promise is smaller and stranger than "make it fast". It says: **describe the UI you want for the current state, and I will make the DOM match.** You write a function from data to description. React runs it, compares the description with the previous one, and applies the difference. The expensive, error-prone part — keeping the DOM in sync — becomes the runtime's job.

## A component is a function

```tsx
function InvoiceTotal({ lines }: { lines: Line[] }) {
  const total = lines.reduce((sum, line) => sum + line.price * line.qty, 0);
  return <p className="total">{formatMoney(total)}</p>;
}
```

Three things are true of this function and worth naming, because every later chapter depends on them:

1. **It is pure with respect to its inputs.** Same `lines`, same output. No reading a global, no `Date.now()` in the markup, no mutation of `lines`.
2. **It returns a description, not DOM.** The `<p>` is an object — a plain one — not an element in the document. Nothing has been rendered yet.
3. **It will run many times.** On every relevant state change, not once at mount. Code that assumes "this runs once" is the source of most React bugs.

## What React does not promise

React does not make your application fast. It makes the *correct* version cheap to write, then gives you tools to make it fast when a measurement says you must. It does not eliminate state; it moves state into a smaller number of places where it can be reasoned about. It does not know your data; every hard question about caching, invalidation and identity is still yours.

The virtual DOM is not magic and not even the interesting part. The interesting part is the **reconciliation** rule: React assumes that two descriptions of the same type in the same position represent the same piece of UI, and it preserves that component's state. When that assumption is wrong — a list reordered without keys, a component swapped for another type — state follows the position, not the data. Chapter 6 is entirely about that sentence.

## The invoice application

Every chapter builds one screen of a small invoice app: a list, a detail view, a line-item editor, a status filter, and a totals footer. It is deliberately unglamorous. The point is not the app; it is that each chapter's rule shows up as a bug you can reproduce in it.

:::practice "Twenty minutes"
Open the React docs' "Thinking in React" page and write, in your own words, the difference between "the DOM is the source of truth" and "state is the source of truth". Then find one bug in a codebase you have written where two places wrote the same DOM node.
:::

The rest of this book is one long answer to a single question: *what is the description, and when does it become the DOM?*

:::resources
WATCH | Chapter 1 — Why components, and what React promises — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+1+components+react+promises | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
