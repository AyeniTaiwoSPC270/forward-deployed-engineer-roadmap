# From discovery to delivery

> The handoff is not a document, it is a change of mode: from learning what to build to building it under a clock. What survives that change is whatever you wrote down; everything you merely understood is lost.

## The handoff pack

Six artefacts, one folder, and a second engineer should be able to start on Monday:

1. **Problem statement**, with sources and cost.
2. **Scope sheet** — in, out, assumed, risk.
3. **Requirements** — behaviours, the six edges, non-functional numbers.
4. **Evidence pack** — interview notes (anonymised), artefacts, data profiles, the findings memo.
5. **Decision log** — every decision, its evidence, and who made it.
6. **Access and constraints** — environments, credentials process, security rules, contacts, escalation path.

The discipline that makes this real: **anything not in the pack does not exist.** If a constraint only lives in your head, the team will violate it in week two and you will be the bottleneck for the rest of the engagement.

## Data reconnaissance, before the plan hardens

The most common delivery surprise in forward deployed work is the client's data. Do this in week one, and write the result down as a data profile:

- **Volumes**: rows now, growth per month, largest table, query time on the main access pattern.
- **Completeness**: null rate per field you depend on, by month (a field can be 3% null overall and 60% null for new records).
- **Uniqueness**: does the "unique" customer id actually have duplicates? Count them.
- **Referential integrity**: orphaned foreign keys, and what the application does when it meets one.
- **Encoding and timezone**: `utf8` versus `latin1`, local time versus UTC in a timestamp column.
- **Meaning drift**: status codes that changed meaning in 2022, "temporary" tables that are load-bearing.
- **Access reality**: not what the DBA says you can have, but what an actual query returns today.

Every one of these is a line in the risk register, and most are cheaper to fix before the schema than after.

## Environments, credentials, and the two-week tax

Real engagements lose one to three weeks to non-technical blockers: VPN access, a security review, a data-sharing agreement, a test environment that mirrors production, a service account with the right permissions. Plan for it explicitly:

- Ask for access on day one, in writing, listing every item and who grants it.
- Track the blocker list weekly, with the client-side owner named.
- Build the walking skeleton in whatever environment you have; do not wait for the perfect one.
- If a blocker threatens the date, raise it while there is still time to change the scope.

An FDE who does not chase access is an FDE who delivers late while being technically excellent.

## Discovery continues during delivery

The temptation is to declare discovery finished and become a feature factory. Two practices keep the loop open, and both are cheap:

**Weekly customer contact.** One 30-minute call with a real user per week, about the thing you shipped last week. Not a status meeting — a session about their work. It catches misread requirements while they are still one week old.

**Instrument the release.** A counter for the core action, an error rate, and one qualitative signal (support messages, a "was this useful?" button). The instrument answers "did the behaviour change?", which is the outcome requirement you wrote and cannot otherwise observe.

Add a third if the engagement allows it: **a demo every week to the client**, showing something that runs, with the problems visible. Demos that only show success train the client to distrust the demo.

## The first two weeks of a release

Plan the post-release period as carefully as the build:

- **Day 1**: who watches what, and what counts as "roll back now". Written, with a name.
- **Day 2–5**: a daily check of errors, usage, and support messages; a short note to the client each day.
- **Week 2**: the first real adjustment, based on observed behaviour rather than opinion.
- **Day 30**: the outcome measurement against the baseline you recorded in discovery.

Without a baseline from discovery, there is no outcome measurement, only an impression. Record the baseline numbers before you ship: complaint calls, handling time, error count, whatever the problem statement priced. That single table is what turns "the client seems happy" into "complaints fell 60%".

## When discovery says stop

Sometimes the honest answer is not to build: the data does not exist, the process change is the real fix, the price cannot be justified, the compliance requirement makes it infeasible. Saying so is a professional outcome, not a failed engagement — provided you can show the path that got there.

Write the recommendation with the three options and their costs: build (cost, risk, expected benefit), process change (cost, who owns it), stop (what is lost). Clients respect a clear "do not build this" far more than a build that quietly fails to get used.

## Continuous discovery, in the smallest viable form

If the engagement runs long, keep a lightweight loop running rather than a big-bang research phase:

- One interview a week, rotating roles.
- An opportunity solution tree, updated fortnightly.
- An assumption register with two or three live tests.
- A weekly decision log review.

Two hours a week, total. That is continuous discovery without the job title.

## Measuring the engagement itself

Track these four numbers, weekly, on one line each:

| Metric | Why |
|---|---|
| Days since last customer conversation | Detects the drift into feature factory |
| Open blockers and their age | The real schedule risk |
| Assumptions tested this week | Whether you are still learning |
| Change requests and what they displaced | Scope honesty |

They take four minutes to write and they are the difference between a project that is going well and a project that is going well according to the plan.

:::practice "Assemble a handoff pack"
1. Take your problem statement, scope sheet, requirements, and evidence notes.
2. Add a data profile: volumes, null rates, duplicates, timezone, access reality.
3. Write the blocker list with client-side owners and dates.
4. Record the baseline numbers your problem statement priced.
5. Write the first two weeks post-release: watcher, thresholds, rollback trigger, day-30 measure.
:::

:::resources
WATCH | Continuous discovery in delivery — weekly touchpoints and instrumented releases (search: continuous discovery habits Teresa Torres interview weekly) | https://www.youtube.com/results?search_query=continuous+discovery+habits+teresa+torres+weekly+customer+interview | write the smallest loop you could run in two hours a week
READ | the chapter once more after the video | — | list the three constraints that currently live only in your head
:::

:::checklist
- The handoff pack has all six artefacts and a second engineer could start from it.
- The data profile covers volumes, nulls, duplicates, timezone, and access reality.
- Blockers are tracked with client-side owners, and access was requested on day one.
- A baseline was recorded before release, so the outcome is measurable.
- The first two weeks post-release have a watcher, thresholds, and a rollback trigger.
