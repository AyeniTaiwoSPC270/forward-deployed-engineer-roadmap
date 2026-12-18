# Chapter 2 — JSX, elements, and the render phase

JSX is not HTML and not a template language. It is a syntax for calling a function, and the compiler turns

```tsx
<InvoiceRow line={line} onRemove={remove} />
```

into

```ts
React.createElement(InvoiceRow, { line, onRemove: remove })
```

which produces a plain object:

```js
{ type: InvoiceRow, props: { line, onRemove: remove }, key: null }
```

That object is an **element**. It is a description, roughly forty bytes, and it is created before anything touches the DOM. This is why you can build an element conditionally, store it in an array, return `null` instead, and pass it around as a value: it is data.

## The three phases

React separates work that must be consistent from work that must be visible.

**Render.** React calls your components, top-down, and collects elements. This phase must be pure: no mutation of props, no writes to the DOM, no `localStorage`, no `fetch` side effects in the body. React may call a component more than once, may throw the result away, and in development runs some components twice on purpose. If your render function has a side effect, that side effect happens twice.

**Reconcile.** React compares the new element tree with the previous one. Same type in the same position means "update the existing instance"; different type means "throw it away and mount a new one". This is where state is preserved or destroyed.

**Commit.** React applies the accumulated changes to the DOM, then runs layout effects, then paints, then runs passive effects. Only here is the DOM real.

```tsx
function Badge({ count }: { count: number }) {
  document.title = `${count} unread`;   // wrong: runs during render
  return <span>{count}</span>;
}
```

That line runs on every render, possibly twice, and never as part of a commit. The honest version is an effect (chapter 8) or, better, a place outside React that owns the title.

## Expressions, not statements

Inside braces you may put an expression, not a statement. `{items.map(...)}` is fine; `{if (x) { ... }}` is not. `&&` is the usual conditional, with one famous trap:

```tsx
{count && <Badge count={count} />}
```

When `count` is `0`, this renders the string `0`, because `0 && x` is `0`. Use `count > 0 && ...` or a ternary. The same class of bug appears with empty strings. Ternary is never wrong; `&&` is a shortcut that assumes a boolean.

## Fragments and keys at the top level

A component returns one element. `<>...</>` is a fragment: it groups children without adding a DOM node. It can take a `key`, which matters when you return a list of fragments.

## The render is a tree, not a call stack you control

Component functions call each other only through elements. `InvoiceRow` does not call `InvoiceTotal`; it returns `<InvoiceTotal />` and React decides when to call it, with what, and whether to bother. That inversion is what allows batching, interruption and memoisation later. It also means a component cannot read another component's local state — by design.

:::box note "The one-sentence model"
Render produces a description, reconcile decides what is the same thing, commit writes bytes to the DOM. Every rule in this book is a consequence of one of those three sentences.
:::

:::resources
WATCH | Chapter 2 — JSX, elements, and the render phase — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+2+jsx+elements+render+phase | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
