# Trade-offs and decision records

> A design is only as good as the trade-offs it names. The decision record is the artefact that keeps those trade-offs visible after the meeting.

## Every design is a set of trades

- Consistency versus latency.
- Simplicity versus flexibility.
- Cost versus reliability.
- Speed of delivery versus speed of change.
- Coupling versus duplication.

A design that claims to avoid all costs has not looked. The review's job is to make the trades explicit and decide who accepts them.

## The trade-off table

For each significant choice:

| Choice | Gives | Costs | Reversible? |
|---|---|---|---|
| Single Postgres | simplicity, transactions | vertical limit | years |
| Queue for email | fast requests | eventual delivery | days |
| Cursor pagination | stable, fast | no random access | days |
| UUID v7 ids | safe, sortable | 16 bytes per key | weeks |
| Optimistic locking | no lock waits | conflict UI | days |

Reversibility is the column teams forget, and it changes the decision: a reversible choice can be made quickly and tested; an irreversible one deserves a review.

## Type 1 and Type 2 decisions

- **Type 1**: hard to reverse, high impact. Slow down, gather evidence, decide in writing.
- **Type 2**: easily reversed. Decide fast, run the experiment, move on.

Treating a Type 2 decision like a Type 1 wastes a month; the reverse causes a rewrite. Name the type in the record.

## The decision record

```text
# 012 Use the transactional outbox instead of direct publish

Status: accepted
Date: 2027-09-21
Owner: A. Patel
Type: 2 (reversible within a sprint)

## Context
Order events were published after commit; a crash between the two lost the event.
Volume is ~40 events/s with one consumer.

## Options
1. Publish after commit (status quo): simple, lossy.
2. Outbox table + relay: atomic, one more table and job.
3. Broker with transactional produce: strongest, new infrastructure.

## Decision
Option 2. A table is transactional with the order; the relay is 40 lines.

## Consequences
- One extra table and a relay job to monitor.
- Events are at-least-once; the consumer deduplicates by event id.
- Revisit above ~500 events/s, or if a second consumer needs its own replay.

## Links
PR #412, runbook section 4
```

That is the whole format. It takes fifteen minutes and saves days.

## What makes a record good

- It states the constraint that forced a choice.
- It lists options, including the one rejected for good reasons.
- It says what would make you revisit.
- It names an owner and a date.
- It links to the code and the runbook.

## What makes it useless

- Written months later as a justification.
- A list of technologies with no reasoning.
- No consequences, so nobody knows what it costs.
- No revisit trigger, so it is never revisited.
- Locked in a wiki nobody reads; keep it in the repository.

## Arguing about a decision

- Ask what evidence would change the position.
- Separate reversible from irreversible.
- Make the cost explicit: time, money, complexity, risk.
- Prefer the option that can be tested cheapest.
- Record the decision and the dissent, and move on.

Disagreement is useful; repeated disagreement after a recorded decision is a process problem.

## The architecture summary

Every system needs one page that a new engineer can read:

- The five decisions (Chapter 1) and their answers.
- A diagram of components and data flows.
- The consistency model per operation.
- The failure behaviour per dependency.
- The capacity numbers and the next bottleneck.
- The decisions log, linked.

That page is the architecture. The diagrams are illustrations of it.

## The review test

A design document passes when a reader can answer:

- What problem does this solve, in one sentence?
- What are the two hardest trade-offs, and who accepted them?
- What breaks first, and what happens then?
- What would make us change this design?
- Where is the record of each decision?

If those five have answers, the review is over. If not, the meeting is a conversation, not a decision.

:::practice "Record one decision"
1. Take a choice you made recently and write the nine-line record.
2. Mark it Type 1 or 2, and say why.
3. List the option you rejected and its cost.
4. Write the revisit trigger.
5. Link it from the architecture summary.
:::

:::resources
WATCH | Trade-offs and decision records — ADRs that survive (search: architecture decision record adr tradeoffs) | https://www.youtube.com/results?search_query=architecture+decision+record+adr+tradeoffs | write the record format
READ | Michael Nygard on ADRs | — | compare your format
:::

:::checklist
- Significant choices are recorded, with options and consequences.
- Each record names a type, an owner, and a revisit trigger.
- Records live in the repository and link to code and runbooks.
- One architecture page summarises the five decisions and the numbers.
- A reader can answer the five review questions from the docs alone.
