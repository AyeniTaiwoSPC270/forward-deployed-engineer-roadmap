# Assumptions and experiments

> An assumption is a belief the plan depends on. An experiment is the cheapest way to find out you were wrong. Most teams write assumptions as facts and then test the ones they were confident about — which is a way of learning nothing for money.

## Write assumptions so they can lose

The template is a claim with a threshold:

> We believe **that** *[who]* will *[do what]* **when** *[condition]*. We will know we are wrong if *[observable measure]* falls below *[number]* within *[timeframe]*.

Example:

> We believe dispatch coordinators will send a proactive late notice before the customer calls, when the driver's ETA slips by more than 20 minutes. We will know we are wrong if fewer than 30% of late routes get a notice in the first two weeks.

Three properties:

- **Falsifiable.** There is a measurement and a number that would prove it wrong.
- **Bounded in time.** An assumption with no deadline can never be wrong, which makes it useless.
- **Owned.** Someone's name next to it, so it is not everyone's and therefore nobody's.

A bad assumption reads: "users will find the notification useful." There is no observation that could contradict it, so no experiment can resolve it, so it will be discussed forever.

## Rank by impact and uncertainty, not by interest

Plot assumptions: **impact** (what changes if this is wrong — scope, cost, viability, legality) against **uncertainty** (how little evidence you currently have). Work the top-right quadrant first: high impact, low evidence.

Two mistakes are common and both are expensive:

- **Testing what you know.** The team is confident the API can return the field, so they spend a week proving it. That week produced no decision.
- **Testing what is interesting.** A clever statistical comparison that would not change the scope regardless of the result.

The question before any test: *if this comes back negative, what do we do differently on Monday?* No answer, no test.

## The evidence ladder

Cheap tests give partial answers; expensive tests give better ones. Climb only as far as the decision requires.

| Rung | Test | Cost | What it can tell you |
|---|---|---|---|
| 1 | Desk research, docs, prior reports | hours | Whether the problem is already solved elsewhere, what the constraints are |
| 2 | Data pull from existing systems | 1 day | Whether the pain is real at scale: volumes, error rates, timings |
| 3 | Five more interviews, targeted | 2 days | Whether the pattern generalises beyond the first site |
| 4 | Clickable prototype, task test | 3–5 days | Whether the flow is usable, before any backend exists |
| 5 | Concierge / Wizard of Oz | 1–2 weeks | Whether people use the outcome when a human delivers it manually |
| 6 | Technical spike | 1–2 weeks | Whether a specific integration or performance target is achievable |
| 7 | Pilot with real users, real data | 3–6 weeks | Whether behaviour changes, and whether the organisation will operate it |

Rung 5 is the most underused and the most powerful in forward deployed work. Deliver the outcome by hand — you, a spreadsheet, and a daily email — for two weeks. If nobody uses the manual version, the automated one will not be used either, and you saved a quarter.

## Design the test before you build the thing

An experiment has the same anatomy as a lab exercise, and you should write it the same way:

- **Hypothesis**: the assumption, restated as a prediction.
- **Population**: who exactly, how many, recruited how.
- **Procedure**: the steps, scripted enough to repeat.
- **Measure**: the single number that decides.
- **Threshold**: pass and fail, written in advance.
- **Duration**: start, end, and the stopping rule.
- **Threats**: what could make a positive result meaningless (novelty, Hawthorne effect, a champion in the room, a sample of one department).
- **Decision**: what happens on pass, what happens on fail.

The single-measure rule matters. An experiment with four measures will produce a mixed result and a meeting. Pick the one number that answers the question; the others are diagnostics.

## Sample sizes, honestly

Discovery experiments are usually qualitative, and their value is in direction, not statistical significance. Five participants in a usability test find most of the severe problems in a flow; that is a well-replicated result and it is why five is the standard.

What that does **not** license: claiming a usage rate. "Five of five users liked it" is not 100% adoption. Say "five participants completed the task without help" or "two of five asked for a feature that does not exist" and let the number be what it is.

For anything quantitative, decide the denominator before you collect: per route, per order, per active user per week. A percentage with an unstated denominator is a rumour.

## Running a pilot without a disaster

A pilot is the first experiment where the client's real operation is at risk. Protections:

- **Shadow mode first**: the new system produces output, a human compares it with the current process, nothing is acted on. Two weeks of comparison gives you an error rate before anyone depends on it.
- **One site, one shift, one route.** Smallest unit that can produce signal.
- **A rollback that has been tested**, not merely planned.
- **A named person on the client side who can stop it.** Not you — if you are the only one who can stop it, nobody will.
- **A daily check for two weeks.** Pilots fail in the first week, quietly, and the failure is visible in a log nobody reads.

Little's law applies to your attention: if four pilots are running, each gets a quarter of the scrutiny, and one will fail invisibly.

## Interpreting results without spin

Three habits:

**Pre-register the threshold.** Write it in the experiment doc before data. If you move it afterwards, say so in the report and explain why — that is honest; silently moving it is not.

**Report the negative result in the same place as the positive.** The assumption register should show refuted assumptions with dates. A register where every assumption was confirmed means the assumptions were too safe.

**Distinguish "wrong" from "not yet".** "Coordinators did not send notices" could mean the idea is wrong, or that the button was in the wrong place. If the mechanism is the problem, fix the mechanism once and re-run. If the behaviour still does not appear, the idea is wrong — and knowing that in week three instead of month four is the entire return on discovery.

## Killing your own favourite

The hardest experiment is the one on the idea you like. Two safeguards: assign the test to someone who did not propose the idea, and agree in advance what a fail looks like in public. "If fewer than 30% of late routes get a notice, we stop and rethink" said out loud in the kickoff is far more binding than the same sentence in a private note.

:::practice "Design three experiments"
1. Take three assumptions from your risk register.
2. For each, pick the cheapest rung on the ladder that could change a decision.
3. Write the seven-part test plan with a single measure and a threshold in advance.
4. Name the threat that would make a positive result meaningless, and how you would reduce it.
5. State what you will do on fail, before you run anything.
:::

:::resources
WATCH | Assumption mapping and cheap experiments — from belief to testable claim (search: David Bland testing business ideas assumption mapping) | https://www.youtube.com/results?search_query=david+bland+testing+business+ideas+assumption+mapping+experiment | draw the impact-uncertainty grid as you watch
READ | the chapter once more after the video | — | rewrite one assumption so a negative result is observable
:::

:::checklist
- Every assumption has a threshold, a deadline, and an owner.
- Tests are ranked by impact and uncertainty, and the top-right is running first.
- Each test has one deciding measure, fixed before data collection.
- The pilot has shadow mode, a tested rollback, and a client-side stop authority.
- Refuted assumptions stay in the register with their date and what changed.
