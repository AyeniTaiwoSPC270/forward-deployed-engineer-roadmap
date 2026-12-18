# Async, promises, and errors as values

> `Promise<T>` types the value, not the failure. That asymmetry is behind most of the unhandled rejections in a JavaScript codebase, and TypeScript will not find them for you unless you make failure part of the type.

## `async` always returns a promise

```ts
async function total(orders: Order[]): Promise<Cents> {
  return sum(orders.map(o => o.total));
}
```

The declared return type is `Promise<Cents>`, never `Cents`. Returning a value from an `async` function wraps it; throwing rejects the promise. `Awaited<T>` unwraps nested promises, which is what `await` does:

```ts
type A = Awaited<Promise<Promise<number>>>;   // number
```

A function typed `(): Promise<T>` may still throw **synchronously** before the first `await` — but callers of an `async` function never see that, because the throw is converted to a rejection. Non-`async` functions returning promises do not get that protection; they can throw synchronously, which is why wrapping them in `try/catch` is not enough at the call site.

## Errors are `unknown`

Under `useUnknownInCatchVariables` (part of `strict`), the caught value is `unknown`, because anything can be thrown:

```ts
try {
  await save(order);
} catch (err) {
  if (err instanceof HttpError) log(err.status);
  else if (err instanceof Error) log(err.message);
  else log(String(err));
}
```

This is correct and slightly annoying, which is the right trade. `catch (err: any)` — the pre-strict habit — makes `err.message` compile and `err.response.data.code` compile, and both can throw a second error inside the handler.

A helper keeps it readable:

```ts
function messageOf(err: unknown): string {
  return err instanceof Error ? err.message : typeof err === "string" ? err : "unknown error";
}
```

## The two error strategies

**Exceptions** for unexpected failures: the disk is full, the invariant is broken, the network died mid-request. The caller cannot do anything specific, so the stack and a boundary handler are the useful artefacts.

**Result values** for expected failures: validation, not-found, conflict, insufficient funds. The caller must branch, so the type should force the branch.

```ts
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };

async function fetchOrder(id: OrderId): Promise<Result<Order, "not-found" | "network">> {
  try {
    const res = await fetch(`/api/orders/${id}`);
    if (res.status === 404) return { ok: false, error: "not-found" };
    if (!res.ok) return { ok: false, error: "network" };
    return { ok: true, value: parseOrder(await res.json()) };
  } catch {
    return { ok: false, error: "network" };
  }
}
```

Two properties matter: the success path cannot be read without checking `ok`, and the failure set is visible in the signature and therefore in code review.

Do not convert everything. A `Result` return forces every caller to unwrap, and an application where every function returns `Result` is a functional-programming language with extra syntax. Use it at boundaries where the failure is a normal outcome.

## Concurrency, typed

```ts
const [user, orders] = await Promise.all([fetchUser(id), fetchOrders(id)]);
```

`Promise.all` preserves tuple positions: the result is `[User, Order[]]`. It rejects on the first failure; the others keep running but their results are lost. `Promise.allSettled` gives per-item outcomes:

```ts
const results = await Promise.allSettled(urls.map(fetchJson));
for (const r of results) {
  if (r.status === "fulfilled") consume(r.value);
  else log(r.reason);       // unknown
}
```

`Promise.race` resolves with the first settled — including a rejection, which is a common bug when racing a timeout. `AbortSignal.timeout` is the correct timeout tool:

```ts
const res = await fetch(url, { signal: AbortSignal.timeout(5000) });
```

Sequential `await` in a loop is the other classic: it serialises latency. `for (const x of xs) await f(x)` is correct only when each step depends on the previous one.

## Typing callbacks and events

```ts
type Listener<T> = (event: T) => void;

class Emitter<Events extends Record<string, unknown>> {
  #listeners = new Map<keyof Events, Set<Listener<never>>>();

  on<K extends keyof Events>(name: K, fn: Listener<Events[K]>): () => void {
    const set = this.#listeners.get(name) ?? new Set();
    set.add(fn as Listener<never>);
    this.#listeners.set(name, set);
    return () => set.delete(fn as Listener<never>);
  }
}
```

The map is necessarily untyped internally (one map holds listeners for every event), so there is one assertion at the boundary and full typing at the API. This is the standard shape for typed event emitters; the same pattern types a WebSocket message protocol.

## Floating promises

```ts
async function tick() { await refresh(); }
setInterval(tick, 1000);       // returned promise ignored
```

`no-floating-promises` (typescript-eslint) flags calls whose promise is neither awaited nor handled. The fix is not always `await`: `void tick()` says "deliberately fire-and-forget", and `.catch(report)` says "handled". An unhandled rejection in Node 24 terminates the process by default; in a browser it is logged and lost.

## Async in loops, and cancellation

Before writing `await` inside a loop, decide: independent work goes in `Promise.all` with a concurrency limit; dependent work stays sequential. For cancellation, pass an `AbortSignal` through the call chain and check it — TypeScript cannot enforce that you do, so it is a convention with a test:

```ts
async function loadAll(ids: string[], signal: AbortSignal) {
  for (const id of ids) {
    if (signal.aborted) throw new DOMException("aborted", "AbortError");
    await load(id, { signal });
  }
}
```

## Testing async code

A test that does not await is a test that passes regardless:

```ts
it("rejects on 404", async () => {
  await expect(fetchOrder(badId)).resolves.toEqual({ ok: false, error: "not-found" });
});
```

`await expect(...)` is the whole discipline. For timing, prefer fake timers to `setTimeout(…, 50)` in tests; for concurrency bugs, a deterministic test double beats a longer wait.

:::practice "Make failure visible"
1. Convert a `throw`-based validation function to `Result` and follow the compiler through its callers.
2. Write a `Promise.all` over three fetches and a version with `allSettled`. Change one URL to a 500 and compare the failure behaviour.
3. Add `AbortSignal.timeout(50)` to a fetch to a slow endpoint and type the catch branch.
4. Enable `no-floating-promises` in a project and classify every hit as "should await", "should catch", or "deliberate".
:::

Types describe the value a promise resolves to; they say nothing about whether anyone handles its rejection. Making failure a type — or at least handling it at every boundary — is the only reliable fix.

:::resources
WATCH | Async, promises, and errors as values — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+async+promises+errors+values | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
