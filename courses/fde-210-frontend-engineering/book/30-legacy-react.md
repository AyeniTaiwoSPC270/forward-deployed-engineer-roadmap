# Working in someone else's React

> Most frontend jobs are not greenfield. You inherit a five-year-old app with class components, a global store, custom fetch wrappers, and no tests. The skill is making it better without stopping delivery.

## Read before you type

Before changing anything, answer six questions.

1. **Where does data come from?** Grep for `fetch`, `axios`, `useQuery`, and the store. Draw the flow for one screen.
2. **How is routing done?** Version matters: v5 `useHistory` and v6 `useNavigate` are not interchangeable.
3. **What is the state strategy?** Redux, MobX, context, or a mix. Find the entry point.
4. **How do styles work?** CSS modules, styled-components, a global stylesheet, Tailwind. Mixing them is normal and confusing.
5. **What is tested, and how?** Enzyme shallow renders mean the tests are coupled to implementation and will break on refactor.
6. **What is the release process?** A trunk deploy and a quarterly release need different levels of caution.

Half a day of reading saves a week of wrong assumptions.

## Version archaeology

```bash
npm ls react react-dom react-router-dom
npx npm-check-updates --format group
```

The traps:

- **React 16/17 → 18**: `ReactDOM.render` → `createRoot`, automatic batching, StrictMode double effects. Mostly mechanical, but effects that were not idempotent start firing twice in dev and reveal real bugs.
- **React 18 → 19**: ref-as-prop, `use` hook, and removed legacy APIs. Codemods exist.
- **Router v5 → v6**: `Switch` → `Routes`, `component` → `element`, `useHistory` → `useNavigate`. A weekend, not an afternoon, for a medium app.

Do upgrades in their own pull request, with tests green before and after, and never bundled with a feature.

## Class components, without a big-bang rewrite

A class component does not need to be rewritten to be used. Convert when you are already changing the file, not as a project.

| Class | Function |
|---|---|
| `this.state`, `setState` | `useState` |
| `componentDidMount` | `useEffect(() => {...}, [])` |
| `componentDidUpdate` | `useEffect` with dependencies |
| `componentWillUnmount` | the effect's cleanup |
| `this.props` in a callback | the value in scope, or a ref |
| `getDerivedStateFromProps` | usually `useMemo` |
| `shouldComponentUpdate` | `React.memo` |
| instance methods | module-level functions |

The subtle one: `setState({ count: this.state.count + 1 })` twice does not increment twice; the functional updater does. When converting, the functional form is almost always what was meant.

**Error boundaries stay classes.** There is no hook equivalent; keep them and move on.

## The global store question

A Redux store from 2019 is not automatically wrong, but the shape usually is: server data in the store, loading flags per slice, and thunks for everything.

The incremental path:

1. **Leave the store alone** for local UI state.
2. **Move server data out** of it, screen by screen, into a query cache.
3. **Delete the slice** once nothing reads it.
4. **Keep Redux for cross-cutting client state** if it earns its keep (undo, complex derived selectors, time travel).

The rule: one owner per piece of state. Two owners is the bug factory.

## The fetch layer

Old apps fetch in three places: a `services/` folder, inside components, and in a saga. Consolidate toward one client.

```ts
// one client, one place for base URL, auth, errors
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { ...authHeaders(), "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) throw await toApiError(res);
  return res.json() as Promise<T>;
}
```

Then each migration is mechanical: replace the import, keep the call site. Do it as you touch files, not as a sweep.

## Adding the first tests

A codebase with no tests cannot be refactored, so the first job is characterisation tests, not coverage.

**Test behaviour, not implementation.** Render a screen, interact, assert what the user sees.

```tsx
render(<Orders />, { wrapper: Providers });
await user.click(screen.getByRole("button", { name: /new order/i }));
expect(screen.getByRole("dialog")).toBeInTheDocument();
```

**One integration test per screen** beats fifty unit tests of hooks. It survives refactors and catches real breakage.

**Replace Enzyme shallow tests** when you touch them: they assert on internal structure, so they fail on every improvement and teach the team that tests are an obstacle.

## Strangler pattern for a rebuild

When the old screen is beyond saving, do not rewrite the app; route around it.

1. Add a new route or a new component next to the old one.
2. Put it behind a flag.
3. Ship it to 5%, then 50%, then 100%.
4. Delete the old code the same week you reach 100%.

```tsx
if (flags.newCheckout) return <NewCheckout />;
return <LegacyCheckout />;
```

The deletion step is the one that gets skipped, and it is the only step that produces the benefit.

## Refactoring safely

- **Small commits** that each keep the app working.
- **A test around the behaviour** before changing it.
- **Codemods** for mechanical change (`jscodeshift`, `react-codemod`), reviewed as diffs.
- **A type-check in CI** that grows stricter over time, rather than a flag day.
- **No mixed refactor and feature PRs**: a review cannot separate intent from noise.

```bash
npx react-codemod rename-unsafe-lifecycles src
npx jscodeshift -t transform.ts src --extensions=ts,tsx --dry
```

Always dry-run a codemod, then review the diff file by file.

## Performance in a legacy app

You will not get a rewrite budget, so target the worst page:

1. Measure LCP and INP on the slowest route.
2. Find the biggest bundle contributor with the visualiser.
3. Lazy-load the one heavy widget on that page.
4. Fix the obvious re-render: a context with an inline object value re-renders the world.
5. Ship and measure again.

One page improved by 40% is a credible argument for the next three.

## Documentation that survives

- **A `README` with the local setup**, verified by following it on a fresh machine.
- **An architecture note**: routing, state, API, styles, testing, deploy. Two pages.
- **ADRs** for decisions that will be questioned later: "why a query library", "why we kept Redux".
- **A `CONTRIBUTING` with the PR shape** you expect.

Undocumented conventions are re-litigated every quarter by every new joiner.

## The political part

Technical change in an inherited codebase is a trust problem.

- **Fix a user-visible bug with the new pattern** in your first month, so the pattern has a win attached.
- **Do not propose a rewrite**; propose a route.
- **Measure before and after**; opinions lose to numbers.
- **Leave the codebase better in the file you touched**, not in a branch nobody merges.

:::practice "Take over a legacy screen"
1. Draw the data flow for one screen: fetch, store, render.
2. Add one integration test that clicks through the primary action.
3. Convert one class component to hooks while the test stays green.
4. Move one screen's server data into the query cache and delete the slice read.
5. Put a new version of one screen behind a flag and ship it to 10%.
6. Write a two-page architecture note from what you learned.
:::

:::resources
WATCH | Working in someone else's React — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+working+someone+else%27s+react | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- The screen has a behaviour test that survives a refactor.
- Server data has one owner, and the store no longer duplicates it.
- Every flagged rewrite has a deletion date for the old code.
:::
