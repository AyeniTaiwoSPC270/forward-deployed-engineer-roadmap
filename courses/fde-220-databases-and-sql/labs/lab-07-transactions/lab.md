# Lab 7 — A transfer that cannot half-happen

**6 hours · 19 hidden tests · pass 70**

## Goal

Build `transfer.py`: apply a list of money transfers in **one** transaction, abort the whole run if any step has insufficient funds, and make a repeated request idempotent. The tests run your program as a subprocess against a real SQLite file and then inspect the database.

This is the lab that separates "I know what `commit` does" from "I can defend a write path".

## Required interface

```
python transfer.py <input.json>
```

```json
{
  "db": "accounts.db",
  "request_id": "req-2026-05-01-001",
  "transfers": [
    {"from": 1, "to": 2, "amount": 30},
    {"from": 2, "to": 3, "amount": 25}
  ]
}
```

stdout: exactly one JSON object, in this shape:

```json
{"status": "committed", "balances": {"1": 70, "2": 5, "3": 125}, "failed_step": null}
```

`status` is `committed`, `rolled_back` or `duplicate`. `failed_step` is the zero-based index of the transfer that failed, or `null`. `balances` maps every account id (as a string) to its balance after the run, ordered by id.

Exit codes: `0` for all three statuses, `64` usage, `65` bad input.

## Provided schema

The harness creates this before running you:

```sql
create table accounts (id integer primary key, balance integer not null check (balance >= 0));
create table transfers_log (request_id text primary key, applied_at text not null);
```

## Rules

1. **One transaction for the whole list.** If step 2 fails, step 1 must not be visible afterwards.
2. **Check funds inside the transaction.** Read the source balance, compare, then update. Do not trust a balance read before `begin`.
3. **Use `begin immediate`** so the write lock is taken before you read, and `timeout` on the connection.
4. **Idempotency.** If `request_id` is already in `transfers_log`, apply nothing and report `duplicate`, with the current balances.
5. **Validation.** A negative or zero amount, a non-integer amount, `from == to`, a missing account, a non-list `transfers`, or a missing `request_id` is a bad input (`65`) with no database change.
6. **No partial output.** Print one JSON object and nothing else.

## Acceptance criteria

1. A successful run commits every step and reports the resulting balances.
2. A run that fails at step *i* leaves every balance exactly as it was, and reports `failed_step: i`.
3. Re-running the same `request_id` reports `duplicate` and changes nothing — including after a rollback, which must not record the request.
4. Validation failures exit `65` and touch no rows.
5. The database is opened with a timeout, and the transaction takes the write lock before reading.
6. stdout parses as JSON in every `0` case.

## Marking

Atomicity 25 · correct balances 20 · idempotency 25 · validation and exit codes 20 · locking and timeout 10.

## Hint ladder

1. `sqlite3.connect(db, timeout=5, isolation_level=None)` gives you explicit `begin immediate` / `commit` / `rollback`.
2. Read the balance with `select balance from accounts where id = ?` *after* `begin immediate`.
3. On failure: `rollback`, then re-read balances for the output. The transaction has already undone everything.
4. Insert into `transfers_log` as the last statement before `commit` — if you insert first and roll back, the request id is (correctly) gone too, which is what criterion 3 asks for.
5. `dict` preserves insertion order; build balances by iterating `select id, balance from accounts order by id`.
6. `json.dumps` with `str` keys gives you the exact output shape.

## Professional detail

Two properties are being tested and only one of them is about SQL. Atomicity is the database doing its job. Idempotency is you doing yours: a retried request, a double-clicked button, a webhook delivered twice, and a timeout where the client does not know whether the commit happened. A transfer endpoint without a request id is a duplicate payment waiting for a bad network — which is precisely the bug that gets escalated to the forward-deployed engineer at 2 a.m.
