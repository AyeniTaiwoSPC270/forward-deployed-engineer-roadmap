# Interfaces between teams

> Inside a team, a misunderstanding costs a conversation. Between teams, it costs a quarter. The interface — the contract, the SLA, the ticket, the meeting — is the engineering artefact that keeps that cost down.

## Why cross-team work fails

Five failure modes, none of them technical.

**Different definitions of done.** Your team considers the API done when it returns 200; theirs considers it done when it is documented, authenticated, rate-limited, monitored, and supported. Both are reasonable; nobody wrote them down.

**Hidden dependencies.** You depend on their service, they depend on your data, and the cycle is discovered at integration time. A dependency graph drawn once would have shown it.

**Queueing at the boundary.** Work that needs two teams waits for both. A two-day task with a one-week review queue on each side takes two weeks, and the delay is invisible in both teams' plans.

**Ownership gaps.** The piece that belongs to nobody — the integration test, the shared schema, the credential rotation — is the piece that breaks.

**Communication latency.** A question asked in the wrong channel, at the wrong time, in the wrong timezone, becomes a day. Multiply by ten questions and the project is a month late for no technical reason.

## Writing an interface down

An interface agreement fits on one page, and the page does more than any meeting. Seven sections.

1. **What it does**, in one sentence, from the caller's point of view.
2. **The contract**: methods, inputs, outputs, error cases, and what is guaranteed.
3. **The limits**: rate limits, payload size, timeouts, concurrency.
4. **The dependency direction**, and what happens if either side is down.
5. **The versioning and deprecation policy.**
6. **The owners**, by name or rotation, and how to reach them.
7. **The evidence**: where the tests, dashboards and docs live.

The contract section is where the value is. "Returns the user's orders" is not a contract. "Returns up to 100 orders, newest first, `404` if the user does not exist, `200` with an empty list if they have none, p95 under 200 ms at 50 rps" is a contract, and every clause of it prevents a future argument.

## Contracts as tests

A document drifts; a test does not. The strongest cross-team agreement is a **contract test**: a test in the consumer's repository that runs against the provider's published examples or a mock generated from the provider's schema.

```python
def test_orders_contract():
    body = client.get("/users/42/orders").json()
    assert set(body) == {"orders", "next_cursor"}
    assert all({"id", "total_cents", "created_at"} <= set(o) for o in body["orders"])
    assert isinstance(body["orders"][0]["total_cents"], int)
```

Consumer-driven contract testing (Pact and similar tools) automates this: the consumer publishes its expectations, the provider's CI verifies them, and a breaking change fails the provider's build rather than the customer's integration.

If you cannot adopt a tool, the cheap version works: a shared examples file, and both sides' tests read it. The point is that the contract has an executable definition, not that it has a particular brand.

## Dependencies and the critical path

Draw the dependency graph before planning, not after the first integration failure. Boxes for services, arrows for "needs", and a mark on the critical path — the longest chain of waits.

Two rules follow.

**Prefer acyclic.** A cycle means two teams must release together, forever, and a deadlock is always one delay away. Break cycles with an event, a copy, or an owned boundary.

**Attack the critical path, not the busy team.** A team at 100% utilisation on non-critical work is not the constraint. The chain of waits is. Moving one dependency off the path often saves more than making anyone faster.

For each dependency, write: what you need, when you need it, what you will do if it is late. That third column is the one that turns a surprise into a plan.

## Asking well

A good request across a team boundary has five parts, and it fits in a short message.

> "We need the orders endpoint to include `total_cents` (context: finance reconciliation). We need it by the 14th for the pilot. It is currently absent from the response. Is that feasible, and what do you need from us? If it is not feasible by the 14th, we will ship with a computed total and switch later."

Why it works: the ask is specific, the reason is given, the date is explicit, the impact of a no is handled, and the other team can say no without a conflict. Contrast with "can you add total to orders? needed ASAP", which requires three round trips to become actionable.

## When you are the dependency

The same discipline from the other side.

