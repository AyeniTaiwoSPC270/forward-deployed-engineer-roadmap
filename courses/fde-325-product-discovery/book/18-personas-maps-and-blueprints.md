# Personas, maps, and blueprints

> These artefacts are compression devices. They earn their place only if they make a decision easier — otherwise they are posters with numbers on them, and the numbers are usually invented.

## Personas, without the stock photo

A useful persona is a **role under constraint**, not a fictional biography. The biographical version ("Sarah, 34, enjoys hiking, is digitally confident") contains no information that changes a design decision. The role version does:

> **Dispatch coordinator, small depot.** One of three; handles 40–60 routes a shift. Works at a fixed desk with two screens, a phone headset, and a printed route sheet. Uses the legacy dispatch app for lookup only; reconciles in a personal spreadsheet. Shares the desk with a colleague on the late shift, so nothing can be left open. Access: read-only on orders, write on notices. Time pressure: 06:00–08:00 peak.

Every sentence there is a design constraint: two screens justify a dense layout, the printed sheet means print styles matter, the shared desk means session handling, read-only on orders limits what the notice can show, the peak means performance is a requirement.

Rules:

- **Three to five personas per engagement**, no more. Each must correspond to a distinct interface or permission boundary.
- **Every line traceable to evidence**, with the interview count in a footnote.
- **Include the anti-persona**: who this is not for, and what happens if they use it anyway.
- **No names, no photos.** Names invite fiction and photos invite demographic invention. Use the role.

## Journey maps that carry numbers

A journey map has stages across the top and four rows beneath: what the user does, what they use, what breaks, and how they feel. The version worth building adds a fifth row: **evidence**.

```
Stage: driver reports late → coordinator updates route → customer notified → reconciliation at 18:00
Pain:  8 of 11 described     9 of 11 re-key    31 calls/month      2 h/week manual check
```

The value is locational. A dashboard that improves stage four while the process dies at stage two is a waste, and the map makes that obvious in one glance.

Two disciplines: keep it to one page, and write counts in every cell. A journey map without counts is a mood board.

## Service blueprints: the part FDEs need

A journey map shows the customer's experience. A **service blueprint** adds the layers that make it happen: front-stage staff actions, back-stage systems, supporting processes, and the failure points between them.

For forward deployed work this is the more important artefact, because the failures are almost always at the seams:

- **The hand-off** between the driver's app and the coordinator's screen (a phone call).
- **The nightly job** that reconciles statuses (silent when it fails).
- **The manual correction** that one person performs when the data is wrong.
- **The report** that finance builds from an export nobody owns.

Blueprint rows, standard: physical evidence, customer action, front-stage action, back-stage action, support process, system, and failure mode with its detection method. The last two rows are where engineering decisions come from: if a failure has no detection, you have just found a monitoring requirement.

## Affinity diagrams and opportunity trees, on a wall

Two more artefacts worth the wall space:

- **Affinity diagram**: observations clustered by mechanism, each cluster with a count. It is the analysis step made visible, and it is how you show the client that a finding is a pattern rather than a quote.
- **Opportunity solution tree**: outcome at the top, opportunities beneath, solutions beneath those, assumptions at the leaves. It keeps solutions attached to evidence, which is the failure mode of every roadmap built from requests.

Draw them in a tool only when they are stable enough to be a reference. Tools invite premature tidiness.

## Storyboards and the four-step sketch

For solution discovery, a four-panel sketch beats a paragraph: the trigger, the current pain, the new flow, the outcome. Four panels, ten minutes, done by hand, iterated three times. The third sketch is usually where the idea becomes concrete enough to test.

The rule that makes sketching useful: **sketch the riskiest part first**, not the home screen. If the risky part is the approval step, draw the approval step.

## The artefact that gets ignored

Every one of these can become decoration. The test before producing one:

1. Which decision will this change?
2. Who will look at it, and when?
3. What would we do differently if it said the opposite?

If the three answers are vague, do not produce it. A good findings memo, one page, with counts and quotes, beats five beautiful artefacts nobody opens.

## When the client asks for personas

Clients ask for personas because they are familiar and look like progress. The professional response is to ask what they would use them for: hiring copy, prioritising features, or briefing a designer. Each answer implies a different artefact — a recruitment brief, a prioritisation input, or a design constraint sheet — and the constraint sheet is the one that changes engineering work.

Deliver what the use requires, not what the format implies. If they need a one-page constraint sheet with permission boundaries and peak load, they will get more value from it than from a stock photograph and a hobby list.

## Handing the artefacts over

Keep them alive or delete them. An artefact that is not updated becomes misinformation, and the team will still cite it. Decide at creation: living (owner, update cadence, location) or disposable (delete date). Put that line in the corner of the document, in the same way you would label a prototype.

:::practice "Make one artefact that changes a decision"
1. Pick the risky seam in your project: the hand-off where information is lost.
2. Draw a one-page service blueprint with a failure row and a detection row.
3. Add counts from your evidence on every row.
4. Mark the three design decisions the blueprint forces.
5. Show it to someone and ask what they would do differently. If nothing, delete it.
:::

:::resources
WATCH | Service blueprints — front stage, back stage, and failure points (search: service blueprint UX front stage back stage) | https://www.youtube.com/results?search_query=service+blueprint+UX+front+stage+back+stage+failure+points | draw the blueprint rows from the example
READ | the chapter once more after the video | — | list one artefact you have produced that changed no decision
:::

:::checklist
- Personas are roles under constraint, with evidence and an anti-persona.
- The journey map has counts in every row and fits on one page.
- The service blueprint names failure points and how each is detected.
- Every artefact has a stated decision it changes, or a deletion date.
- The riskiest seam, not the home screen, was sketched first.
