# Chapter 8 — Effects: synchronising with the outside world

An effect is not a lifecycle hook. It is a **synchronisation** instruction: "this piece of the outside world — the document title, a subscription, a socket, a timer — should match this state, and here is how to start and stop matching it."

```tsx
useEffect(() => {
  const id = setInterval(() => setNow(new Date()), 1000);
  return () => clearInterval(id);
}, []);
```

React runs the effect after commit. Before running it again (because a dependency changed) or before unmounting, React runs the cleanup. The unit of correctness is therefore not "did it run once" but **"after every state, is the outside world consistent, and is nothing left running that should not be?"**

## The dependency array is a list, not a trigger

| Array | Meaning |
|---|---|
| absent | run after every commit — almost always wrong |
| `[]` | synchronise once, clean up on unmount |
| `[a, b]` | clean up and re-run whenever `a` or `b` changes (by `Object.is`) |

React does not compare deep. An object created during render is a new object every time, so `[options]` re-runs every render. Either depend on the primitives (`[options.page, options.status]`) or memoise the object at its source.

The linter's exhaustive-deps rule is not pedantry: a missing dependency means the effect closes over a stale value and the outside world silently diverges from the UI. If adding a dependency causes an infinite loop, the effect is writing state that it also reads — that is a design bug, not a lint bug.

## What does not belong in an effect

- **Derived data.** Compute it in render (chapter 5). An effect that sets state from props causes an extra render with stale content.
- **Event-specific logic.** Submitting a form, navigating on click: do it in the handler, where you know it happened once.
- **Fetching without cancellation.** Chapter 9 is entirely about what goes wrong.
- **Resetting on identity change.** Use a `key` (chapter 6).

What remains is genuine external systems: document title, focus management, subscriptions, analytics that must fire on mount, third-party widgets created imperatively.

## StrictMode and double invocation

In development, React mounts, unmounts and remounts components to reveal effects that do not clean up. Your interval effect runs, cleans up, and runs again; that is the test. If your effect creates a subscription without a cleanup, you now have two, and in production you would have leaked one on every route change. Do not "fix" this by removing StrictMode. Fix the cleanup.

The same idea applies to async work: an effect that starts a request must either ignore the result after cleanup or abort it. Ignoring is the minimum:

```tsx
useEffect(() => {
  let alive = true;
  load(id).then((data) => { if (alive) setData(data); });
  return () => { alive = false; };
}, [id]);
```

The flag is a correctness device, not a performance one: without it, a slow response for invoice A can overwrite the data for invoice B.

## One effect, one job

If an effect both subscribes and syncs the URL, a change to either dependency tears down both. Split it. Effects are cheap; entanglement is not.

:::resources
WATCH | Chapter 8 — Effects: synchronising with the outside world — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+8+effects+synchronising+outside+world | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Does every effect have a cleanup that undoes exactly what it started?
- Does the dependency list contain every value the effect reads?
- Is any of this computable during render, or an event handler instead?
- Would it still be correct if it ran twice, in either order, on mount?
:::
