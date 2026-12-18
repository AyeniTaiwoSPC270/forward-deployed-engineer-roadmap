# Sagas and the outbox

> One transaction cannot span two services. A saga replaces it with a sequence of local transactions and a set of compensations that must also be correct.

## The problem, precisely

A checkout touches inventory, payment, and orders. A single database transaction would make them atomic; it also requires one database and one lock across everything, which is why it does not exist at scale.

So the work becomes a sequence:

1. Reserve stock.
2. Authorise payment.
3. Confirm the order.
4. Send the receipt.

Each step commits locally. If step 3 fails, steps 1 and 2 must be undone.

## The saga

A saga is a state machine with forward steps and compensations:

```text
reserve_stock      ↔ release_stock
authorise_payment  ↔ void_authorisation
confirm_order      ↔ cancel_order
send_receipt       ↔ (no compensation; a receipt for a cancelled order is a support call)
```

Rules:

- Every step is idempotent, keyed by the saga id and step.
- Every step has a compensation, even if the compensation is "raise an alert".
- The saga state is durable, in a table, with the current step.
- A failed step triggers the compensations in reverse order.
- A crash resumes from the stored state.

## Orchestration or choreography

**Orchestration**: a coordinator calls each step and knows the sequence. Easier to reason about, easier to see the state, one place to look when it breaks.

**Choreography**: each service listens for events and reacts. Looser coupling, harder to see the whole flow, and easy to create cycles.

For client work, orchestration is usually the right choice: the flow is visible, the failure is debuggable, and there is one place to add a step.

## The outbox, revisited

The outbox is what makes each step publish reliably (Chapter 11 of the integrations book):

```ts
await db.transaction(async (tx) => {
  await tx.update(saga, { step: 'payment_authorised', status: 'running' });
  await tx.insert(outbox, { topic: 'saga.step', payload: { sagaId, step } });
});
```

The relay publishes, the next step consumes, and the process can die at any point without losing the intent.

Without the outbox, "commit then publish" loses messages, and a saga stalls in a state nobody can explain.

## Idempotency of every step

A step will be executed more than once:

- The consumer crashes after the effect, before the ack.
- The coordinator retries after a timeout.
- A duplicate message arrives.

So each step is keyed and idempotent:

- `reserve_stock(saga_id, order_id)`: if a reservation exists for the saga, return it.
- `authorise_payment(saga_id)`: the payment provider key is `saga:<id>:auth`.
- `confirm_order(saga_id)`: an upsert on the saga's order.

A non-idempotent step turns a retry into a double reservation, which is exactly the failure the saga exists to prevent.

## Timeouts and stuck sagas

A saga can stall:

- A step never replies.
- A consumer is down.
- A compensation fails.

Design for it:

- A timeout per step, with a retry policy.
- A `stuck` state after N minutes, alerted.
- A reconciliation job that finds sagas with no progress and either retries or compensates.
- A manual resolution path for the rare case that needs a human.

A saga with no timeout is a saga that will silently stall on a Saturday.

## Compensations that are not perfect

- A voided authorisation may still appear on a statement.
- A released reservation may allow overselling in the gap.
- A cancelled order may have shipped.

Compensations reduce harm; they do not restore the past. Document what each compensation does and what it does not, and make the customer-facing message honest.

## When not to use a saga

- If one service can own all the state, do that instead. It is simpler and stronger.
- If the operations can be reordered so a failure is harmless, do that.
- If a short lock across the systems is acceptable, a distributed transaction might be simpler — but check the operation cost.

A saga is the right tool when the business process genuinely spans services and the compensation is meaningful.

## Observability for sagas

- A view of every saga: id, current step, age, status.
- Counts by step and status, with a stuck count.
- The full history per saga, so support can answer "where is my order?".
- Alerts on stuck sagas and on compensation failures.

The saga table is the product's state; a support person should be able to read it.

## Testing sagas

- Happy path: all steps, final state.
- Failure at each step: compensations run, no partial state.
- Crash after each step: resume from the stored state.
- Duplicate message per step: one effect.
- Compensated saga retried: no double compensation.
- Stuck saga: the reconciliation job resolves or alerts.

The matrix is larger than a normal test, and it is the only way to trust a distributed flow.

:::practice "Draw and test one saga"
1. Write the four steps and their compensations.
2. Store the saga state and use the outbox for each step.
3. Make each step idempotent by saga id.
4. Add a timeout and a stuck detector.
5. Test a failure at each step and confirm no partial state.
:::

:::resources
WATCH | Sagas and the outbox — compensation and idempotent steps (search: saga pattern orchestration compensation microservices) | https://www.youtube.com/results?search_query=saga+pattern+orchestration+compensation+microservices | list three compensations
READ | the chapter's state machine after the video | — | draw your own
:::

:::checklist
- The saga is an explicit state machine, stored durably.
- Every step is idempotent, keyed by the saga id.
- Each step publishes through the outbox.
- Timeouts, stuck detection, and a resolution path exist.
- Failure at every step is tested, including compensation.
