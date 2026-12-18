# FDE-315 — Mobile Delivery · Answer book

Model answers and mark allocation. Where a question asks you to judge, any defensible position earns the marks if the reasoning is sound and the trade-off is named.

---

## Section A

**A1 (5).** Any three, with the decision each forces (3 × 1.5 + 0.5 for coherence).
- Intermittent connectivity → offline store, outbox, visible sync state.
- Constrained hardware → frame budget, list virtualisation, image sizing, measured on a mid-range device.
- Slow, gated releases → runtime-versioned OTA for JS; native changes batched into store builds.
- OS can kill the process → persist before acting; no in-memory source of truth.
- Store gatekeeping → privacy manifests, permission justifications, review notes as deliverables.

**A2 (5).** AsyncStorage is unencrypted and readable from a backup or a rooted device; tokens belong in `expo-secure-store`/Keychain/Keystore (2). Also never store full PII, payment data, or large blobs there — SQLite for structured data, files on disk (2). Access tokens should be short-lived with a refresh token, and removed on logout (1).

**A3 (5).** The local write and the queue insert happen in one transaction, so a crash cannot leave state changed without a pending send (2). The key is generated on the device because the client is the only party that knows this is the same logical write across restarts (1.5); reusing it across retries means a request that succeeded but whose response was lost is deduplicated by the server instead of creating a second record (1.5).

**A4 (5).** Best-effort: the OS may delay, batch, or drop, and the user may have notifications off (2). Therefore push is a hint to refresh, never the source of truth: the app must reconcile on open and on foreground, and any critical change must be visible in-app without a push (3).

**A5 (5).** Runtime version ties an OTA bundle to a compatible native binary (2). It prevents shipping JavaScript that imports a native module the installed binary does not contain — which crashes on launch for everyone on the old build and cannot be fixed from the JS side (3).

**A6 (5).** The happy path is one of six states and the least likely in the field (1). Offline and error are most often missing, followed by empty and permission-denied (2). Each state needs a designed screen and a test, otherwise the first train tunnel is the first test (2).

---

## Section B

**B1 (5).** After the first drain: A has 1 attempt and is pending; B and C are untouched because `drain` stops at the first `retry` to preserve order (2). After the restart and two further drains, A has 3 attempts and is still pending at the limit; sent 0, failed 0, pending 3 (2). The next drain marks A failed without calling `send`, then B and C can proceed (1).

**B2 (5).** One mark per row.
- `myapp://orders/42` → `/orders/42`, safe.
- `https://app.example.com/orders/42` → `/orders/42`, safe.
- `myapp://settings` → `/settings`, safe.
- `https://evil.example.net/orders/42` → rejected, fallback `/home`. Untrusted host.
- `myapp://orders` → parses to `/orders` but fails the `/orders/:id` match; route to `/inbox`, not a crash.
- `myapp://promotions/summer?ref=push` → `/promotions/summer`, query `ref=push`, safe.

**B3 (5).** Phone: 390 × 3 = 1170 → smallest ≥ 1170 is 1280 (2). Tablet: 1024 × 2 = 2048 → none is ≥ 2048, so the largest, 2000 px (1). Wasted download if 2000 is 480 KB and 1280 is 220 KB: 260 KB, more than double the bytes (2).

**B4 (5).** 2.3.1 vs minimum 2.4.0 → below minimum → **forced**: blocking screen with the reason and a store link (2). 2.4.2 → supported but below latest → **optional**: dismissible prompt, never blocking (1.5). 2.5.0 → **none**: no prompt (1.5).

**B5 (5).**
- put a/60 → {a:60}.
- put b/30 → 90/100, {a,b}.
- get a → a is now most recent.
- put c/50 → 140 > 100, evict b (30) → 110, still > 100, evict a (60) → 50. Evicted: b, a. {c:50}.
- put d/40 → 90 ≤ 100, no eviction. Final {c:50, d:40}, 90 KB. (2 for evictions, 2 for final contents, 1 for byte total.)

Full marks require showing that `get(a)` did not save `a`: it refreshed recency, but the 50 KB insert still needed 60 KB of room after evicting b.

---

## Section C

**C1 (5).** Cause: the idempotency key was regenerated per launch, so retries looked like new writes (2). Impact: duplicate orders, support load, possibly double fulfilment (1). Fix: generate the key at enqueue time, store it in the outbox row, and send the server's dedupe header with every attempt; add a unique constraint on the server key (2).

