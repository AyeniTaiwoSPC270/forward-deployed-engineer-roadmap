# Incidents and on-call

> During an incident, the most valuable thing you can do is not debug. It is decide.

An incident is any unplanned condition that degrades a service enough that someone has to act. It is a project with a deadline, incomplete information, and several people who each know a different part of the system. The skills are coordination, not cleverness.

## Roles, even in a team of two

**Incident commander (IC).** Owns the timeline and the decisions. Does not debug. Asks "what is the current impact, what have we tried, what is the next decision?" every few minutes.

**Operations lead.** Executes: rollback, flag flip, restart, scaling. One pair of hands.

**Communications lead.** Talks to the client, the status page, the support team. One voice.

In a team of two, the IC is also comms, and the operations lead is the only person touching production. The critical rule survives at any scale: **the person debugging is not the person deciding**, because debugging narrows attention and decisions need it wide.

## The first five minutes

1. **Declare.** Say "we have an incident" in the channel, with the symptom and the impact. An undeclared incident is three people investigating separately.
2. **Assign roles**, including one person whose only job is the timeline.
3. **Stop the bleeding.** Roll back, flip the flag, shed load, disable the feature. Mitigation before diagnosis, almost always.
4. **Establish the impact in user terms**: who, how many, since when, what can they not do.
5. **Start a timeline** in a shared document: time, observation, action, result. It is the raw material of the review and the client update.

:::box warn "The two failure modes"

**Debugging first.** The team spends forty minutes finding the root cause while customers see errors. Rollback would have taken two.

**Hero mode.** One person takes every action without narrating, and nobody else can follow or help. The incident ends, the knowledge does not spread.

:::

## Mitigate, then diagnose

Mitigation is anything that reduces impact without requiring understanding: revert, restart, fail over, disable, rate-limit, roll back a config. Diagnosis is finding the cause. They are different activities, and mitigation has a deadline.

The order is not a preference. A system can be degraded for an hour while you understand it perfectly and still lose the client; it can be healthy in five minutes and understood tomorrow.

## Communication

Clients need three things, and they need them before they ask:

- **What is affected** — in their language, not yours.
- **What we are doing** — one sentence, no jargon.
- **When we will update again** — and then update at that time even if there is no news.

A status update that says "we're investigating" every thirty minutes is worse than one that says "checkout is failing for approximately 12% of orders since 14:05; we have rolled back the 14:02 release and are verifying; next update 14:45."

## After: the blameless review

Within a few days, write a review with:

- **Timeline** (from the incident doc).
- **Impact**, quantified.
- **Contributing factors** — plural, because incidents are usually several conditions coinciding.
- **What went well** — the rollback, the alert, the person who spoke up.
- **Actions**, each with an owner, a date, and a type: prevent, detect, mitigate, or document.

The review is blameless in the sense that it does not name individuals as causes; it names conditions. "The deploy had no canary stage" is a condition. "Sam deployed without a canary" is a person, and it teaches nobody anything except to hide the next mistake.

But blameless is not consequence-free: actions get owners and dates, and they are tracked like any other work. A review with no actions is a story.

## On-call that does not burn people out

On-call is sustainable when:

- **Alerts are actionable.** Every page has a runbook and a clear first action. An alert that fires weekly and is always ignored should be deleted, not tolerated.
- **The rotation is humane.** A week at a time, with a handover, and a rule that a page after midnight is followed by a late start.
- **The person on call can act.** Authority to roll back, flip flags, and spend money on infrastructure without approval, within documented limits.
- **Pages are rare.** If on-call is busy every night, the system is the problem, not the rotation.

The measure that matters: pages per week, and the fraction that required action. A team with 40 pages a week and 2 real incidents has an alerting problem.

:::terminal
# the first commands of an incident, in order
$ kubectl rollout history deploy/api
$ kubectl rollout undo deploy/api
$ curl -s https://api.example.com/healthz
$ curl -s https://api.example.com/version
# then, and only then, look at logs
:::

## The incident you cause

You will cause one. The correct response is to declare it early, mitigate it, and write it up honestly. The incorrect response — and the one that damages careers more than the incident — is to hide it, fix it quietly, and hope.

A team that can say "I broke checkout for eleven minutes, here is the review" is a team that can be trusted with production. A team that cannot is a team where the next incident will be discovered by a customer.

:::practice
Take an outage you have read about (a public postmortem works). Write the five-minute sequence: what you would declare, which roles you would assign, what you would mitigate first, and what the first client update would say. Then list the three alerts you would want.
:::

:::resources
WATCH | Incidents and on-call — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+incidents+call | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I know who the IC is on my team, or that it is me.
- I can name the rollback command without looking it up.
- My alerts have runbooks.
- I have written a timeline during an incident, not after.
- I know the difference between mitigation and diagnosis, and I mitigate first.
:::
