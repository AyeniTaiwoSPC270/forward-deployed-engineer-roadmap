# 28 · The CI/CD audit and its report

> The last chapter is the one the client reads: a short document that names what is risky, what it costs them, and what you will do first.

## Why the report matters more than the work

A pipeline improvement that nobody can see is a favour. A pipeline improvement described in the client's own terms, with a number beside each risk, is a deliverable they will pay for and remember.

The report has one job: make a decision possible. Not to demonstrate how much you know.

## The shape: six pages

**Page 1 — the summary.** Five sentences: what we looked at, what works, the three risks, the first fix, and the effort. A reader who stops here should be able to decide whether to fund the work.

**Page 2 — the score.** The four areas from chapter 25, each scored 1–5 with one line of evidence.

| Area | Score | Evidence |
|---|---|---|
| Reproducibility | 2 | deploys from `deploy.sh`, last edited by hand in November, no review |
| Traceability | 1 | production runs `latest`; no release record for the last 9 deploys |
| Reversibility | 1 | no rollback procedure; the last incident was fixed forward over 4 hours |
| Safety | 2 | tests exist, not required; no scanning; dependencies unpinned |

**Page 3 — the risks, in their terms.** Three, each with: what happens, how often, what it costs. In money or hours, not adjectives.

**Page 4 — the plan.** Three weeks, one deliverable each, with the definition of done.

**Page 5 — what we need.** Repository access, an hour with the person who deploys, a staging environment that can be broken, and a decision on the first week's scope.

**Page 6 — the appendix.** Commands run, logs quoted, screenshots of the pipeline. Evidence, so the report cannot be argued with.

## Writing a risk so it lands

Weak: "The deployment process lacks traceability."

Strong:

> **Risk 1 — nobody can tell what is running in production.**
> Production deploys the `latest` tag. There is no record of which commit produced the running
> image. On 12 January this cost 4 hours: the team could not confirm whether the fix in progress
> was deployed, so they deployed three times and introduced a second fault.
> Fix: deploy by digest, record five lines per release. Effort: half a day.

The pattern: what is true, what it cost last time, what fixes it, how long the fix takes. A risk without a cost is an opinion, and opinions get deprioritised.

## The numbers to include

- Deploy duration, p95, measured.
- Rollback time, measured, or "no procedure exists" — which is itself a number.
- Deploys per week, before.
- Failed deploy rate.
- Time to recover from the last three incidents.
- Cost of CI minutes per month.

Six numbers make the report a business document. Without them, it is a code review.

## The plan you can defend

Three weeks, in this order, each week a working system:

| Week | Deliverable | Done when |
|---|---|---|
| 1 | one command to build, one to deploy, by digest | a stranger deploys from the README alone |
| 2 | pipeline on main with tests in the gate, staging deploy | a failing test cannot merge |
| 3 | rollback drilled, runbook, README, training hour | client's engineer rolls back unaided in under 2 minutes |

Then the optional second phase, priced separately: scanning, SBOM, OIDC, pinning. Naming it as optional is honest; a client who sees a bounded first phase says yes.

## The presentation

Fifteen minutes, four slides' worth of content, no slides if the room allows:

1. **What works.** Two things. Always first.
2. **The three risks**, each with its cost. This is the part they will remember.
3. **The score**, as a picture, not a table of shame.
4. **The three weeks**, with the definition of done for each.
5. **What we need from you.** Named, specific, and small.

Then one question: "Which of these would you like to start with?" Not "do you approve?" — a choice between options gets a decision; a yes/no gets a deferral.

## What not to put in the report

- **Tool recommendations as the headline.** "You need Argo CD" is a vendor pitch, not an audit.
- **A list of everything wrong.** Three risks, ranked. The rest is appendix.
- **A score without evidence.** Every number traceable to a command or a log line.
- **Blaming a person.** "The deploy script was last edited by hand" is the fact; "the previous engineer did not document it" is not useful and not kind.
- **A promise of zero downtime**, or any number you have not measured.

## The handover of the report itself

Send it as a PDF, name the file with the client and the date, and include the appendix. Then walk them through it in a meeting, in fifteen minutes, and leave the PDF behind.

The reason: a report that arrives by email with no conversation is read as criticism. The same report, presented in their terms with their numbers, is read as help. The document is the same; the delivery decides whether it is used.

## The follow-up that keeps it honest

Two weeks after the engagement, one email: "Did the rollback drill happen? Is the pipeline still the only way to deploy?" Two questions, and their answers tell you whether the work survived contact with the client's reality.

That follow-up is also the start of the next engagement, and it costs nothing.

:::resources
WATCH | Writing a technical assessment report | https://www.youtube.com/results?search_query=writing+technical+assessment+report+for+clients+consulting | 20 min; structure and tone
WATCH | Presenting to non technical stakeholders | https://www.youtube.com/results?search_query=presenting+technical+findings+to+non+technical+stakeholders | 20 min; risks, costs, and the ask
READ | Writing for decision makers | https://www.plainlanguage.gov/guidelines/ | plain language rules that make a report usable
:::

:::practice "Write the report you would pay for"
1. Audit a real repository using chapter 25's four passes, and score the four areas with evidence.
2. Write the three risks in consequence-first form, each with a cost and an effort estimate.
3. Present it to someone non-technical in fifteen minutes and ask them which option they would fund. Record what they said.
:::

:::checklist
- My report can be decided from page one.
- Every risk has a cost in hours or money.
- Every score has a command or a log line behind it.
- The plan is three weeks with a working system at the end of each.
:::