**C2 (5).** Cause: the refresh call presents the expired access token, so it also 401s; and the error is collapsed into a generic message (2). Impact: every user is locked out after the token lifetime (1.5). Fix: refresh with the refresh token only, queue requests during refresh, retry once, and on refresh failure sign out with an explicit message; store the refresh token in secure storage (1.5).

**C3 (5).** Cause: no Android channel, so the notification uses default importance and the user's per-category setting cannot apply (2). Impact: night-time interruptions, muted category ignored, permission revoked (1.5). Fix: create named channels with importance and sound, send `channelId: promotions`, set the collapse key so promos replace rather than stack, and honour quiet hours server-side (1.5).

**C4 (5).** Cause: the cold-start path rejects the host or parses before the router is ready, so the link is dropped and the app shows home (2). Impact: every push from a terminated app is useless — the main use case (1.5). Fix: queue the initial URL until navigation is mounted, allow the configured universal-link hosts in the parser, and test cold start explicitly in the device matrix (1.5).

**C5 (5).** Cause: the OTA runtime version matched but the code imports a native module absent from the old binary; the check was bypassed or the runtime was bumped incorrectly (2). Impact: launch crash for the installed base, unrecoverable without a store update (1.5). Fix: never change native dependencies in an OTA; bump the runtime version with every native change; roll the channel back to the previous update immediately; add a smoke test on the previous binary in CI (1.5).

---

## Section D

**D1 (10).**
- Tables: `inspections` (server_id, version, status, payload, updated_at, dirty), `photos` (local_uri, inspection_id, uploaded), `outbox` (id, operation, payload, key, attempts, status), `meta` (cursor, last_sync).
- Every mutation writes local state and an outbox row in one transaction; the key is `device_id:sequence` and is reused on retry.
- Photos upload first, then the inspection referencing their server IDs; a failed photo blocks the inspection rather than sending a broken reference.
- Conflict policy: server-authoritative with version check. If the server version is newer and the fields differ, the server returns both copies; the app marks the record `conflict` and shows a comparison screen. Never silent last-write-wins for inspection data.
- Sync UI: "Saved on device", "3 changes waiting", "Syncing", "Last synced 12 min ago", "Needs your review (1)". A manual retry, and a non-blocking banner. Pending work is never discarded on logout.
- Marks: 4 model, 2 key/order, 2 conflict, 2 UX.

**D2 (8).**
- Permission requested when the technician accepts their first assignment ("Get assignments as soon as they are sent"), not at launch. Denial is respected; the app explains the in-app inbox instead.
- Payload: notification (title/body) + data `{type: "assignment", id}`; collapse key `assignment:<id>`; channel `assignments` with high importance, plus a `promotions` channel that is low importance and muted by default.
- Routing: `/assignments/:id`; invalid or missing id → `/assignments`; signed-out → login, then continue to the target.
- Denied or delayed: the inbox refreshes on foreground and on pull; assignment count is shown in the tab bar. Push is never the only path.
- Cold start handled by queueing the initial URL until the router mounts.
- Marks: 2 permission, 2 payload/routing, 2 fallback, 2 channels/collapse.

**D3 (7).**
- Versioning: marketing version per release, monotonic build number in CI, runtime version bumped on any native change.
- Profiles: development (dev client), preview (internal, staging API), production (store, production API); environment shown in-app for non-production builds.
- Signing owned by the client's Apple/Google accounts; credentials in EAS under their organisation; recovery documented.
- Rollout: internal → 10% → 50% → 100%, watching crash-free sessions and the assignment-completion funnel; previous binary kept releasable.
- OTA: JS fixes only, staged channel, tested against the current and previous binary; rollback by republishing.
- Matrix: low-end Android, mid-range Android, one older iPhone; largest font, dark mode, screen reader pass.
- Drills: (1) client engineer bumps the build and ships a preview, (2) performs an internal release and a rollback, (3) rotates a credential and confirms the pipeline still builds.
- Marks: 2 versioning/profiles, 2 ownership, 2 rollout/OTA, 1 drills and matrix.

---

## Marking summary

| Section | Marks | Pass suggests |
|---|---|---|
| A | 25 | 17 |
| B | 25 | 17 |
| C | 25 | 17 |
| D | 25 | 17 |
| **Total** | **100** | **70** |

Deduct one mark per answer that names a tool but not the decision it supports. In D, a design that makes push the only notification path, or that silently overwrites a conflict, cannot exceed half marks regardless of detail.
