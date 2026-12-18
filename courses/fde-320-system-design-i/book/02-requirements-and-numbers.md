# Requirements and numbers

> A design review that begins with boxes begins in the wrong place. Begin with the flows, the numbers, and the constraint that will not move.

## The four kinds of requirement

**Functional.** What the system does, in user language: "a technician records an inspection offline and it appears in the office within five minutes".

**Non-functional.** The qualities: latency, availability, durability, consistency, privacy, cost.

**Scale.** The numbers now and at the horizon: users, requests, records, bytes, tenants.

**Constraints.** What cannot change: an existing database, a vendor contract, a regulation, a team of four, a deadline in March.

Write all four. A design that satisfies the first and ignores the rest is a sketch.

## Functional requirements as flows

List five to ten core flows, each with an actor, an action, and a result:

- A customer places an order.
- A dispatcher assigns a job.
- A technician submits an inspection offline.
- An admin refunds a payment.
- A nightly job reconciles stock.

Then, for each, note the volume and the criticality. The refund flow, run twice a day, can be slower and simpler than the order flow, run 40 times a second. Designing them identically wastes effort.

## Non-functional requirements with numbers

Replace adjectives with values, and state where the number came from:

| Requirement | Target | Source |
|---|---|---|
| Read latency | p95 under 200 ms | user research says 300 ms feels slow |
| Write durability | zero acknowledged loss | financial |
| Availability | 99.9% monthly | contract |
| Consistency of balance | strong | audit |
| Data retention | 7 years | regulation |
| On-call coverage | business hours, P1 24/7 | team size |

If the source is "we guessed", say so. A guessed number that is labelled can be revised; an unlabelled one becomes a myth.

## The latency budget

A user-facing target decomposes into a budget:

```text
Total 300 ms
  network to edge        40 ms
  auth and routing       10 ms
  application logic      60 ms
  database reads (3)     90 ms
  serialisation          20 ms
  network to client      40 ms
  margin                 40 ms
```

Now every component has a number to meet, and a slow one is visible. Without a budget, "the page is slow" has no owner.

## Availability arithmetic

Availability compounds across dependencies:

- 99.9% per service, three serial dependencies: about 99.7% overall.
- 99.9% with a hard dependency on a 99.5% vendor: 99.4% at best.

So either reduce the serial chain, or design the vendor call to be non-blocking. The arithmetic makes the argument, and it is usually the argument that changes the design.

Also convert percentages to time: 99.9% is 43 minutes a month; 99.95% is 22 minutes; 99.99% is 4 minutes. A team that has not counted its minutes cannot promise them.

## Scale numbers

For each flow, estimate:

- **Requests per second** at peak: daily active users × actions per session ÷ peak-hour seconds × peak factor (often 2–5).
- **Reads per write**: usually 10–100 for consumer products.
- **Payload size**: average and p95, in bytes.
- **Storage per record per day**, and the retention period.
- **Growth**: the same numbers at 10× and at 100×.

Rough is fine. A wrong number written down can be corrected; an absent number cannot be discussed.

## The constraint that does not move

Every project has one:

- The client's ERP cannot change, so its schema is your schema.
- The deadline is a regulatory date, so scope moves, not time.
- The team is four people, so the number of services is bounded.
- The budget is $200 a month, so the architecture is one database and one app server.

Name it, and design around it. A design that ignores the immovable constraint is not a design, it is a wish.

## Requirements that conflict

The normal case:

- Strong consistency versus low latency.
- Rich offline versus simple sync.
- Flexibility versus operability.
- Speed to launch versus cost of change.

A design review that does not name a conflict has not looked hard enough. Naming it lets the client choose, which is the correct place for a business trade-off.

## Write it in one page

The requirements page:

```text
Flows: (5–10 bullets, with volume)
Latency: p95 200 ms reads, 500 ms writes
Durability: no acknowledged loss
Availability: 99.9%
Consistency: strong for money, eventual for feed
Scale: 40 rps peak now, 400 rps at horizon
Constraints: existing Postgres, team of 4, launch in March
Out of scope: multi-region, mobile app, analytics
```

One page, agreed with the client, becomes the reference for every later decision. When someone asks for a new feature, the page says whether it fits.

## The failure to avoid

The most common requirements failure is not a missing number. It is a design that solves a problem nobody stated:

- Sharding for 40 requests per second.
- A microservice split for a team of three.
- Event sourcing for a CRUD form.
- Multi-region for a single-country client.

Complexity has a cost every day. Requirements work is how you avoid paying it for a problem you do not have.

:::practice "Write the one page"
1. List five core flows with a volume estimate each.
2. Set three non-functional targets with a source.
3. Decompose one latency target into a budget.
4. Compute availability for your serial chain.
5. Write the immovable constraint and the out-of-scope list.
:::

:::resources
WATCH | Requirements and numbers — flows, budgets, and constraints (search: system design requirements non functional latency budget) | https://www.youtube.com/results?search_query=system+design+requirements+non+functional+latency+budget | write the four requirement kinds
READ | the chapter's latency budget after the video | — | build one for your page
:::

:::checklist
- Core flows are listed with volumes and criticality.
- Non-functional targets are numbers with a stated source.
- A latency budget assigns a number to each component.
- Availability is computed across the serial chain, in minutes per month.
- The immovable constraint and the out-of-scope list are written.
