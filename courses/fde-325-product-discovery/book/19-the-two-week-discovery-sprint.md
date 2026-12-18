# The two-week discovery sprint, day by day

> A discovery engagement has a fixed shape: two weeks, ten working days, one decision at the end. The shape is what makes it possible to be thorough without being open-ended.

## Before day one

Four things must exist, or the fortnight becomes administration:

1. **The question**, written as a decision: "should we build X for group Y, and if so which slice first".
2. **Access begun**: interview slots, a read-only database credential, a test environment, a security review opened.
3. **The people**: five to eight participants across two or three roles, two of whom do the work daily.
4. **The exit criterion**: the numbers that would produce a build, a pivot, or a stop.

If the client cannot give you participants or data access in week one, that is itself the finding, and it belongs in the report.

## Days 1–2: framing and desk research

**Day 1.** Kickoff (90 minutes, the agenda from chapter eleven). Confirm the problem statement, the decision, the exit criterion, and who decides. Then walk the floor: let someone show you how it works today, without a script. Write the systems inventory from what you see.

**Day 2.** Desk work: the client's own reports, prior project documents, support ticket exports, any dashboard the business already has. Pull the numbers that establish scale — volume, error rate, cycle time. Profile the data for the fields you think you will need.

Output: a one-page problem framing and a list of what desk research could not answer. That list is the interview script.

## Days 3–5: interviews and observation

Six to eight sessions, 45–60 minutes, scheduled back to back where possible so patterns form while the notes are warm. Half interviews, half observation at the desk.

Two disciplines for a compressed week:

- **Write up the same evening.** Ten minutes per session: ten bullets, three quotes, the artefact seen, one contradiction.
- **Keep a running code list** in a single file. By day five it has 40–80 codes, and the clustering is quick because the codes already exist.

**Day 5 afternoon**: the first clustering pass, alone, plus a list of the top five candidate findings with their participant counts. Send nothing to the client yet.

## Days 6–7: data and systems

Now the numbers. Query the real systems for the claims made in interviews. If nine of eleven coordinators said they keep a spreadsheet, count the spreadsheets and the routes in them. If somebody said "hundreds of calls", get the telephony count.

Also here: trace one record end to end through the integration, map the systems of record, and identify the inherited contracts. This is the work that makes an FDE's discovery different from a product manager's, and it is the part clients pay for without knowing it.

Output: an evidence table where every interview claim has a data check beside it, marked verified, contradicted, or unverifiable.

## Day 8: the cheap test

One test, not three. Pick the assumption with the highest impact and the lowest evidence, and run the cheapest test that can resolve it in a day: five usability sessions on a paper sketch, a script that pulls the field you are unsure about, a manual email sent to three users, five more targeted interviews.

Written in advance: the measure, the threshold, what you will do on fail. Reported in one paragraph.

## Day 9: options and the decision

Build the three options with costs, times, risks, and what each achieves. Include "do nothing" with its price. Do the arithmetic in the open, and mark every assumption.

Then write the report: page one the decision, page two the evidence, page three the options, page four the plan, appendix the method. Six pages, written in one sitting, before the presentation exists.

## Day 10: the readout

Fifteen minutes, five slides, the decision-maker in the room, the most candid operator present, the technical owner present. End with the explicit ask: "we need a decision on option B by Friday; if it is yes, the first slice starts Monday and needs the database credential by Wednesday."

Follow up within 48 hours, in writing, with the decision, the owner, and the next step — even if the answer is no.

## What two weeks cannot do

Be honest about the boundary, in the report and out loud:

- It cannot validate a market; it can only refute an assumption.
- It cannot produce a specification; it produces the decision to specify.
- It cannot interview every role; it samples two or three and says so.
- It cannot price a large build with confidence; it can bound it.
- It cannot fix a client who will not decide. If the decision-maker does not attend the readout, the engagement has already failed and the report should say that plainly.

Naming the limits is what makes the findings credible. A discovery report that claims certainty in two weeks is a report that will be disbelieved in three months.

## The compressed variants

If two weeks is impossible:

**One week**: days 1–2 framing and desk research, days 3–4 four interviews plus one observation, day 5 the readout with three findings and two options. Output is a recommendation to invest in a proper fortnight, which is a legitimate result.

**Continuous**: two hours a week, one interview, one assumption test, a fortnightly tree update. Works on long engagements and never produces a big report, which is usually fine.

**Emergency**: when the client wants to build now. One day: three interviews, one number, one question — "what is the smallest thing we could ship in two weeks that would tell us whether this works?" That question is worth more than a fortnight of documentation.

## The retrospective on your own discovery

Ten minutes at the end, four questions:

1. Which question did we not ask that we should have?
2. Where did we believe a claim without checking it against data?
3. Which session changed our mind, and why?
4. What would we do differently in the next fortnight?

Write the answers in the project log. Discovery skill improves through this loop, not through more frameworks.

:::practice "Run a compressed sprint on a real question"
1. Pick a question you could answer in five days, with three people you can actually interview.
2. Write the decision, the exit criterion, and the participant list.
3. Run desk research on day one; three interviews on day two; data checks on day three.
4. Run one cheap test on day four with a pre-written threshold.
5. Write the four-page report and present it in fifteen minutes to one person.
:::

:::resources
WATCH | Structuring a discovery sprint — two weeks from question to decision (search: discovery sprint two week process product) | https://www.youtube.com/results?search_query=discovery+sprint+two+weeks+process+product+decision | schedule your own ten days as you watch
READ | the chapter once more after the video | — | name the day that will slip first, and why
:::

:::checklist
- The decision and the exit criterion were agreed before day one.
- Each day has one output artefact, not a status update.
- Every interview claim has a data check marked verified, contradicted, or unverifiable.
- Exactly one cheap test ran, with a pre-registered threshold.
- The readout ended with a dated ask and a written follow-up within 48 hours.
