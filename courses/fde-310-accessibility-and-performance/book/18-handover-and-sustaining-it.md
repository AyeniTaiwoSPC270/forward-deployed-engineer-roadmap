# Handing over a fast, accessible product

> A product is accessible if the team that owns it keeps it accessible after you leave. Everything else is a snapshot, and snapshots decay at the rate of the next three sprints.

## What decays, and how fast

Observed decay in products that were audited and then left alone:

| Property | Typical decay after handover |
|---|---|
| Automated checks remain green | 1–2 quarters (until someone baselines or disables them) |
| New components are accessible | first sprint, unless the library enforces it |
| Bundle size | grows 5–15% per quarter without a budget |
| Contrast | degrades with the first new colour token |
| Runbooks and statements | stale within two quarters |

The common cause is not carelessness. It is that the knowledge lived in one person and the constraints lived in a review habit, and both left with the engineer. The handover's job is to move the constraint into the repository.

## The four things to leave behind

**1. The gates.** Automated checks that fail the build. This is the only mechanism that survives staff turnover, because it does not depend on anyone remembering.

**2. The components.** A tested component library where the accessible path is the easy path. If building an accessible modal requires knowledge, people will not do it; if it requires importing `<Modal>`, they will.

**3. The documents.** The accessibility statement, the audit report with its remediation plan, the performance budget with its current numbers, and the conformance report. Dated, owned, and linked from the repository's README.

**4. The habits.** A quarterly manual test script, a weekly field-data review, a pre-launch checklist, and one person named as owner for each.

The fourth is the hardest and the cheapest: a one-page script, copied into the team's process document, with a calendar reminder.

## The handover session

Ninety minutes, with the client's engineers, in this order:

1. **Show the gates failing.** Break the build deliberately — an inaccessible button, an oversized image — and let them watch it fail and fix it. This is the single most effective transfer of the whole engagement.
2. **Walk the audit report**, worst finding first, and show the fix in the code.
3. **Do a screen reader pass together**, on their laptop, with their screen reader.
4. **Set the numbers**: current LCP/INP/CLS at p75, current bundle size, and the budget that will be enforced.
5. **Hand over the documents** and confirm each has an owner and a review date.
6. **Agree the raising of a defect**: what they do when a user reports an accessibility problem, and who responds.

Record it. A recording of the session is worth more than the notes.

## The owner and the escalation

Name a person, not a team:

> **Accessibility and performance owner:** [name], front-end lead. Reviews the quarterly manual test, owns the budget file, responds to accessibility reports within five working days. Escalation: [name], engineering manager.

A named owner with a stated response time converts a commitment into an obligation. The absence of one is why accessibility requests sit in a backlog for a year.

## Measuring after you leave

Three numbers the client can track without you:

- **Known violations trend** — the baseline file's count, quarterly. Should fall or hold.
- **p75 LCP per route** — the dashboard you set up, reviewed weekly by the owner.
- **Accessibility reports received and closed** — volume and response time.

Give the client a one-page template to fill in quarterly. It takes them twenty minutes and it is the only evidence that the property survived.

## The realistic failure modes

**The gates get disabled.** Usually because they became flaky or slow. Prevention: keep them under two minutes, and document how to debug a failure in the pipeline's README.

**The library gets bypassed.** A new developer builds a bespoke dropdown because the library's one does not support a design. Prevention: a rule that exceptions need review, and a fast path to extend the library.

**The statement goes stale.** Prevention: a calendar entry owned by the named owner, and a date in the statement itself that makes the staleness visible.

**The audit is repeated from scratch** instead of the plan being executed. Prevention: the remediation plan has tickets, not paragraphs, in the client's tracker.

**The numbers are never looked at.** Prevention: put the field dashboard in the same place the team already looks — the on-call dashboard, the weekly metrics review — rather than in a new tool nobody opens.

## What to say in the final report

Two paragraphs, in the client's language:

> **What changed:** on a mid-range Android phone over 4G, the order list is usable in 1.9 seconds (was 5.4 s), and the search responds in 160 ms (was 1.1 s). All core tasks — sign in, search, create, export — are operable by keyboard and screen reader; 41 defects found in the March audit are closed, with 3 deferred (listed, dated).
>
> **What keeps it that way:** automated gates on accessibility and bundle size, a tested component library, a quarterly manual test owned by [name], and a budget that fails the build when exceeded. The statement, audit, and conformance report are in `docs/accessibility/`.

That is the deliverable. Not the audit, not the fixes: the mechanism plus the evidence that it works.

## The professional standing this creates

Accessibility and performance are two areas where a delivery engineer can be visibly better than the market average within a few months, because most teams treat them as compliance and polish. The engineer who can measure honestly, fix structurally, gate automatically, and hand over a team that keeps the standard is rare and is remembered.

It also compounds: the same discipline — measure, fix the largest cost, add a guard, hand over the mechanism — is the shape of every reliability and quality improvement you will do for the rest of your career.

:::practice "Hand over one property"
1. Choose a project with a measurable accessibility or performance defect.
2. Set up one gate that fails the build on new violations, and one budget with a number.
3. Fix the two largest defects and record before/after on a real device.
4. Write the one-page quarterly script and the named owner section.
5. Run the handover session: break the build, let someone else fix it, and record it.
:::

:::resources
WATCH | Sustaining accessibility and performance in a team (search: accessibility culture handover sustaining quality) | https://www.youtube.com/results?search_query=accessibility+culture+handover+sustaining+quality+engineering+team | list the four things you would leave
READ | the chapter once more after the video | — | name the owner you would appoint
:::

:::checklist
- Gates exist in the repository and fail on new violations.
- The component library makes the accessible path the easy path.
- Statement, audit, budget, and conformance report are dated, owned, and linked.
- A quarterly manual script and a weekly field-data review have named owners.
- The final report states what changed in numbers and what keeps it that way.
