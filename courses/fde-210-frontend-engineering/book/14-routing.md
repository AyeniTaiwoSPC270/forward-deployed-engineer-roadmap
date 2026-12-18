# Routing: the URL is the state

> Most frontend bugs come from state stored in two places. Routing is the discipline of making the URL the single source of truth for "where am I", so that refresh, back, and a shared link all agree.

## What the URL owns

The URL should contain everything needed to reproduce the view:

- **the resource**: `/orders/8821`
- **the filter and sort**: `?status=paid&sort=-created_at`
- **the page**: `?page=3` or a cursor
- **the view mode**: `?tab=activity`

If a user can reach a state worth sharing, the URL should represent it. A filter held only in component state dies on refresh and cannot be pasted into a chat.

What the URL should not own: transient UI (whether a dropdown is open), secrets, or large objects.

## Client routing, honestly

A single-page app intercepts link clicks and renders without a full page load. Three consequences.

**Deep links need server support.** The server must return `index.html` for any app route, or a refresh on `/orders/8821` returns 404. With a static host, that is a rewrite rule:

```nginx
location / {
  try_files $uri $uri/ /index.html;
}
```

**The back button must work.** Every navigation pushes history; back restores the previous URL and the view derived from it. If the view is derived from the URL, this is free. If it is held in state that is not synced, back shows the wrong content.

**Scroll restoration** is part of navigation. A back navigation should return to the scroll position; a new navigation should start at the top.

## Route structure

```tsx
<Routes>
  <Route path="/" element={<Layout />}>
    <Route index element={<Home />} />
    <Route path="orders" element={<Orders />}>
      <Route index element={<OrderList />} />
      <Route path=":id" element={<OrderDetail />} />
    </Route>
    <Route path="*" element={<NotFound />} />
  </Route>
</Routes>
```

Three habits that prevent most routing bugs.

**One `*` route** that renders a real 404 page. Without it, a typo produces a blank screen.

**Nested routes** so layout and data loading are shared, rather than repeated per page.

**Typed params**: parse and validate `:id` before using it. `parseInt("abc")` is `NaN`, and `GET /orders/NaN` produces a confusing 400 three layers down.

## Search params as state

The filter state belongs in the URL, and the URL is a string map, so every value needs parsing on read and serialising on write.

```tsx
function useFilters() {
  const [params, setParams] = useSearchParams();
  const status = params.get("status") ?? "all";
  const page = Number(params.get("page") ?? "1");
  const setStatus = (s: string) =>
    setParams(prev => {
      const next = new URLSearchParams(prev);
      s === "all" ? next.delete("status") : next.set("status", s);
      next.set("page", "1");            // changing a filter resets paging
      return next;
    }, { replace: true });
  return { status, page, setStatus };
}
```

Two details worth copying: **changing a filter resets the page** (otherwise page 12 of a 2-page result), and **`replace: true`** for filter changes so the back button does not replay every keystroke.

Debounce text filters before writing to the URL; a request per keystroke is a bug and a history entry per keystroke is worse.

## Data loading tied to routes

Three approaches, in increasing sophistication.

**Fetch in the component** with a `useEffect` or a data library keyed by the route param. Simple, shows a loading state on every navigation.

**Loaders** (React Router, Remix): the route declares what data it needs, and navigation waits for it. No loading flash, and errors are handled per route.

```tsx
export async function loader({ params }: LoaderArgs) {
  const order = await api.getOrder(params.id!);
  if (!order) throw new Response("Not found", { status: 404 });
  return json({ order });
}
```

**Prefetch on intent**: on hover or viewport entry, start the fetch for the likely next route. Makes navigation feel instant.

The trade: loaders make navigation slower to *start* and faster to *finish* (no spinner), which is usually the better experience.

## Code splitting

A single bundle for a large app delays the first paint. Split by route so the initial load contains only what the first screen needs.

```tsx
const Orders = lazy(() => import("./routes/Orders"));

<Suspense fallback={<Spinner />}>
  <Routes>...</Routes>
</Suspense>
```

Rules: split at route boundaries first (the biggest win), then at heavy components (charts, editors, rich text). Do not split tiny components; each chunk is a request with overhead.

Check the result: the initial bundle should be under ~200 KB gzipped for a fast first load, and route chunks should load in well under a second on a normal connection.

## Navigation guards

Two kinds, and they are different.

**Authentication**: if the session is missing, redirect to login and return afterwards. Keep the intended URL in a query param so the user lands where they meant to.

```tsx
if (!user) return <Navigate to={`/login?next=${encodeURIComponent(location.pathname)}`} replace />;
```

**Unsaved changes**: block navigation when a form is dirty, with a confirmation. `useBlocker` in React Router; the browser's `beforeunload` for a tab close.

Do the first with a layout route that wraps the protected area, not with a check inside every page. Do the second rarely — it is annoying when overused — and only for genuinely destructive loss.

## A checklist for a route

- The URL fully determines the view.
- Refresh on any route works (server rewrite configured).
- Back and forward restore both URL and view.
- A `*` route renders a 404.
- Params are validated and typed.
- Filters live in search params, and changing one resets paging.
- The route is code-split if it is not on the first screen.
- Protected routes are guarded at the layout, not per page.

Eight items, and most "the app feels broken" reports are one of them.

:::practice "Make a route shareable"
1. Take a page with component-state filters; move them into search params.
2. Verify refresh, back, and pasting the URL into a new tab.
3. Add a nested route with a shared layout and a `*` 404.
4. Add a loader that fetches the resource and throws a 404 response.
5. Code-split the route and compare the initial bundle size.
6. Add an auth guard at the layout and check the `next` redirect.
:::

:::resources
WATCH | Routing: the URL is the state — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+routing+url+state | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every shareable state is in the URL, and refresh reproduces the view.
- Navigation waits for the route's data, so no page flashes empty.
- Unknown routes render a real 404, and protected areas are guarded once.
:::
