# Scoping, slicing, and the smallest honest release

> Scope is the only variable you control. Time and quality are contractual; scope is negotiable, and every engagement that fails on schedule failed because nobody was willing to negotiate the third one.

## MVP is a word that has been ruined

"Minimum viable product" has come to mean "the version we can get away with", which is why clients hear it as "a cheap first draft". The useful definition is about learning, not quality:

> The smallest release that lets a real user complete the core job, so you can learn whether the job mattered.

Three properties, and dropping any one produces a bad release:

- **Real user**: not a demo, not a stakeholder. The person whose work changes.
- **Core job complete**: one job end to end, not five jobs half done.
- **Learning**: a question it answers. If the release answers no question, it is not an MVP; it is a partial product.

The distinction that matters in practice: an MVP can be ugly, but it cannot be **fragile** and it cannot be **fake**. Ugly-but-working teaches you something. Fake teaches you that people like demos.

## The walking skeleton

Before the vertical slice, the horizontal one: a thin path through every layer — one table, one query, one endpoint, one screen, deployed to a real environment with real authentication — doing almost nothing but doing it for real.

```
browser → CDN → app server → database → backup
```

Each arrow is where deployments fail. The skeleton proves them all in week one, when the cost of change is trivial. Teams that skip it discover their authentication problem in week eight, with four features blocked behind it.

The skeleton is not user-facing and it is not a prototype: it is infrastructure with a heartbeat, and it should be deployed continuously from the first week.

## Vertical slices

After the skeleton, cut by **job**, not by layer.

A slice includes: the UI for one task, the endpoint, the persistence, the permissions, the validation, the error handling, the test, and the deployment. It ships. It is the smallest unit of real learning.

Compare with the horizontal plan — "three weeks on the API, then two weeks on the frontend, then a week of integration" — which produces nothing usable for six weeks and concentrates all the integration risk at the point where there is least time to fix it.

Slicing rules:

- **One user, one task, one outcome.** If the slice needs a footnote, it is two slices.
- **Every slice is releasable**, even if the release is behind a flag and only used by one pilot site.
- **Every slice has its own acceptance criteria**, written before it is built.
- **Cross-cutting concerns get their first slice early.** Accessibility on the first screen, not the last. Authorisation on the first endpoint, not after the demo.

## Thin versus shallow

A thin slice does all the layers for a narrow case. A shallow slice does one layer for all cases. Clients ask for shallow ("all the reports"), engineers drift toward shallow ("get the schema right first"), and both delay feedback.

The test: after this work, can someone use something? If no, it is not a slice, it is a phase.

## What goes in the first release

A decision list, in order of how much it reduces risk:

1. The core job, end to end, for the primary role.
2. The data the job needs, with its real quality problems visible.
3. Authentication and permissions — at least the boundary that protects real data.
4. A way to see what happened: logs, a status field, or an error message a human can act on.
5. Undo, or a manual correction path. A workflow without an escape hatch will be withdrawn from use the first time it is wrong.
6. One operational lifeline: a runbook line, an alert, or a named on-call.

That is the minimum for a system a business can actually run. Everything else — dashboards, bulk actions, exports, notifications, preferences — is the second release.

## Estimation, and the cost of a slip

Estimate in slices, not in features. For each slice: optimistic, likely, pessimistic. Sum the likely and add the pessimism as an explicit buffer with a name ("integration buffer, 4 days").

Three rules that keep estimates honest:

- **Estimate at the smallest unit you can defend.** "The export feature, two weeks" hides four unknowns. "CSV generation, 0.5; column mapping, 1; scheduled delivery, 1" exposes them.
- **Include the boring work**: review, tests, accessibility, deployment, documentation, data migration, and the client's sign-off time.
- **Publish the confidence, not just the date.** "Six weeks, 70% confidence, drops to four weeks if we cut bulk actions" is a plan. "Six weeks" is a hope.

When the estimate exceeds the deadline, the options are exactly four: cut scope, extend time, add people (rarely helps, and never late), or reduce quality (never, unless the client says so in writing). Present all four with their consequences; do not silently pick quality.

## Scope creep, and the creep's legitimate cousin

Scope creep is not new requirements; it is new requirements **without a trade**. The same request, made with a corresponding cut, is normal engineering.

On a fixed-price engagement the trade must be tracked visibly: a change log listing each new request, its estimate, and what it displaced. Review it weekly with the client. Nothing improves behaviour faster than a client watching their own list consume the buffer.

Two legitimate exceptions worth planning for: the discovery finding that invalidates the plan (budget a shock absorber, typically 10–15%), and the regulatory surprise (out of your control; escalate immediately, in writing).

## Slicing a data-heavy job

Forward deployed work often looks like "make this report reliable". Slice it by trust, not by feature:

1. **Provenance**: show where each number came from and when it was last updated.
2. **Reconciliation**: a daily check against the source system, with a visible mismatch count.
3. **One trustworthy number**: the one the business actually acts on, computed consistently.
4. **Everything else**: the remaining columns, at whatever quality they currently have.

A dashboard with one number people believe beats twenty they argue about, and the first slice is often a data quality fix rather than a chart.

## The scope sheet

One page, agreed in writing before delivery starts:

| In this release | Deliberately not in this release | Assumed | Risk |
|---|---|---|---|
| Exception emails for late routes | Customer-facing portal | Driver app supplies ETA within 5 min | ETA field is empty 20% of the time |

The "Assumed" column is where the arguments come from later, so make it explicit now. The "Risk" column tells the client what would change the plan, which is how you keep trust when it does.

:::practice "Write the scope sheet for your project"
1. Define the core job in one sentence and name the primary role.
2. List the slices: walking skeleton, then three vertical slices.
3. Write acceptance criteria for the first slice only.
4. Fill the scope sheet: in, not in, assumed, risk.
5. Estimate each slice as optimistic/likely/pessimistic and state the 70% date.
6. Write the four options you would present if the estimate exceeded the deadline.
:::

:::resources
WATCH | Vertical slices and the walking skeleton — delivering a releasable increment (search: walking skeleton vertical slice agile delivery) | https://www.youtube.com/results?search_query=walking+skeleton+vertical+slice+incremental+delivery | draw your own skeleton end to end
READ | the chapter once more after the video | — | name the shallow slice you were about to build
:::

:::checklist
- The walking skeleton is deployed before feature work starts.
- Every slice is end to end, releasable, and has criteria written first.
- The scope sheet names what is out, what is assumed, and what could break the plan.
- Estimates include review, tests, deployment, migration, and client sign-off.
- The 70% confidence date is stated, with the four slippage options ready.
