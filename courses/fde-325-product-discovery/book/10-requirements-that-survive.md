# Requirements that survive contact

> A requirement is a test that has not been written yet. If it cannot fail, it is a slogan; if it cannot be tested, it is a wish. The job is to leave the client's intent in a form that a second engineer could implement next Tuesday without calling you.

## From outcome to behaviour

Requirements come in three levels, and they must not be mixed:

- **Outcome**: complaint calls below 10 a month. Owned by the client, measured after release.
- **Behaviour**: a coordinator sends a late notice for a route whose ETA slipped more than 20 minutes. Observable, testable.
- **Implementation**: a `POST /notices` endpoint with a 2-second timeout. Yours to choose.

Most requirement documents fail by writing implementation dressed as outcome, or outcome dressed as behaviour. The client cannot test implementation, and you cannot implement an outcome directly. The behaviour layer is the contract between you.

## Given / When / Then, used properly

```
Given a route with an ETA slip of more than 20 minutes
When the driver's status update is received
Then a notice draft exists for each affected customer
And the coordinator sees it at the top of the queue
```

Four rules that separate a useful scenario from a decorative one:

1. **One behaviour per scenario.** If the Then has three unrelated clauses, it is three scenarios.
2. **Given is state, not action.** "Given the coordinator clicks submit" is a When hiding in a Given.
3. **No implementation in the Then.** "Then a row is inserted into notices" belongs in the test, not the requirement.
4. **The negative cases are requirements too.** What happens when the driver's update arrives twice, arrives out of order, or arrives after the notice went out?

The last rule is where most defects live, and it is the one teams consistently skip.

## The six edges to write for every behaviour

For any state-changing feature, write a scenario for each:

1. **Empty** — no data at all. The first user of the system sees this.
2. **One** — the smallest meaningful case.
3. **Many** — enough to paginate, truncate, or slow the query.
4. **Duplicated** — the same event arrives twice (retries are normal, webhooks are at-least-once).
5. **Out of order** — the update for the earlier state arrives after the later one.
6. **Rejected** — invalid, unauthorised, or conflicting input, and what the user sees.

Six scenarios per behaviour is not bureaucracy; it is the difference between a demo and a system. An FDE who writes these six before coding ships systems that survive the first week of real traffic.

## Non-functional requirements carry numbers

"Should be fast" is not a requirement. These are:

- **Latency**: p95 response under 400 ms at 50 requests per second, measured at the load balancer.
- **Volume**: 4,000 routes per day, peak 12 per minute at 06:00.
- **Retention**: notices kept 18 months, then archived; audit log 7 years.
- **Availability**: 99.5% during 06:00–20:00, one planned maintenance window per month.
- **Accessibility**: WCAG 2.1 AA; keyboard-only completion of the core task; contrast checked.
- **Security**: role-based access, notices visible only to the owning tenant; audit trail for every status change.
- **Recovery**: RPO 15 minutes, RTO 2 hours, restore tested quarterly.

Each one implies an architecture decision. RPO 15 minutes means continuous log shipping, not nightly dumps — better to know that before the schema is designed than after.

The client rarely knows these numbers. Propose them from the evidence: peak volume from the logs, latency from what the current screen does, retention from the compliance officer. Numbers proposed by you and accepted by the client are still requirements.

## Acceptance criteria that fail when they should

Criteria written after the fact describe what was built. Written before, they constrain it. Two tests:

- **Can you name an implementation that satisfies the criterion and is clearly wrong?** If yes, the criterion is too weak. "The page loads" is satisfied by a blank page.
- **Can you name a legitimate implementation that fails it?** If yes, it is too specific. "The list is sorted by `created_at DESC` in SQL" forbids an equivalent index.

Strong criteria read like a lab test: input, action, observable output, tolerance. `Given 12 affected customers, When the driver update arrives, Then 12 unsent notices exist within 5 seconds, each addressed to the order's contact email, and none to customers already notified.`

## Writing for the second engineer

The handoff test: could someone who has never spoken to the client implement this without asking you a question? That means including, per requirement:

- **Why** — the problem statement reference, one line.
- **Who** — role, and what they can and cannot see.
- **Data** — source system, field names, known quality issues, and what to do when the field is null.
- **Examples** — one real input and its expected output, with names and values redacted.
- **Out of scope** — the adjacent behaviour you are deliberately not doing.
- **Definition of done** — tests, review, accessibility, deployment, docs.

The "known quality issues" line is the FDE's signature. Every client system has a field that is 20% empty, a status that means two different things, and a table nobody has cleaned since 2019. Writing that down is what makes your requirements different from a product manager's.

## Traceability, lightly

One spreadsheet, three columns: requirement id, source (interview, artefact, regulation), test id. Not a tool, not a workflow — a page. It answers the only two questions that matter in review: "why does this exist?" and "is it tested?".

If a requirement has no source, it is invented. If it has no test, it is not going to happen.

## Ambiguity hunting

Read the requirements back to the client and ask them to find three ambiguities. They will find more than three, and each one you fix costs a sentence instead of a fortnight.

Words that hide ambiguity: "should", "appropriate", "quickly", "user-friendly", "suitable", "etc.", "as needed", "handle errors". Every one of these is a ticket that will be reopened.

## When the client writes the requirements

Common and usually fine, if you convert. Their document contains outcomes and implied behaviours; yours contains behaviours and numbers. Keep their wording in the source column so nothing is lost, and show them the converted version, marking the places where you had to interpret. That diff is the highest-value half hour of the engagement.

:::practice "Write one requirement set"
1. Take one behaviour from your scope sheet.
2. Write the primary scenario in Given/When/Then, one behaviour.
3. Write all six edge scenarios.
4. Write four non-functional requirements with numbers and the decision each implies.
5. Add the data notes: sources, field names, nulls, duplicate handling.
6. Give it to someone who was not in the interview and ask what they would have to guess.
:::

:::resources
WATCH | Behaviour-driven requirements — scenarios, edge cases, and executable examples (search: BDD given when then acceptance criteria examples) | https://www.youtube.com/results?search_query=BDD+given+when+then+acceptance+criteria+edge+cases | write the six edges for an example the speaker gives
READ | the chapter once more after the video | — | find one "should" in your own writing and replace it with a number
:::

:::checklist
- Outcomes, behaviours, and implementation are in separate sections.
- Every scenario tests one behaviour and includes the six edge cases.
- Non-functional requirements carry numbers, and each implies a design decision.
- Each requirement names its data source, its null handling, and its known quality issues.
- The traceability sheet links every requirement to a source and a test.
