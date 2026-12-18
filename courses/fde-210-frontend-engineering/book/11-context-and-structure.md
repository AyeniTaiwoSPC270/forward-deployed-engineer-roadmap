# Chapter 11 — Context, prop drilling, and component structure

Prop drilling is the complaint that a value must pass through four components that do not use it. The reflexive answer is context. The right answer depends on whether the intermediate components *should* know about the value.

## When drilling is correct

```tsx
<InvoiceTable invoices={invoices} onSelect={onSelect} />
```

If `InvoiceTable` renders rows that need the data, the prop is part of its interface. Drilling one or two levels is not a problem; it is how components declare their dependencies, and it keeps them testable without a provider.

Drilling becomes a smell when the middle components are **pass-throughs**: their only job is to forward a prop. That usually means the component boundary is in the wrong place — the state should live lower, or the layout should be composed with `children` instead of configured with data (chapter 3).

## When context is correct

Context is for a value that is:

- **global to a subtree** (theme, locale, current user, feature flags),
- **stable in meaning** across that subtree,
- **read by many components at different depths**, most of which are not direct children.

```tsx
const ThemeContext = createContext<Theme | null>(null);

function useTheme() {
  const theme = useContext(ThemeContext);
  if (!theme) throw new Error("useTheme must be used inside <ThemeProvider>");
  return theme;
}
```

The `null` default plus a throwing hook is deliberate: a missing provider is a programming error, and it should fail loudly at the first render, not silently fall back to a default theme that hides the bug.

## The re-render property

A context provider re-renders every consumer when its `value` changes by reference. Two consequences:

1. `value={{ user, setUser }}` creates a new object every render, so every consumer re-renders every time the provider does. Memoise the value, or split the contexts.
2. Splitting a large context into `UserContext` and `ThemeContext` means a theme change does not re-render everything that only wanted the user.

The advanced pattern is to split **state** and **dispatch**: consumers that only call `dispatch` never re-render when the state changes, because `dispatch` is stable.

```tsx
const InvoiceStateContext = createContext<Invoice[]>([]);
const InvoiceDispatchContext = createContext<Dispatch<Action>>(() => {});
```

## Structure that survives

The folder question is less important than the dependency direction. A workable default for this course:

```
src/
  app/          routes, providers, layout
  features/     invoices/  { api.ts, hooks.ts, components/ }
  components/   design system: Button, Dialog, Table
  lib/          formatting, fetch client, types
```

The rules: features may import from `components/` and `lib/`; `components/` may not import from features; features may not import each other's internals (only their public `index.ts`). Those three rules prevent the circular-import swamp that makes a React codebase unbuildable at 20,000 lines.

## State placement, in order

1. Local `useState` — one component.
2. Lifted to the closest common parent — siblings.
3. `useReducer` — transitions are the domain logic.
4. Context — many readers, few writers, subtree-wide.
5. Server cache / store — outlives the tree, shared across routes.

Move down the list only when the level above is demonstrably wrong. Most "we need Redux" conclusions are actually a missing parent.

:::resources
WATCH | Chapter 11 — Context, prop drilling, and component structure — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+11+context+prop+drilling+component+structure | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Is this context value used by components more than two levels below the provider?
- Is the provider's value memoised or split?
- Does the folder structure forbid features from importing each other's internals?
:::