**Publish the contract before the implementation.** Consumers can build against the schema while you build the service.

**Give a date and a status page**, even if the status is "delayed". Silence generates escalation.

**Design for the consumer's failure.** If your service is down and theirs must stay up, you need to agree on the degradation: cached response, queued write, clear error. That is a joint decision, and the time to make it is before the incident.

**Make the first integration cheap.** A sandbox, example credentials, a Postman collection, a five-line quickstart. Every hour you spend here saves a day of someone else's confusion, and it is the cheapest reputation you will ever buy.

## Escalation without drama

Sometimes a dependency will miss a date that matters. The professional sequence:

1. **Tell the owning team first**, privately, with the impact and the date.
2. **Offer to reduce the ask**: a smaller scope, a manual workaround, a temporary endpoint.
3. **If it still slips, tell your own stakeholders early**, with options rather than blame.
4. **Escalate only with the other team's knowledge.** Surprise escalation wins one date and loses a working relationship.

The rule: **never let your stakeholder discover a dependency problem from someone else.** Being the source of bad news is a trust-building act; being the last to know is not.

## The weekly written update

Most cross-team friction is not disagreement; it is missing information, arriving late, in a meeting nobody wanted. A weekly written update costs fifteen minutes and removes most of it.

Five lines, same shape every week:

```text
Shipped: orders export behind a flag, enabled for 2 pilot tenants.
Next: total_cents in the response (needs the billing team's 14th deadline).
Blocked: none.
Risks: if the billing schema slips, we ship a computed total and switch later.
Decisions needed: confirm the pilot tenants by Wednesday.
```

Why this works better than a status meeting. It is asynchronous, so timezones and focus time survive. It is searchable, so the answer to "what did we agree?" is a link rather than a memory. It is written by the person with the most context, not summarised by a project manager who heard it second-hand. And the "decisions needed" line gives every reader an explicit chance to act.

The discipline is in the shape. Shipped, next, blocked, risks, decisions. If a section is empty, write "none" — an omitted section reads as an oversight, and an oversight invites a meeting.

## When the other team is slower than you

Every FDE meets this: your work is ready, and the platform team's review takes three weeks. The instinct is to escalate, or to bypass the queue. Both are expensive.

Three better moves.

**Understand their queue.** Ask what the review criteria are and what typically causes a rejection. Then arrive with a submission that passes first time. Half of a slow review is a submission that needs two rounds.

**Reduce the size of the ask.** A 200-line change with a clear scope reviews in an hour; a 2,000-line change sits for a week because nobody has an hour to spare. Splitting is often faster than escalating.

**Offer to do part of the work.** Write the test, draft the migration plan, prepare the rollback. Reviewers move faster on work that is already 80% done, and the offer itself builds the relationship you will need next quarter.

Escalation has its place: a contractual deadline, a safety issue, a queue that has stopped entirely. Use it for those, not for impatience. A team that escalates weekly gets compliance and loses cooperation, and cooperation is what makes the next request cheap.

## The one-page habit

For every significant cross-team dependency, keep one page: the contract, the owners, the limits, the dates, the fallback. Update it when things change. Link it from the ticket.

It takes twenty minutes and it replaces a hundred messages. More importantly, it converts an oral culture into an artefact, which is the only kind of knowledge that survives a reorganisation — and reorganisations are the one thing every large organisation reliably ships.

:::practice "Draw your dependency graph"
1. List every team or service your current work depends on. For each, write what you need, when, and the fallback.
2. Draw the graph. Find a cycle, or the longest chain of waits.
3. Write a one-page interface agreement for the most fragile dependency.
4. Turn one clause of it into a contract test in your repository.
5. Rewrite a recent vague request as the five-part message. Send the improved version.
6. Identify one place where you are the dependency. Publish the contract and a status before you are asked.
:::

:::resources
WATCH | Interfaces between teams — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+interfaces+between+teams | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every dependency I have is written down with a date and a fallback.
- Contracts have executable tests, not just prose.
- My stakeholders hear about dependency risk from me first.
:::
