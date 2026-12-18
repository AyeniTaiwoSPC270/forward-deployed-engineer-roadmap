# FDE-320 — System Design I · Answer book

Model answers with mark allocation. Arithmetic must carry units; a correct number with no working earns half.

---

## Section A

**A1 (5).** Unit of work (decides retries and ordering); source of truth per field (decides consistency and joins); consistency contract (decides latency and coordination cost); behaviour under slowness (timeout, queue, degrade, or fail); growth plan (the first bottleneck at 10×). One mark per decision plus one for a consequence.

**A2 (5).** A 200 tells every proxy, retry library, and client SDK that the request succeeded; failures become invisible to monitoring and unretryable (2). Use the status that matches the outcome, with a stable machine code, a human message, and the offending field where relevant (2). Errors must not leak stack traces or internal identifiers (1).

**A3 (5).** `concurrency = QPS × latency` — in-flight requests are the product of arrival rate and time in system (2). Queueing is non-linear: M/M/1 latency is `base ÷ (1 − utilisation)`, so 90% utilisation is 10× the service time, and a small spike past 100% builds an unbounded queue (3).

**A4 (5).** Read-after-write shows the old value → route that user to the primary or pass a version token. A just-created row 404s → read-your-writes token or a short primary window. A count briefly decreases → monotonic reads or a version check. Any three with their fix.

**A5 (5).** Liveness: is the process alive, restart it if not. Readiness: can this instance serve traffic, remove it from the load balancer if not (2). If one endpoint serves both roles, a slow dependency fails readiness, the orchestrator restarts healthy instances, and the outage cascades (3).

**A6 (5).** It adds a shard key that is hard to change, cross-shard queries and transactions, and rebalancing/residency operations; it also multiplies operational surface (3). Exhaust indexes, query shape, pooling, caching, archiving, and read replicas first (2).

---

## Section B

**B1 (5).** 80,000 × 6 = 480,000 actions/day ÷ 86,400 = 5.56/s × 5 = **27.78 rps** (2). Concurrency = 27.78 × 0.120 = **3.33** (1.5). Per instance at 60%: 24 rps; ceil(27.78 ÷ 24) = **2 instances** (1.5).

**B2 (5).** 20,000 × 1,500 = 3.0 × 10⁷ B/day (1). × 365 = 1.095 × 10¹⁰ (1). × 1.4 = 1.533 × 10¹⁰ (1). × 3 = 4.599 × 10¹⁰ B = **46.0 GB** (2).

**B3 (5).** 30 × 24 × 60 = 43,200 min × 0.0005 = **21.6 minutes** of budget (2). Burn = 0.005 ÷ 0.0005 = **10×** (2). Short-window: 10 is ≥ 6 but < 14.4 → **ticket** (1).

**B4 (5).** One mark per row.
- Balance — strong; no stale window.
- Buyer's order status — read-your-writes; ≤ 2 s for the buyer, eventual for others.
- Product search — eventual; 60 s.
- Viewing counter — eventual; 30–60 s is fine.
- Profile after edit — read-your-writes; ≤ 1 s, then eventual.

**B5 (5).** Page 1: items 1–20, cursor "20". Page 2: 21–40, cursor "40". Page 3: 41–45, cursor `null` (3). Cursor pagination anchors to the last seen key, so a new item at the front does not shift the window: no duplicate and no skipped row (2). The trade-off is that the new item is not seen until refresh.

---

## Section C

**C1 (5).** Cause: N+1 queries — one per order for customer or lines; database CPU is low because the cost is round trips (2). Impact: p95 1.8 s and a list that degrades linearly with page size (1.5). Fix: join or batch-load (one query for the page), select only needed columns, add the covering index, and assert query count in a test (1.5).

**C2 (5).** Cause: retries without backoff or jitter — a synchronised retry storm; recovery is immediately re-killed (2). Impact: permanent outage from a transient fault (1.5). Fix: exponential backoff with jitter, a retry budget, a circuit breaker to fail fast, and server-side load shedding with `Retry-After` (1.5).

**C3 (5).** Cause: offset pagination over a changing set — an insert at the front shifts every row by one (2). Impact: duplicated and skipped items, the classic "missing post" complaint (1.5). Fix: keyset/cursor pagination on `(created_at, id)` with a deterministic tiebreaker (1.5).

**C4 (5).** Cause: 40 × 10 = 400 potential connections against a 100 limit (2). Impact: pool wait, timeouts, and an outage that looks like database slowness (1.5). Fix: a pooler (PgBouncer) in transaction mode, a smaller per-instance pool sized to concurrency, and a connection budget in the deploy config (1.5).

**C5 (5).** Cause: reads are routed to a random replica, so read-your-writes is not guaranteed (2). Impact: the user believes the save failed and re-submits (1.5). Fix: sticky read-your-writes for the session (primary or a caught-up replica) using a version token, or return the new version and require it on the next read (1.5).

---

## Section D

**D1 (8).** Functional: upload, list/filter, comment, approve/reject with reason, audit trail, retention. Assumptions: 200 staff × 40 documents/day = 8,000 document-views/day; peak factor 4 over a 6-hour business window → about 1.5 rps of API traffic; 500 new documents/day at 50 MB average 5 MB = 2.5 GB/day. Year one ≈ 900 GB of objects + 20 GB metadata; year seven ≈ 6.4 TB objects + 140 GB metadata. Working set: open documents and their metadata, a few GB of cache. Marks: 3 scope, 3 estimates, 2 assumptions stated.

**D2 (7).**
- `POST /documents` (presigned upload URL, returns id), `GET /documents?status=&cursor=`, `GET /documents/{id}`, `POST /documents/{id}/comments`, `POST /documents/{id}/decision` with `Idempotency-Key`.
- Tables: `documents` (id, status, version, owner, object_key, created_at, deleted_at), `comments` (id, document_id, author, body, created_at), `decisions` (id, document_id, decision, reason, actor, version, created_at), `audit_log` (append-only), `outbox`.
- Indexes: `documents(status, created_at, id)`, `comments(document_id, created_at)`, unique `decisions(document_id, version)`.
- Bytes in object storage; the database holds the key, checksum, size, and content type; signed URLs with short expiry.
- Approval: version check (409 on stale), idempotency key stored with the response, audit write in the same transaction as the decision, event via outbox.
- Marks: 3 API, 2 model, 2 idempotency/audit.

**D3 (6).** Decisions and audit — strong, on the primary, in one transaction. Document metadata — read-your-writes for the uploader. Lists and counts — eventual, 30 s. If the audit write fails, the decision fails: return 503 and let the reviewer retry with the same key; never record an approval without its audit row. If object storage is slow, the metadata and comments still work; previews show a placeholder and the upload UI shows progress and retries with the same object key. Marks: 3 tiers, 2 audit, 1 storage degradation.

**D4 (4).** Alerts: decision endpoint error rate against its SLO, audit-write failures (any), and upload success rate. Runbook for audit failure: check database health, confirm the transaction boundary, replay the outbox, verify the decision count matches the audit count. Not in v1: real-time collaboration, OCR, e-signature integrations, multi-region, and a custom viewer.
- Marks: 2 alerts, 1 runbook, 1 scope discipline.

---

## Marking summary

| Section | Marks | Pass suggests |
|---|---|---|
| A | 25 | 17 |
| B | 25 | 17 |
| C | 25 | 17 |
| D | 25 | 17 |
| **Total** | **100** | **70** |

A design that puts the approval and its audit record in separate transactions cannot exceed half marks in D, regardless of detail.
