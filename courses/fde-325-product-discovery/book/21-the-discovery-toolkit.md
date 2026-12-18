# The discovery toolkit

> Twelve documents, one folder, nothing clever. Discovery is a craft with standard instruments, and the difference between a confident practitioner and a nervous one is usually that the confident one has the instruments ready.

## Why templates, when every engagement is different

Because the constraint is the same every time: you have two weeks, a client with opinions, and a decision to reach. Templates remove the cost of deciding what a discovery looks like and leave your attention for the part that is genuinely new — the client's business.

The rule for all twelve: **one page, or one table**. A template that needs an introduction will not be filled in under time pressure, and an unfilled template is worse than none, because it implies work that did not happen.

## The twelve instruments

**1. Risk register.** Four rows: desirability, viability, feasibility, usability. Columns: assumption, evidence now, cheapest test, owner, decision if wrong. *Good* means every row has a named test and a stated consequence.

**2. Interview script.** Six questions, all about past incidents, plus the framing paragraph and the two closing questions. *Good* means no question contains a feature or a future tense.

**3. Codebook.** Two columns: code, definition, with an example quote. Grows during analysis; thirty to eighty codes is normal for a fortnight. *Good* means a second person could apply a code to a new transcript and agree with you most of the time.

**4. Evidence table.** One row per claim: claim, source (participant id or artefact), strength (observed, committed, measured, reported, opinion), data check (verified, contradicted, unverifiable). *Good* means the strongest three findings are visible in a sort.

**5. Assumption register.** Assumption, impact, uncertainty, test, threshold, result, date. *Good* means at least one entry says "refuted" with a date and what changed.

**6. Decision log.** Date, decision, options considered, evidence, decided by. *Good* means it contains decisions you did not like.

**7. Scope sheet.** In, out, assumed, risk — one page, agreed in writing. *Good* means the client has read the "out" column and objected to at most one item.

**8. Requirement set.** Behaviours in Given/When/Then, the six edges per behaviour, non-functional numbers, data notes, definition of done. *Good* means an engineer who was not in the room could build from it.

**9. Change log.** Date, request, requester, estimate, what it displaced, accepted or deferred. *Good* means it is shown to the client weekly and it is uncomfortable to read.

**10. Data profile.** Per field you depend on: type, null rate by month, duplicates, timezone, source, owner, known drift. *Good* means it predicted at least one surprise.

**11. Handoff pack.** The six artefacts from chapter twelve, in one folder, with a one-page index. *Good* means the next engineer starts without a meeting.

**12. AI charter.** Decision, evaluation set, baseline, target, error tolerance, loop pattern, guardrails, cost per action, review cadence. *Good* means every number has a source.

## How they fit together

```
problem statement
   ├── risk register ──▶ assumption register ──▶ tests ──▶ evidence table
   ├── interviews ──▶ codebook ──▶ findings memo
   ├── data profile ──▶ inherited contracts
   └── scope sheet ──▶ requirement set ──▶ change log
                              └──▶ handoff pack
decision log runs underneath everything
```

Read the diagram from the top: one statement, then evidence, then decisions. If a document does not connect to the problem statement, it is a hobby.

## Keeping them cheap

- **Plain text or Markdown, in a repo.** Not a wiki, not a whiteboard tool that will expire, not a SaaS the client's IT will block.
- **One file per instrument.** Rename to `01-risk-register.md`, `02-interviews/` and so on. Sorted folders are free project management.
- **Fill them in the session, not after.** A field completed later is a field reconstructed from memory.
- **Delete what you do not use.** If after a fortnight the codebook added nothing, drop it next time; keep the folders that carried decisions.

## What good looks like at the end

A discovery folder you can hand to a stranger, containing: the problem statement with a cost, three to seven findings with counts, the options with prices, the scope sheet, the requirement set for the first slice, the decision log, and the register showing which assumptions died.

That is nine documents and about twenty pages, and it is worth more than a forty-page report because every page is load-bearing. The test of the whole toolkit is one question: can someone read it in half an hour and make the decision? If yes, the discovery worked.

## Practising the instruments

Each one is a skill, and skills need reps. The cheapest reps:

- **Risk register** on a project you are not doing — a news story, a public failure.
- **Interview script** written for a friend's job, then asked aloud.
- **Codebook** applied to three published interview transcripts.
- **Given/When/Then** rewritten from any bug report you can find; the six edges come naturally once you start.
- **Data profile** on any CSV you can download; null rates by month always surprise.
- **Scope sheet** for a feature request someone made of you in the last month.

One rep each, in a week, and the instruments stop being paperwork and become the way you think.

## When the client asks for a deck

They will. Discovery readouts are expected as slides, and refusing is a fight worth not having in week one. The compromise that keeps the work honest:

- **Slides for the argument, documents for the evidence.** Five slides stating the decision, the findings, the options, and the ask. The report is the handout; the annex is the reference.
- **Never let a slide be the only place a number appears.** A number that exists only on a slide cannot be checked, and unchecked numbers are the ones that turn out to be wrong.
- **One slide per decision, not per finding.** A deck of forty findings produces a discussion; a deck of five decisions produces a decision.
- **Send the document the day before.** Give the decision-maker time to read privately, so the meeting is about the choice rather than the reading.

If the client wants the full deck culture — the company runs on slides — then produce it, keep the documents as the source, and accept that your readout will be summarised upwards by someone who read slide four. Put the ask on slide four as well, and in the covering email.

## The folder at the end of the engagement

Archive, do not delete. One zipped folder per engagement, named by client and date, containing the twelve instruments, the anonymised notes, the report, and a one-page index. Two years later when the client calls again, that folder is worth a week of ramp-up — and when an interviewer asks how you approach discovery, it is the evidence that you have.

Redact before archiving: names, customer records, credentials. Check for the obvious leaks — a screenshot of a spreadsheet with an email column has undone more portfolio reviews than any code sample.

:::practice "Build your own toolkit folder"
1. Create the twelve files from the template list, empty, in one folder.
2. Fill the risk register and scope sheet for a project you actually have.
3. Write the interview script and ask one person three of the questions.
4. Produce a data profile for any real dataset you can access.
5. Write the handoff index: what a stranger would need, in order.
:::

:::resources
WATCH | Research operations — recruiting participants and running a study end to end (search: UX research ops recruiting participants study logistics) | https://www.youtube.com/results?search_query=UX+research+ops+recruiting+participants+study+logistics | list the five logistics tasks you always forget
READ | the chapter once more after the video | — | pick the one instrument you will actually use next week
:::

:::checklist
- Twelve instruments exist as files, one page or one table each.
- Every instrument connects to the problem statement or the decision log.
- Files are filled during sessions, not reconstructed afterwards.
- The folder can be read in half an hour and support the decision.
- You have practised at least three instruments on something real.
