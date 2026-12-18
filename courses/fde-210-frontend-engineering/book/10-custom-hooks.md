# Chapter 10 — Custom hooks and the rules behind the rules

A custom hook is a function whose name starts with `use` and which calls other hooks. That is the whole definition. It is not a new kind of thing, not a feature of the runtime, and not a way to share state — it shares *behaviour*.

```tsx
function useToggle(initial = false) {
  const [on, setOn] = useState(initial);
  const toggle = useCallback(() => setOn((v) => !v), []);
  return { on, toggle };
}
```

Each call gets its own state. Two components using `useToggle` do not share anything; a hook is a way to package a piece of state plus the logic that moves it, so the component can talk about `useToggle` instead of the mechanics.

## Why the rules exist

Hooks are matched to state by **call order**. There is no name, no id, no registry key — React holds a list of slots per component instance, and the third `useState` call always gets the third slot. That is why:

- hooks may not be called conditionally,
- hooks may not be called in loops whose length can change,
- hooks may not be called after an early return,
- a custom hook's name must start with `use`, so the linter can enforce the same rules transitively.

An `if (isOpen) { useEffect(...) }` shifts every later hook by one slot after the branch flips, and state lands in the wrong variable. The failure is not a crash; it is silently wrong state, which is worse.

## What makes a good custom hook

**A hook should have a name that is a noun or a verb, not "useHelper".** `useInvoiceDraft`, `useDebounced(value, ms)`, `useMediaQuery(query)`, `useOnEscape(handler)` — each names a capability the component can then ignore the implementation of.

**Return a small, honest API.** A tuple for two values (`[value, setValue]`), an object for three or more with names. Do not return a bag of fifteen internals.

**Keep the effect inside the hook.** That is the point: `useOnEscape` owns its listener and its cleanup, so no component ever writes a keydown subscription again. The hook is where the cleanup is tested once.

**Do not hide data fetching in a "useEverything" hook.** A hook that fetches, caches, validates, formats and toasts is a component without JSX. Compose smaller hooks instead.

## Extracting behaviour without extracting state

A common mistake is to lift state into a hook and then pass the hook's result down through five components, recreating prop drilling with extra steps. If several components need the same state, that state belongs in a context or a store (chapter 11), not in a hook called in the parent of all of them.

The useful split:

- **Hook** — behaviour and local state used by one component.
- **Context** — a value read by many components at different depths.
- **Module/store** — state that outlives the tree (a cache, a session).

## Composition

```tsx
function useInvoiceSearch(invoices: Invoice[]) {
  const [query, setQuery] = useState("");
  const debounced = useDebounce(query, 200);
  const results = useMemo(
    () => invoices.filter((i) => i.id.includes(debounced)),
    [invoices, debounced],
  );
  return { query, setQuery, results };
}
```

Note what is *not* here: no fetch, no cache, no toast. Each concern has its own hook, and the composition is readable in one screen.

:::box note "The test for a good hook"
Delete the hook and inline it into the component. If the component becomes unreadable, the hook was earning its place. If it becomes two lines longer, the hook was ceremony.
:::

:::resources
WATCH | Chapter 10 — Custom hooks and the rules behind the rules — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+10+custom+hooks+rules+behind+rules | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
