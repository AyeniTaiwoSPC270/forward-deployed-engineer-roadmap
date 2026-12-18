# Chapter 13 — Testing behaviour, and the reference shelf

A React test that asserts on component internals will fail the first time you refactor, and pass when the app is broken but the internals are intact. Testing Library exists to make the opposite trade: query the DOM the way a user does, assert what they see, and let the implementation move.

## The three queries you should reach for

```tsx
render(<InvoiceList invoices={invoices} onSelect={onSelect} />);

const row = screen.getByRole("button", { name: "INV-1042" });
await userEvent.click(row);

expect(onSelect).toHaveBeenCalledWith("inv-1042");
expect(screen.getByRole("status")).toHaveTextContent("2 invoices");
```

`getByRole` with an accessible name is the default because it asserts accessibility at the same time. `getByLabelText` for form fields, `getByText` for content. `getByTestId` is the escape hatch, not the starting point.

## What to test

- **The contract of the component**: given these props, this is visible; this interaction calls this callback with this value.
- **The form rules**: invalid input shows its message and does not submit; valid input submits once.
- **The async states**: loading, error, empty, ready. Most bugs live in the three states nobody rendered manually.
- **The reducer**, as a pure function, without React at all.

What not to test: that `useState` was called, the shape of internal state, snapshot diffs of markup, or that a child component received a particular prop. Those are implementation, and they change for good reasons.

## Async

```tsx
render(<InvoiceDetail id="inv-1" />);
expect(screen.getByText(/loading/i)).toBeInTheDocument();
expect(await screen.findByText("INV-1")).toBeInTheDocument();
```

`findBy*` waits; `waitFor` waits for an assertion. Use `userEvent` rather than `fireEvent`, because it models the browser's event sequence (focus, keydown, input, keyup) and catches bugs that `fireEvent.change` hides.

Mock the network at the boundary — `fetch` or the API module — not at the hook. `msw` is the honest default at work; a `vi.fn()` returning a fixture is fine for this course.

## The testing shape that scales

1. Reducer and pure functions: plain unit tests, no DOM.
2. Component behaviour: Testing Library, one test per contract, accessibility-first queries.
3. Page flows: two or three per feature, not per component — the ones that would cost money if broken.
4. Types: `tsc --noEmit` in CI, which is a test that runs in milliseconds and catches more than most of the others.

## Reference

:::resources
WATCH | Thinking in React (official docs walkthrough) | https://react.dev/learn/thinking-in-react | The five-step method this book's structure follows
WATCH | You Might Not Need an Effect | https://react.dev/learn/you-might-not-need-an-effect | The single highest-value page in the React docs; read it twice
WATCH | Keeping Components Pure | https://react.dev/learn/keeping-components-pure | The render-phase rules, with the double-invocation reasoning
WATCH | React DevTools Profiler tutorial | https://react.dev/learn/react-developer-tools | How to record an interaction and read the flame graph
WATCH | Testing Library: priority of queries | https://testing-library.com/docs/queries/about/#priority | Why role-first is the default
READ | TanStack Query: thinking in queries | https://tanstack.com/query/latest/docs/framework/react/overview | What a real data layer provides beyond an effect
READ | patterns.dev: React patterns | https://www.patterns.dev/react | Composition, render props, and when each earns its keep
:::

## Glossary

**Element** — a plain object describing UI; not DOM. **Render** — calling components to produce elements. **Commit** — applying changes to the DOM. **Reconciliation** — matching new elements to existing instances. **Key** — the identity React uses to match children. **Controlled input** — an input whose value comes from state. **Effect** — code that synchronises an external system with state. **Snapshot** — the fixed values a render closes over. **Derived state** — a value computed from state rather than stored. **Memoisation** — caching a value or component output by identity.

## Where this goes next

FDE-215 takes the same component model into Next.js: routing, server components, and the boundary between what renders on the server and what runs in the browser. The questions change from "how do I keep state in sync" to "where should this state live at all", and the answer is often "on the server".
