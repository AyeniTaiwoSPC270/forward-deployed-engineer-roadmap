# Done means something specific

> "Done" is the most abused word in software. It usually means "the code compiles on my machine". The version that matters is the one a customer, an on-call engineer and an auditor would all accept.

## The problem with "done"

A task marked done too early creates a second task that nobody scheduled: the deploy, the monitoring, the documentation, the handover. That work does not disappear; it becomes the 20% that takes 80% of the time, discovered at the worst moment.

The fix is a definition of done agreed before the work starts, short enough to remember, specific enough to check. Five lines, and each one is a question someone can answer without asking you.

## The five-line definition

**It runs where it is supposed to run.** Not on your laptop: in the environment the user will use, with the configuration and permissions of that environment. A feature that works locally and not in staging is not done; it is a hypothesis.

**It is observed.** There is a way to tell whether it is working: a log line, a metric, an error counter, a dashboard. If it fails silently, it is not done, because nobody will know until a customer says so.

**It is reversible.** There is a rollback: a flag, a previous version, a documented command. If the change is irreversible, that is a decision someone senior made explicitly, not a detail discovered at 3 a.m.

**It is described.** The README, the runbook or the ADR explains what it does, how to run it, and what to do when it breaks. Written for the person who will inherit it, not for you.

**It is accepted.** The person who asked for it has seen it work and agreed that this is what they meant. Acceptance is not a formality; it is the moment the definition of "correct" moves from your head to theirs.

## A checklist you can paste into a ticket

```text
[ ] Deployed to the target environment and verified there
[ ] Success and failure both observable (log/metric/alert)
[ ] Rollback path identified and, where possible, tested
[ ] Docs updated: README / runbook / ADR as applicable
[ ] Acceptance: requester has seen it and agreed
[ ] Tests cover the behaviour, including one edge case
```

Six boxes. The list is deliberately short, because a twenty-item definition of done is a document nobody reads. Teams can add a line for their context — accessibility, security review, data retention — but each addition should be justified by a failure it would have prevented.

## Why each line exists

The deploy line exists because environment differences are the most common cause of "it worked yesterday". Permissions, environment variables, TLS certificates, proxy settings, timezone. Verifying in the target environment is the only test that covers them.

The observability line exists because undetected failure is worse than visible failure. A feature that is quietly broken for a week damages trust more than an outage that is fixed in an hour.

The reversibility line exists because every deploy is a bet, and bets need a way out. The flag from the previous chapter is the cheapest form; a tested rollback command is the next.

The documentation line exists because the half-life of context is about two weeks. In three months, the person who understands the change is someone else, and they will read what you left.

The acceptance line exists because "done" is a shared judgement, and the gap between what was built and what was wanted is usually small, cheap to close now, and expensive to close later.

## Done for different kinds of work

The five lines are the default. Two variations matter.

**For a spike or prototype**, the definition of done is different on purpose: the question is answered, the finding is written down, and the code is thrown away or explicitly marked as not for production. A prototype that quietly becomes production is the most expensive kind of debt, because nobody decided to take it on.

**For a migration or infrastructure change**, add: the rollback has been rehearsed, the backup is verified, and the change window is agreed with whoever owns the system. These are not bureaucracy; they are the difference between a change and an incident.

## The cost of a weak definition

Three patterns, all recognisable.

**The 90% feature.** Everything works except the one case the customer cares about, and the remaining work has no owner. A definition of done with an acceptance line prevents this.

**The invisible regression.** The new code is live, nobody is watching, and a month later someone notices the numbers are wrong. An observability line prevents this.

**The bus factor of one.** The only person who can deploy, debug or explain the change is the person who wrote it. A documentation and handover line prevents this.

None of these failures is dramatic. They are the slow erosion of a system's reliability, and they are prevented by small, boring agreements made before the work starts.

## Making it stick

A definition of done that lives in a wiki is decoration. Three ways to make it real.

**Put it in the pull request template.** A checklist at the moment of merge is seen by everyone who reviews.

**Put it in the ticket's acceptance criteria**, so the requester agrees to it before the work begins. This is also the moment to notice that "done" means something different to them.

**Review it in the retrospective**, once a quarter: which line did we skip, and what did it cost? Then either enforce it or remove it. A checklist with items nobody follows teaches people to ignore checklists.

The goal is not compliance. It is a shared, cheap, repeatable answer to "is this finished?", so that the answer does not depend on who is asked or how tired they are.

:::practice "Apply the five lines"
1. Take the last thing you called done. Score it against the six boxes. Which failed?
2. Write the six-line checklist into a pull request template for a repository you own.
3. Choose one item that failed and fix it now: add the metric, write the runbook, test the rollback.
4. Rewrite a current ticket's acceptance criteria using the five lines.
5. Take a prototype you built and mark it explicitly as not for production, with the reason and what production would need.
6. Ask the requester of your last feature whether they consider it done. Record the difference between their answer and yours.
:::

:::resources
WATCH | Done means something specific — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+done+means+something+specific | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I agree what "done" means before I start, and it includes deploy, observe, rollback, document, accept.
- My pull request template carries the checklist, so it is seen at merge.
- Prototypes are labelled as prototypes, not promoted by accident.
:::
