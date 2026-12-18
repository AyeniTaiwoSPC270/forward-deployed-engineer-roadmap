# FDE-220 · Answer Key

## `Q1` (10 × 1)

1. State change in it or a parent; props change; context it reads changes. (Also: parent re-render, unless memoised.)
2. Derived values cannot drift out of sync, and there is one source of truth. Extra state means extra bugs.
3. No dependency array → runs after every render, and it sets state → infinite render loop.
4. Before the effect runs again, and on unmount.
5. The key tells React which element is which across renders so it can preserve DOM and state. An index changes when the list is reordered or filtered, so state attaches to the wrong row.
6. Controlled: the value comes from React state and every keystroke goes through `onChange`. Uncontrolled: the DOM holds the value, read via a ref or `FormData`.
7. One — React bails out if the value is identical (`Object.is`).
8. Moving state to the closest common parent so two siblings can share it.
9. The first passes a function; the second calls it during render, returns `undefined`, and calls it on every render.
10. A state update after unmount (warning/leak in older React) and a race where an older response overwrites a newer one. Fix with an `AbortController` and/or an ignore flag in cleanup.

## `Q2` (8 × 1.25)

1. `any` disables checking; `unknown` is a value you must narrow before use. `unknown` is safe at boundaries.
2. Exhaustiveness: the compiler can warn about an unhandled variant, and adding a variant surfaces every place that needs updating.
3. `function first<T>(items: T[]): T | undefined { return items[0]; }`
4. It infers the narrowest literal types (readonly where applicable) instead of widening to `string`.
5. A cast is a lie the compiler cannot check; at runtime the data may not match, so validation must happen at the boundary (zod) and produce a typed value.
6. A union whose members each carry a literal tag used to narrow:
   `type Result = { ok: true; data: Ticket } | { ok: false; error: ApiError };`
7. `satisfies` checks conformance against a type while keeping the narrower inferred type — you get both validation and precise inference.
8. `!` asserts non-null without evidence; when the assumption breaks you get a runtime error at a distance from the cause. Handle the null case instead.

---

## `E1` (15)

1. **(5)** Key by index; mechanism: React reuses the DOM node for the new item at that index, so the input keeps the old value. Fix: `key={ticket.id}`.
2. **(5)** Missing dependency (usually an object or function recreated each render) → effect runs, sets state, re-renders, runs again. Fix: stabilise with `useMemo`/`useCallback`/`useRef`, or remove the effect and derive the value.
3. **(5)** The interval callback closes over the render-time value and never sees updates. Fix: a ref holding the latest value, or include the value and re-create the interval (with cleanup).

Full marks require the mechanism, not just the code change.
