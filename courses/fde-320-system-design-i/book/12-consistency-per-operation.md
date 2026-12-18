# Consistency per operation

> "Is it consistent?" is not a question about a system. It is a question about one read, one write, and what the user is allowed to see between them.

## The ladder

From strongest to weakest:

1. **Linearisable**: every operation appears to happen at a single instant, in a global order. Hard, expensive, and rarely needed everywhere.
2. **Serialisable**: transactions behave as if run one at a time.
3. **Read-your-writes**: a user sees their own updates.
4. **Monotonic reads**: a user never goes backwards in time.
5. **Consistent prefix**: reads see a prefix of the write order, without gaps.
6. **Eventual**: replicas converge, eventually.

Most systems need different rungs on different operations, and the design is choosing which.

## The operation table

Write it per entity and per operation:

| Operation | Requirement | Mechanism |
|---|---|---|
| Withdraw from balance | linearisable | single primary, conditional update |
| Show my profile after edit | read-your-writes | route to primary for N seconds |
| Product listing | eventual, 60 s | cached read from replica |
| Order status page | read-your-writes | primary for the user's own order |
| Analytics dashboard | eventual, minutes | warehouse |
| Permission check | linearisable | cache with short TTL plus invalidation |

That table is the whole consistency design, and it is missing from most projects.

## Read-your-writes without a primary read

Routing every read to the primary defeats replication. Alternatives:

- **Sticky reads**: route a user to the primary for a short window after their write.
- **Version tokens**: the write returns a version; reads carry it, and a replica that is behind waits or falls back.
- **Session pinning**: a session sticks to a replica that has caught up.
- **Local echo**: the client shows its own write optimistically, while the read is still stale.

Each has a cost. The version-token approach is the most precise and requires replica version visibility.

## Monotonic reads

A user refreshing a page must not see older data:

- Pin a user to one replica per session.
- Or compare versions and refuse to serve older data.
- Or route to the primary when the replica lags.

Without this, a user sees their new comment, refreshes, and it disappears — the classic "phantom delete" report.

## Replica lag is a number

Measure it, and use it:

- Lag in seconds and in bytes, per replica.
- Alert when it exceeds the staleness the design assumes.
- Route away from a replica that is too far behind.

A design that assumes 100 ms of lag and does not measure it is a design that will eventually serve minutes-old data.

## Transactions and their guarantees

Know what your database actually gives:

- **Read committed** (Postgres default): statements see a snapshot; a transaction can see a change between statements.
- **Repeatable read**: a stable snapshot per transaction, with serialisation failures possible.
- **Serialisable**: full isolation, with retries required.

Write the isolation level next to each transaction that matters. Most bugs come from assuming serialisable while running read committed.

## The anomalies

- **Lost update**: two writers read, both write, one overwrites the other. Fix: conditional update or row lock.
- **Write skew**: two transactions read overlapping data and write disjoint data, violating an invariant. Fix: serialisable, or a constraint.
- **Phantom read**: a query sees new rows on re-execution.
- **Dirty read**: reading uncommitted data. Rare; verify your database does not.

Each has a test: concurrent transactions that must produce a defined result.

## Distributed consistency

Across services, you cannot have a single transaction. The options:

- **Saga**: a sequence of local transactions with compensating actions.
- **Outbox**: the local transaction writes a message; the rest happens asynchronously.
- **Two-phase commit**: rarely, and only when the systems support it well.
- **Single writer**: one service owns the state, others request changes.

For client work, single writer plus outbox covers most cases and is the easiest to operate.

## Consistency and the UI

The UI is part of the consistency model:

- Show a pending state for a write the server has not confirmed.
- Do not show a delete until the server confirms, or show it struck through.
- Label stale data with its age.
- Never silently merge two conflicting values.

A consistent database with a lying UI is still an inconsistent product.

## The honest CAP sentence

CAP says: during a network partition, choose consistency or availability. Most systems are not partitioned most of the time, so the practical model is PACELC: even without partitions, there is a latency/consistency trade-off.

Say it plainly to a client: "when a replica is behind, you can have a fast stale read or a slower correct read; we chose X for this screen and Y for that one."

## Testing consistency

- Two concurrent withdrawals of the full balance: one succeeds.
- A write followed immediately by a read: the new value.
- A read from a lagging replica: labelled or refused.
- A saga with a failure at step two: compensated, no partial state.
- A retry of any step: no duplicate effect.

These five tests cover most of the risk and are cheap to write.

:::practice "Write the operation table"
1. List six operations and their consistency requirement.
2. Add the mechanism for each, in your code.
3. Measure replica lag and alert on it.
4. Test two concurrent writers on the same row.
5. Explain one trade-off to a non-engineer in two sentences.
:::

:::resources
WATCH | Consistency per operation — the ladder and read-your-writes (search: consistency models read your writes linearizable eventual consistency) | https://www.youtube.com/results?search_query=consistency+models+read+your+writes+linearizable+eventual+consistency | list the ladder
READ | your database's isolation documentation | — | check one transaction
:::

:::checklist
- Every operation has a named consistency requirement and mechanism.
- Replica lag is measured, alerted, and routed around.
- Isolation levels are written next to the transactions that need them.
- Distributed writes use one writer plus outbox or a saga.
- The UI shows pending and stale states honestly.
