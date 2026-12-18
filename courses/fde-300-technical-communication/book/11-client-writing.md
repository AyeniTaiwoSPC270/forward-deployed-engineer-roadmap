# Writing to the client

> The client reads your message in a different context from the one you wrote it in: less time, more anxiety, and a manager who wants a date. Write for that reader.

## The message that gets answered

Most client messages fail by burying the ask. The reader finishes, is not sure what is wanted, and defers. The repair is a fixed shape, learned in five minutes and used for the rest of a career:

```
Context     one line: what this is about
Ask         one line: the decision or action you need
By when     a date, and why that date
Detail      three to five lines, or attached
```

Example:

> **Context:** the reporting endpoint needs a decision on caching before Friday's build.
>
> **Ask:** approve a 60-second cache on the reporting endpoint. It cuts p95 from 2.4 s to 240 ms; the trade-off is that reports can be up to a minute stale.
>
> **By when:** Thursday 12:00, so the change makes the Friday deployment.
>
> **Detail:** three lines below, plus the benchmark attached.

Four lines of work for the reader instead of four minutes. That is the mechanism: reduce the cost of the response.

## One ask per message

Multiple asks in one message get one answer, usually to the easiest. If you need three decisions, either make them separately or number them explicitly and ask for a reply per number:

> Three decisions, one line each: (1) approve the cache… (2) confirm the provider contract… (3) choose the rollout date…

Numbered asks can be replied to in one line each, and the thread becomes a record of what was decided.

## Escalation without threat

Escalation is a normal engineering activity and reads as an attack if written badly. The formula that works: **decision, deadline, consequence, no blame**.

> We need a decision on the payment provider by 18 March. If it slips past that date, the go-live moves from 1 April to 15 April, because the certification test takes two weeks. Nothing else is blocked; this is the only critical path item.

Four facts. No "unfortunately", no "as previously mentioned", no implication that someone is failing. The recipient can act immediately, and if they choose to slip, the consequence is already stated in their own inbox.

## Saying no

Engineers avoid writing "no" and instead write long explanations that are read as "maybe". Say no, then give the alternative:

> We cannot add the export feature before go-live without dropping the audit log, which is a compliance requirement. Two options: launch on 1 April without export and add it by 15 May, or delay launch to 8 May and ship both. Our recommendation is the first.

A no with a recommendation is a service. A no without one is an argument.

## Disagreeing in writing without damage

Three moves, in order:

1. **Restate their position fairly**, so they know they were understood: "you want the report to show per-tenant costs, not just totals".
2. **State the new fact**, not your opinion: "the tenancy model does not separate costs at that level; attributing them means introducing a metering table, about three weeks".
3. **Offer a path**: "for launch we can show totals per plan, and add per-tenant attribution in the next quarter".

The structure lets the client keep their goal while changing the plan, which is usually all they wanted. Writing that starts from "that is not possible" makes them defend the goal.

## Bad news, early and in plain terms

Three rules for delivering a slip, a defect, or a cost overrun:

**Early.** The cost of bad news grows with the time it is withheld. A slip announced three weeks before launch is a planning adjustment; announced three days before, it is a crisis and a trust failure.

**Plainly.** Lead with the fact: "the launch will move from 1 April to 22 April". Then what caused it, what is being done, and what it costs. No preamble about how hard the team worked.

**With a plan.** Every bad-news message contains what happens next and what you need. A committed date you can hold is worth more than an optimistic one you cannot, and clients learn this quickly if you are consistent.

## Written updates that build trust

A weekly written update, same time every week, four lines: what shipped, what is in progress, what is at risk, what we need. Twenty minutes to write, and it removes most status meetings.

The "at risk" line is the one that earns the update its place. A weekly note that only reports good news is read as marketing; one that flags a risk three weeks before it becomes a problem is read as professional.

## Register: the client is not your colleague

Small adjustments with disproportionate effect:

- Expand acronyms on first use. The client's staff change, and the reader of your email may be new.
- No internal product names for client-visible things. "Beacon" means nothing to them; "the nightly import job" does.
- Avoid humour in writing about risk, cost, or blame. It travels badly across organisations and languages.
- Write full sentences in client emails, even short ones. Fragments read as abrupt.
- Never forward an internal thread without reading it for the one line that will alarm someone out of context.

## The document the client keeps

Sometimes you write something that outlives the engagement: a specification, a policy, a handover note. Test it against a reader in two years with no access to you: every name expanded, every system linked, every decision dated, every "we" disambiguated into "we, the delivery team" or "we, the client".

A document that assumes a shared "we" becomes unreadable the moment the team changes, which is the moment it matters most.

## Templates for the four recurring messages

Keep these as snippets; the quality of the fourth message in a bad week depends on the template existing:

1. **Decision needed** — context, ask, by when, detail.
2. **Bad news** — fact, cause, plan, cost, ask.
3. **Weekly update** — shipped, in progress, at risk, needed.
4. **Saying no** — restated goal, the constraint, the alternative, the recommendation.

Four templates cover most client correspondence in a delivery engagement, and using them consistently is what makes a client describe you as "easy to work with".

:::practice "Write four client messages"
1. Write a decision-needed message with a real deadline and a one-line consequence of missing it.
2. Write a bad-news message: a two-week slip, the cause, the plan, the cost.
3. Write a no with an alternative and a recommendation.
4. Write a weekly update with one genuine risk flagged three weeks ahead.
5. For each, check: is the ask in the first four lines, and is the register right for the reader?
:::

:::resources
WATCH | Writing to stakeholders and clients clearly (search: client communication writing stakeholders bad news) | https://www.youtube.com/results?search_query=client+communication+writing+stakeholders+delivering+bad+news | write the four templates from memory
READ | the chapter once more after the video | — | find the last client email where the ask was buried
:::

:::checklist
- Every message has context, ask, deadline, and detail, in that order.
- One ask per message, or explicitly numbered asks.
- Bad news leads with the fact, then cause, plan, cost, and ask.
- A "no" comes with an alternative and a recommendation.
- Weekly updates include a real risk line, and they go out on time.
