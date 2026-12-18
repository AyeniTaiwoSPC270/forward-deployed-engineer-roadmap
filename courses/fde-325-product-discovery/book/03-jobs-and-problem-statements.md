# Jobs, pains, and problem statements

> Between an interview and a backlog there has to be a sentence: who is stuck, doing what, in what context, with what cost, and how you would know you had fixed it. Everything downstream inherits the quality of that sentence.

## Jobs to be done, without the jargon war

A "job" is the progress someone is trying to make in a situation. It is not a feature, not a persona, and not a goal in the corporate sense. Formally:

> **When** *[situation]*, **I want to** *[motivation]*, **so I can** *[expected outcome]*.

Filled in for a real case:

> **When** a driver calls to say the delivery will be two hours late, **I want to** tell the customers on that route before they call me, **so I can** stop taking apologetic calls and keep the day's schedule intact.

Three properties make this useful. It is **situational** (it names the trigger, so you know when it applies), **solution-free** (no software mentioned, so several solutions stay on the table), and **outcome-shaped** (the "so I can" is the thing worth measuring).

The test of a good job statement: could it have been true fifteen years ago? "When a customer disputes an invoice, I want to find the original order quickly, so I can answer the same day" was true before software and will be true after it. Jobs are stable; solutions are not. That stability is why they are a better unit of analysis than features.

## Pains and gains, with prices

For each job, list the pains — the friction, the risk, the waiting, the rework — and attach a number to each:

| Pain | Evidence | Cost |
|---|---|---|
| Late-delivery calls arrive before the driver reports | Observed 2 sessions; 31 calls last month | ~6 h/week across 3 coordinators |
| Route status is re-keyed from the driver app into the customer portal | Shadowed for a morning | 15 min per route, 12 routes/day |
| Customers re-call to confirm the new ETA | 9 of 31 calls | 20 min each |

This table is the business case. It converts "they seemed frustrated" into hours and pounds, which is the only currency that survives a procurement meeting. Note that each cost is sourced: observed, or counted from an artefact, or quoted from a report. Never estimate without saying it is an estimate.

Gains work the same way, but be sceptical: the gain the customer states ("one dashboard for everything") is often a proxy for a pain they find hard to name ("I can't answer a question in a meeting without asking someone").

## The problem statement template

The single most useful artifact in discovery is one paragraph with slots, each of which must carry evidence:

> **[Who]** cannot **[do what]** when **[situation]**, because **[causal mechanism]**. This costs them **[number]**. We will know it is solved when **[observable change]**, measured by **[instrument]**.

Worked example:

> Dispatch coordinators cannot warn customers of a late delivery before the customer calls, because the driver's status change lives in a phone call and never reaches the customer record. This costs roughly 6 coordinator-hours a week and 31 inbound complaints a month. We will know it is solved when proactive notices go out on at least 80% of late routes and complaint calls fall below 10 a month.

Four properties to protect:

1. **One who.** If the statement needs "and", you have two problems. Split them.
2. **A causal mechanism.** "Because" must be a real cause you could interfere with. "Because the system is old" is not a mechanism; "because the driver's status is captured only as a voice call" is.
3. **A number.** Sourced, with its provenance in a footnote.
4. **An observable success condition with an instrument.** "Better experience" is not observable; "complaint calls below 10 a month, counted in the telephony report" is.

If any slot is empty, that is your next discovery task — not a reason to write a vaguer sentence.

## Opportunity solution trees, briefly

Teresa Torres' structure: an **outcome** at the top, **opportunities** (customer needs, pains, desires) beneath it, **solutions** beneath each opportunity, and **assumption tests** beneath each solution. The discipline is that every solution has a parent opportunity, and every opportunity connects to the outcome you are actually accountable for.

The value is diagnostic. A tree where four solutions hang off one opportunity tells you the team is attached to one idea. A tree where an opportunity has no evidence attached is a guess wearing a diagram. Draw it on a wall, not in a tool, and expect to redraw it weekly.

## From jobs to scope, without skipping

Jobs are discovered; opportunities are clusters of related pains; a problem statement is one opportunity, priced and bounded; a solution is a hypothesis about how to move it. Each arrow is a decision, and each decision needs an owner. The most common discovery failure is jumping from interview to backlog: the interview produces a vivid quote, the quote becomes a feature request, the feature ships, and nobody can say which pain it reduced.

Keep the chain visible in one document. When someone asks "why are we building this?", the answer should be a path: interview 4 → job J2 → pain P3, 6 h/week → problem statement PS1 → solution S2 → assumption A1 tested by E3. That path is also what you say in the oral defence.

## Two worked refusals

**"We need a dashboard."** Walk back: which decision does the dashboard support, who makes it, how often, and what do they do differently today without it? If the answer is "it would be nice to see the numbers", the real problem is that nobody trusts the numbers, which is a data quality problem, not a visualisation problem.

**"We need AI to summarise the tickets."** Walk back: what do people do with the summary? If they use it to decide who handles the ticket, the problem is routing; if they use it to spot a trend, the problem is a report; if they use it because reading is slow, the problem may be ticket quality. Only one of those needs a model.

Refusing a solution is not refusing the customer. You are accepting the problem and taking responsibility for choosing the cheapest adequate answer.

:::practice "Write one problem statement properly"
1. From your interview notes, pick the pain with the clearest numeric cost.
2. Write the five-slot problem statement. Fill every slot with sourced evidence; mark any estimate as an estimate.
3. Write the two solutions you would consider, including the boring manual one.
4. Write the observable success condition and the instrument that would measure it.
5. Ask a friend to read it and say which slot they do not believe. Fix that one.
:::

:::resources
WATCH | Jobs to be done — the switch and the four forces (search: Clayton Christensen jobs to be done talk) | https://www.youtube.com/results?search_query=jobs+to+be+done+christensen+switch+four+forces+progress | write the four forces for your own case as you watch
READ | the chapter once more after the video | — | rewrite your job statement so it contains no noun that is also a product
:::

:::checklist
- The job statement names a situation, a motivation, and an outcome, and no software.
- Every pain in the table carries a sourced number and its provenance.
- The problem statement has exactly one "who" and a real causal mechanism.
- There is an observable success condition with a named instrument.
- The chain interview → job → pain → statement → solution exists in one document.
