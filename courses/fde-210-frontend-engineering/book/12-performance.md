# Chapter 12 — Re-renders, memoisation, and measuring first

Most React performance work is wasted, and the waste has a shape: a developer adds `memo`, `useMemo` and `useCallback` everywhere, the app is not faster, and the code is now harder to change. The rule for this chapter is one sentence: **measure, then change one thing, then measure again.**

## What a re-render costs

A re-render calls your component function and diffs its output. That is cheap. It becomes expensive when:

- the component renders a large tree,
- the render does real computation (sorting 10,000 rows, parsing),
- the render creates new objects/functions that force children to re-render,
- the render causes a layout read (`getBoundingClientRect`) or a DOM write.

So the first question is never "how do I memoise this?" but "what is actually slow?" Use the React DevTools Profiler: record an interaction, look at the flame graph, and find the component with the largest self time or the largest number of commits. If nothing is above a frame (16 ms), stop.

## The three tools

**`React.memo(Component)`** skips re-rendering when props are shallow-equal. It only helps if the parent re-renders often *and* the props are stable.

**`useMemo(fn, deps)`** caches a computed value across renders. It helps when the computation is expensive or the value's identity matters (a dependency of another hook, or a prop to a memoised child).

**`useCallback(fn, deps)`** caches a function's identity. It exists almost entirely to keep `memo` children from re-rendering, or to satisfy a dependency array.

They compose into a contract, and the contract is all-or-nothing:

```tsx
const Row = memo(function Row({ invoice, onSelect }: RowProps) { ... });

// parent
const handleSelect = useCallback((id: string) => setSelected(id), []);
```

If the parent passes `onSelect={(id) => setSelected(id)}`, `memo` is defeated: a new function every render. That is why `useCallback` and `memo` appear together, and why adding `memo` alone is often a no-op.

## Why "wrap everything" backfires

- `useMemo` has a cost: storing dependencies and comparing them. For `a + b`, it is slower than the addition.
- `memo` adds a comparison per render and hides real prop changes behind shallow equality, which bites when a prop is a mutated object.
- Memoised callbacks with incomplete dependencies are stale closures with a performance veneer.
- The code becomes about the cache, not the behaviour.

## What actually makes apps fast

In order of impact for the kind of app this course builds:

1. **Render less.** Split state so a keystroke in a search box does not re-render the invoice table (move the input's state down, or the table's data up).
2. **Send less.** Paginate, virtualise long lists, do not ship a 400 KB chart library for one sparkline.
3. **Do less in render.** Move sorting and filtering to the server, or memoise the one expensive computation and leave the rest alone.
4. **Defer non-critical work.** `useDeferredValue` for a filter over a large list, `startTransition` for navigation that can lag.
5. **Then** memoise the specific components the profiler named.

## The measurement discipline

Write it down before changing code:

```
Interaction: typing in the search box
Before: 14 commits, 220 ms total, InvoiceTable self 180 ms
Change: move query state into SearchBox, memoise filtered rows
After: 2 commits, 24 ms, InvoiceTable self 6 ms
```

A performance claim without these four lines is a guess. The labs make you produce them.

:::box warning "The memo trap"
`useMemo(() => items.filter(...), [items, query])` where `items` is recreated by the parent every render is a cache that never hits. Fix the identity at the source; do not add a second memo.
:::

:::resources
WATCH | Chapter 12 — Re-renders, memoisation, and measuring first — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+12+re+renders+memoisation+measuring+first | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
