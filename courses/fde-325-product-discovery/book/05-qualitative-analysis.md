# From notes to findings: coding without fooling yourself

> Fourteen interviews produce about forty pages of notes and one loud opinion. The analysis step is what turns those notes into findings you can defend — and it is where confirmation bias does its quietest work.

## Never analyse in a group until you have analysed alone

The default workshop move — put all the sticky notes on a wall and cluster together — has a known failure: the most senior person's clustering becomes the structure, and the data is then read through it. The notes have not been analysed; they have been sorted into the boss's worldview.

The reliable sequence is:

1. **Code alone**, one participant at a time, before any clustering.
2. **Aggregate codes** across participants, keeping the count of participants per code.
3. **Cluster** codes into themes, still alone.
4. **Review with the team** and let them challenge, add, and merge — after the structure exists.

If the client insists on a joint workshop, run the clustering as a review of a structure that already exists, not as a generative exercise.

## Coding, concretely

A code is a short label for a unit of meaning — a sentence or a paragraph — attached to the participant, not the theme. Keep codes lowercase, verb-shaped, and specific:

- `rekeys-status-from-call`
- `checks-credit-flag-first`
- `prints-route-sheet-for-depot`
- `distrusts-eta-after-miss`
- `asks-colleague-to-confirm-address`

Not: "poor UX", "needs better process", "frustrated". Those are conclusions with no evidence trail.

Two passes are enough for a discovery engagement. The **first pass** is open: label everything that looks like friction, workaround, or goal. The **second pass** groups the labels and counts participants. Resist a third pass; it produces category refinement, not new findings.

Use a spreadsheet with one row per observation: participant, quote (verbatim), code, artefact reference, observation or interpretation. Sort by code. The pivot table of code × participant is your evidence table.

## Themes are patterns, not quotes

The difference between an anecdote and a finding is **prevalence across participants**, and the difference between a finding and a theme is **coherence**.

> **Theme:** status updates are lost at the driver-to-coordinator hand-off.
> **Evidence:** 9 of 11 participants described the same gap unprompted; 4 showed a personal spreadsheet duplicating route status; 31 complaint calls in the telephony report align with the routes where the gap occurred.

That is defensible. Compare: "coordinators are frustrated with the system" — no prevalence, no artefact, no number. The second sentence is what a discovery report looks like when it has not been analysed.

Rules for themes:

- **Name the mechanism, not the feeling.** "Status is lost at hand-off" not "communication is poor".
- **Count participants, not mentions.** One person saying something five times is one data point.
- **Record disconfirming cases.** If two participants said the status flows fine, say so and explain the difference (different site? different driver app version?). A report with no counter-evidence has not been analysed, it has been illustrated.
- **Cap the number.** Three to seven themes. A report with fifteen findings has not prioritised, and the client will act on the loudest.

## Affinity mapping, done with discipline

If you do cluster physically, keep the discipline:

- One note = one observation, with the participant's code on the back.
- Cluster by **mechanism**, not by department or by solution.
- Every cluster gets a label and a count.
- Anything without a count goes in a separate "single observations" area, not into a theme.
- Photograph the wall, then transcribe into the spreadsheet. The wall is a thinking tool, not an archive.

## Severity and confidence

Two axes stop findings from being treated as equal:

| | High confidence | Low confidence |
|---|---|---|
| **High severity** | Fix in the first release; it is the business case | Test next; run a targeted follow-up |
| **Low severity** | Fix if cheap; batch it | Do not raise it |

Severity is cost: hours, error rate, risk, churn. Confidence is evidence strength: participants, artefacts, numbers. A high-severity, low-confidence finding is not a reason to build; it is a reason to spend two days finding out.

Write the table into the report. It closes the "but I heard a customer say…" argument by giving that customer's claim a place.

## The user journey, as a summary device

A journey map is a compression of the evidence, not a deliverable in its own right. Stages across the top; for each stage: what the user does, what they use, what breaks, how they feel, and the evidence reference.

Its value is showing **where** the pain sits relative to the whole process. A dashboard that fixes stage four while the process dies at stage two is a waste, and the map makes that visible in one glance. Keep it to one page, and put the evidence numbers in it — a journey map without counts is decoration.

## Output: the findings memo

One to three pages, not a deck. Structure:

1. **Question** — what we set out to learn, and the exit criterion agreed.
2. **Method** — how many interviews, which roles, how many shifts observed, what we did not cover.
3. **Findings** — three to seven, each with prevalence, a verbatim quote, and the artefact or number behind it.
4. **Counter-evidence** — what did not fit, and the best explanation.
5. **What this changes** — the decisions the evidence supports, including "do not build this".
6. **What we still do not know** — the next cheapest tests.

Section 6 is the one that gets you the next engagement, and the one that protects you when the finding turns out to be site-specific.

## The analysis you will be tempted to skip

Under time pressure, teams go straight from notes to backlog. The cost appears six weeks later, in a build that satisfies the loudest quote and ignores the pattern. The analysis step is one day of work on a two-week discovery. Skipping it does not save a day; it moves the cost to delivery, where it is measured in weeks.

:::practice "Code your own notes"
1. Take the ten bullets from your interview exercise.
2. Code each observation (lowercase, verb-shaped, specific) and mark observation versus interpretation.
3. Build the code × participant table. Which code appears most widely?
4. Write three themes with prevalence counts and one counter-example.
5. Write the findings memo, one page, including what you still do not know.
:::

:::resources
WATCH | Qualitative coding and thematic analysis — from raw notes to defensible themes (search: thematic analysis Braun Clarke coding qualitative research) | https://www.youtube.com/results?search_query=thematic+analysis+braun+clarke+coding+qualitative+research | code three notes along with the video
READ | Erika Hall, *Just Enough Research*, the analysis chapter | — | note the one shortcut she allows that this chapter forbids, and why
:::

:::checklist
- Coding happened per participant, before any clustering.
- Every theme carries a participant count, a quote, and an artefact or number.
- Disconfirming cases are reported, not deleted.
- There are at most seven themes, each named as a mechanism.
- The findings memo says what the team still does not know.
