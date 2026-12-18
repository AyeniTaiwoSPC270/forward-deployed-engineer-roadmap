# Decision records and design documents

> An ADR is done when a successor can predict which of two future changes the team will refuse. A design doc is done when a reviewer can point to the sentence that makes the design wrong.

## The decision record: four things and no more

A minimal, durable ADR:

```
# 0007 Use webhooks for order updates

Status:   accepted, 14 March 2027
Context:  Polling adds up to 15 minutes of delay; customers complain;
          we poll 40,000 orders an hour and it costs $180/month.
Decision: Push events to client endpoints via webhooks.
Options:  (a) faster polling — rejected, still 2 min delay, no cost saving
          (b) message queue per client — rejected, 6 weeks, clients cannot operate
Consequences: clients must expose an endpoint and handle retries;
          we must sign payloads and retry for 24 hours; polling stays for
          two legacy clients until Q4.
```

That is the whole format: context, decision, options, consequences. Anything longer is usually a design doc wearing an ADR's clothes, and will not be read by the person who needs it.

## Status is the most important field

Records are not deleted when they stop being current. They move through states:

- **Proposed** — under discussion, not binding.
- **Accepted** — the team will build this way; reviewers cite it.
- **Superseded by 0014** — kept for history with a link forward.
- **Deprecated** — the surrounding system is gone.

The link forward matters more than it appears. A successor reading 0007 must be able to see that 0014 replaced it, or they will implement a decision the team abandoned two years ago. Numbered, immutable, linked records are a git-history for judgement.

## When to write one

Write an ADR when the decision is **expensive to reverse**, **contested**, or **surprising to a newcomer**. In practice:

- a technology or vendor choice;
- a data model or schema decision that constrains later features;
- a security or compliance trade-off;
- a deliberate deviation from an obvious approach (why we do not use the queue);
- anything a client asked about twice.

Do not write one for reversible choices. "We used tabs" does not need a record, and a repository full of trivia trains readers to skip them.

## The consequence section is the payload

Anyone can record a decision. The value is in naming what it costs: "clients must expose an endpoint", "we cannot support orders older than 90 days", "the migration locks writes for two minutes".

Write consequences as facts a future engineer can act on:

- What becomes harder.
- What becomes impossible.
- What new operational responsibility exists, and who carries it.
- What would make us revisit this.

That last line — "revisit if more than 20% of clients cannot expose an endpoint" — turns a static record into a monitored assumption. It is the difference between a document and an instrument.

## The design document

A design doc argues for a design before it is built. It is read once, by people with opinions, in about twenty minutes. Its structure:

```
Summary            three sentences, the proposal and its cost
Problem            what is wrong today, with numbers
Goals / non-goals  what this must and must not do
Proposal           the design, with a diagram
Alternatives       at least two real ones, and why they lose
Risks              what could go wrong, and the mitigation
Rollout            stages, flags, migration, rollback
Open questions     what you want reviewers to decide
```

The two sections that do the most work are **non-goals** and **alternatives**. Non-goals stop the review from expanding into a different project. Alternatives prove you looked, and they are what a reviewer checks first: a design doc with no alternatives reads as a preference, not a decision.

## Making review productive

Design review fails when it becomes line-editing. Three mechanisms that keep it useful:

1. **Circulate 48 hours ahead, with three questions you want answered.** "Is the migration strategy safe? Have we missed a consumer of this table? Is the rollout staged correctly?"
2. **Review the proposal and the risks, not the wording.** Mark wording comments separately and after.
3. **Record the outcome as an ADR.** If the review changed the design, the change and its reason belong in a record, or it will be re-argued next quarter.

## Writing a design you are unsure about

Say so, precisely. "We are confident the read path is fine; we are not confident about write contention under 3× load, and we have not tested it." A design doc that hides its uncertainty gets approved and fails later; one that names it gets a reviewer to help.

Confidence statements are cheap and they buy enormous credibility. The engineer who says "I do not know yet, here is how we will find out by Friday" is trusted more than the one who is always certain and sometimes wrong.

## The design doc that stops a bad project

The most valuable design document in forward deployed work is often the one that recommends **not building** the thing. Structure it the same way, with the proposal being the alternative:

> We recommend integrating with the provider's existing dashboard rather than building a custom one. Building costs 6 weeks and creates a component the client's team cannot maintain; the dashboard covers 80% of stated needs, and the remaining 20% can be handled by a nightly export. Revisit if the provider raises prices or drops the export.

That document is worth more than the code it prevented, and it is written with exactly the same discipline.

## Where they live, and how they stay read

Records belong in the repository, next to the code they describe: `docs/adr/0007-webhooks.md`. Reviewed in pull requests, versioned with the system, and searchable in the same place as the source.

Three habits that keep them alive: number sequentially and never reuse a number; link every ADR from the design doc and from the module it governs ("see 0007"); and at each quarterly review, read the accepted ones and check that reality still matches. A record whose stated consequence has come true — or been quietly avoided — is the most useful input to the next decision.

:::practice "Write one record and one design"
1. Take a decision from your current project that someone will question in six months.
2. Write the ADR in context / decision / options / consequences, with a revisit trigger.
3. Take a change you want to make and write a two-page design doc: summary, problem with numbers, goals, non-goals, proposal, two alternatives, risks, rollout, open questions.
4. Give it to one person with three questions. Record what changed and why, as an ADR.
:::

:::resources
WATCH | Architecture decision records and lightweight design docs (search: architecture decision record ADR design doc review) | https://www.youtube.com/results?search_query=architecture+decision+record+ADR+design+document+review | write one ADR while watching
READ | the chapter once more after the video | — | find the decision your project never recorded
:::

:::checklist
- Records contain context, decision, options, and consequences, in that order.
- Status and supersession links are used; nothing is deleted.
- Every ADR names what would make the team revisit it.
- Design docs have non-goals and at least two real alternatives.
- Review changed something, and the change was recorded.
