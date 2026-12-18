# Server state is not client state

> The hardest part of a React app is not local state; it is the copy of data that lives on a server, changes without you, and must be shown as fresh, loading, or stale. Treat it as a cache, not as state.

## The distinction

**Client state**: UI mode, form drafts, whether a panel is open. You own it, it changes only when you change it.

**Server state**: the order list, the user profile, the invoice total. Someone else owns it, it changes without your knowledge, and your copy is a cache with unknown freshness.

Putting server state into `useState` and fetching in an effect means writing a cache by hand: loading flags, error handling, deduplication, invalidation, refetch on focus, race conditions. Every app does it, and every app gets it partly wrong.

## The race that everyone hits

```tsx
useEffect(() => {
  fetchOrder(id).then(setOrder);
}, [id]);
```

Type "8821", then quickly "8822". Two requests are in flight. If the first resolves last, the screen shows order 8821 while the URL says 8822. That is a real bug, and it appears on a slow network and never on a fast one.

Three fixes:

**An abort flag** in the cleanup:

```tsx
useEffect(() => {
  let cancelled = false;
  fetchOrder(id).then(o => { if (!cancelled) setOrder(o); });
  return () => { cancelled = true; };
}, [id]);
```

**`AbortController`** to actually cancel the request.

**A data library** that keys the cache by `id`, which makes the stale response irrelevant because it lands under a different key.

The third is the reason to use a library: the class of bug disappears rather than being patched per effect.

## The pattern: query, cache, invalidate

```tsx
const { data, isPending, error } = useQuery({
  queryKey: ["order", id],
  queryFn: () => api.getOrder(id),
  staleTime: 30_000,
});
```

Four concepts do all the work.

**Query key**: the identity of the data. Include every input that changes the result. `["order", id]` and `["orders", filter]` are separate cache entries.

**Stale time**: how long the data is considered fresh. Within it, no refetch. Beyond it, refetch on mount or focus.

**Cache time / gc time**: how long an unused entry survives. Longer than stale time.

**Invalidation**: mark entries stale after a mutation, so the next read refetches.

```tsx
const mutation = useMutation({
  mutationFn: (input: OrderInput) => api.updateOrder(id, input),
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ["order", id] });
    queryClient.invalidateQueries({ queryKey: ["orders"] });
  },
});
```

That is the whole contract: read by key, write, invalidate the keys the write affected.

## Refetching behaviour

Defaults that surprise people, and why they are right.

**Refetch on window focus**: a user returning to the tab sees current data. Correct for dashboards; noisy for a long form. Disable per query.

**Refetch on reconnect**: after a dropped connection, everything refreshes.

**Refetch on mount**: stale data is refreshed when a component mounts.

**Polling**: `refetchInterval` for genuinely live data; use it sparingly, and prefer websockets or SSE when the interval would be under a few seconds.

The tuning question is always the same: how stale may this screen be? A price must be current at checkout; a support ticket list can be a minute old. Encode the answer as `staleTime`, not as a comment.

## Mutations and optimistic updates

A mutation has three states: pending, success, error. The UI must show them, or the user clicks twice.

```tsx
const { mutate, isPending } = useMutation({
  mutationFn: api.createOrder,
  onSuccess: () => navigate(`/orders/${data.id}`),
});

<button onClick={() => mutate(input)} disabled={isPending}>Create</button>
```

The `disabled` is not cosmetic: without it, a slow network produces duplicate orders, which is the most expensive frontend bug in commerce.

**Optimistic update**: show the result before the server confirms, and roll back on error.

```tsx
useMutation({
  mutationFn: api.toggleTodo,
  onMutate: async (todo) => {
    await queryClient.cancelQueries({ queryKey: ["todos"] });
    const previous = queryClient.getQueryData(["todos"]);
    queryClient.setQueryData(["todos"], (old: Todo[]) =>
      old.map(t => t.id === todo.id ? { ...t, done: !t.done } : t));
    return { previous };
  },
  onError: (_e, _v, ctx) => queryClient.setQueryData(["todos"], ctx!.previous),
  onSettled: () => queryClient.invalidateQueries({ queryKey: ["todos"] }),
});
```

Use optimistic updates where the latency is felt (a checkbox, a like) and the failure is rare. Do not use them for money, irreversible actions, or anything where the confirmation matters.

## Pagination and infinite lists

Two shapes, with different cache behaviour.

**Page-numbered**: a key per page, `["orders", { page }]`. Simple, and the cache holds each page separately.

**Infinite**: `useInfiniteQuery`, with `getNextPageParam`. The cache holds an array of pages, and the list appends.

```tsx
useInfiniteQuery({
  queryKey: ["orders", filter],
  queryFn: ({ pageParam }) => api.listOrders({ ...filter, cursor: pageParam }),
  initialPageParam: undefined,
  getNextPageParam: (last) => last.nextCursor ?? undefined,
});
```

The trap with infinite lists: an item updates on the server, and the cached copy in page 3 is stale. `invalidateQueries` fixes it but resets the whole list. The pragmatic answer is to update the specific item in the cache in `onSuccess` of the mutation, then invalidate on the next full load.

## Loading, empty, and error

Four states, and every view must handle all of them.

```tsx
if (isPending) return <Skeleton rows={5} />;
if (error) return <ErrorState error={error} onRetry={refetch} />;
if (!data.length) return <EmptyState action={<Link to="/orders/new">New order</Link>} />;
return <List items={data} />;
```

The empty state is the one that gets forgotten, and it is the state every new user sees first. It needs an explanation and an action, not a blank panel.

**Skeletons over spinners** for content whose shape is known: they reduce perceived latency and layout shift. Use `aria-busy` so screen readers know.

## When not to use a library

A single fetch on mount, no caching, no refetch: `useEffect` with an abort is fine. A form submission: a mutation hook or plain async with a pending flag.

The library earns its weight when there are many endpoints, shared data across screens, and mutations that must invalidate. That is most apps above about four screens.

## A checklist

- Server data is cached by a key that includes every input.
- Every mutation disables its trigger while pending and invalidates the affected keys.
- Loading, empty, error, and success are all rendered.
- Stale time is chosen per query, from the staleness the screen tolerates.
- Optimistic updates are used only where the failure is cheap.

Five lines, and the app stops showing yesterday's data as though it were today's.

:::practice "Replace hand-rolled fetching"
1. Find a `useEffect` fetch with a race condition; reproduce it with a throttled network.
2. Convert it to a keyed query and show the race disappears.
3. Add a mutation that invalidates the list and detail keys.
4. Disable the submit button while pending; try double-clicking on a slow network.
5. Add an optimistic toggle with rollback on error.
6. Render all four states for one screen and review the empty one.
:::

:::resources
WATCH | Server state is not client state — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+server+state+client+state | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Server data lives in a keyed cache, not in `useState` filled by an effect.
- Mutations invalidate the keys they affected, and their triggers are disabled while pending.
- Every data view renders loading, empty, error, and success.
:::
