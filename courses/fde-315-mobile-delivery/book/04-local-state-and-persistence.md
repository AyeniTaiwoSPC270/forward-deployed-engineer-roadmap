# Local state and persistence

> State in a mobile app has three lifetimes: this render, this session, and this device. Confusing them is how apps lose input and show stale data.

## Three lifetimes, three tools

Every value in a mobile app belongs to one of three buckets, and each bucket has the right store:

- **Render state.** UI-only, recomputed from other state. Lives in component state. Should never be persisted.
- **Session state.** Survives navigation but not a restart: current filters, a draft form, a scroll position. Lives in a store or context, and may be mirrored to disk to survive a kill.
- **Device state.** Survives restarts and must survive updates: the local cache, the outbox, the session token, the last sync cursor. Lives in a database or secure storage.

Most bugs come from putting data in the wrong bucket. A cached order list in component state disappears on tab switch. A session token in `AsyncStorage` is not encrypted at rest. A form draft in memory is gone when the OS reclaims the process.

## The libraries, and when to use each

**Component state (`useState`, `useReducer`).** Correct for anything that dies with the screen. Cheap and local; the default choice until proven otherwise.

**Context.** Good for a small number of slow-changing values: theme, session, a client object. Bad for high-frequency updates, because every consumer re-renders.

**A store (Zustand, Redux Toolkit, Jotai).** Needed once state is shared across screens or updated from async callbacks. Keep selectors narrow; a store that re-renders everything is worse than prop drilling.

**A query cache (TanStack Query).** The right default for server data. It handles caching, refetching, retries, and staleness, which are exactly the problems you would otherwise write badly. On mobile, set `networkMode: 'offlineFirst'` and persist the cache so a cold start shows data before the network answers.

**A local database (SQLite via `expo-sqlite`).** The only sensible place for data that must survive a kill, grow past a few hundred rows, or be queried and joined. Also the only place an outbox can live.

**Secure storage (`expo-secure-store`).** Keychain on iOS, Keystore-backed encrypted preferences on Android. For tokens and nothing else, because the value size is limited and every read is slower than a database query.

## The shape of a local schema

A local schema is a copy of server data plus the fields you need to work offline:

```sql
create table orders (
  id            text primary key,      -- server id, or a client uuid
  status        text not null,
  total_cents   integer not null,
  updated_at    text not null,         -- server version
  server_version integer,              -- for optimistic concurrency
  deleted_at    text,                  -- tombstone
  sync_state    text not null,         -- synced | pending | failed
  local_updated_at text not null       -- client clock, for ordering
);

create table outbox (
  id            text primary key,      -- idempotency key
  entity        text not null,
  entity_id     text not null,
  op            text not null,
  payload       text not null,
  attempts      integer not null default 0,
  next_attempt_at text not null,
  created_at    text not null,
  state         text not null          -- pending | sending | dead
);
```

Two details matter more than the rest. `sync_state` makes the UI honest — a pending row can show a clock icon. `deleted_at` keeps tombstones so a delete on one device does not come back from another device's stale sync.

## Migrations are forever

Your first release creates a schema on thousands of devices you cannot reach. Every later release must migrate that schema forward without losing data. Treat migrations as permanent code:

- Version the schema with `PRAGMA user_version` and run migrations in order.
- Never edit a shipped migration; add a new one.
- Test the migration on a device with real data from the previous version, not on an empty database.
- Wrap each migration in a transaction so a crash does not leave a half-migrated file.
- Keep the migration fast; a blocking migration on launch triggers the watchdog and the user sees a blank screen.

A common pattern is a synchronous schema check at startup, with heavy backfills deferred to a background task that can resume.

## Persisting what must not be lost

Users lose input when the operating system reclaims the process. The fix is to write on change, not on submit, for anything long:

- Form drafts to `AsyncStorage` or SQLite, debounced to about one second.
- Photo captures written to the file system immediately, with a row referencing the path.
- The outbox row written in the same transaction as the local entity change.

That last rule is the one people skip. If the entity write and the outbox write are separate, a crash between them produces either a silent change that never syncs or a queued change for a record that does not exist. One transaction, two writes.

## Reading data without lying

A screen should render from the local database first and update when sync completes. That gives instant paint on a slow network and correct behaviour with none.

```ts
// sketch: subscribe to local data, then trigger a background refresh
const orders = useLiveQuery(sql`select * from orders where deleted_at is null`);
useEffect(() => { syncOrders(); }, []);
```

Show staleness honestly. "Updated 4 minutes ago" is better than a spinner that hides the truth. If the last sync failed, say so in the UI and offer a retry; a silent failure is worse than a visible one because the user keeps trusting data that is wrong.

:::practice "Three lifetimes"
1. List five pieces of state in your app and label each render, session, or device.
2. Move anything device-scoped into SQLite, and anything secret into secure storage.
3. Add a `sync_state` column and show a pending badge on unsynced rows.
4. Add a debounced draft save to one long form. Kill the app mid-typing and reopen it.
5. Write one migration that adds a column, and run it against a database with old data.
:::

:::resources
WATCH | Local state and persistence — SQLite, query caches, and secure storage (search: expo sqlite async storage react native state management) | https://www.youtube.com/results?search_query=expo+sqlite+async+storage+react+native+state+management | classify five values by lifetime
READ | Expo SQLite documentation, "Migrations" | — | add user_version handling
:::

:::checklist
- Every persisted value has a named lifetime and the right store.
- The entity write and the outbox write happen in one transaction.
- Schema changes ship as numbered, tested migrations.
- Long forms save drafts before submit.
- Stale data is labelled, and failed sync is visible with a retry.
