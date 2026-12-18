# Structure: claim first, evidence after

> A reader who does not know what you are saying cannot evaluate your evidence. Put the conclusion in the first sentence, then everything that follows has a job.

## Inverted pyramid, for engineers

Journalists learned this because readers leave. Engineers should learn it because readers are busy and suspicious.

```
Claim        →  the recommendation, in one sentence
Because      →  the two or three reasons, in one line each
Evidence     →  numbers, sources, artefacts
Options      →  what else was considered and why not
Implications →  cost, risk, date, decision required
```

Everything a reader needs is in the first three lines. Everything that lets them argue with you is below. Both groups are served, and neither has to read the material meant for the other.

The failure mode this prevents: the engineering essay that builds to a conclusion on page six. Executives stop on page one, reviewers make comments that miss the point, and the recommendation is lost in the discussion of the second minor caveat.

## The headline test

If your first sentence were printed alone in a message to the decision-maker, would they know what you want them to do?

Weak: "This document describes the options for the notification service."
Strong: "Replace the notification service's polling with webhooks in Q3: it removes the 15-minute delay, costs nine days, and needs a client-side endpoint."

The second is longer and vastly shorter to act on.

## Paragraph discipline

One idea per paragraph. The first sentence states it; the rest supports it. If a paragraph has two ideas, split it. If it has none, delete it.

Four to six sentences is a working maximum for technical prose. Long paragraphs are not signs of depth; they are places where the reader loses the thread and skips to the next heading — taking your reasoning with them.

## The four structural patterns worth learning

**Problem → evidence → options → recommendation.** The design doc, the discovery report, the proposal.

**Symptom → cause → fix → prevention.** The postmortem, the incident review, the bug writeup.

**Task → prerequisites → steps → verification → if-it-fails.** The runbook, the tutorial, the onboarding guide.

**Reference:** item → signature → behaviour → errors → example. The API doc, the configuration page.

Almost every technical document is one of these four, or a short document that combines two with a clear break between them. Recognising the pattern tells you what belongs in the document and — more usefully — what does not.

## Signposting without ceremony

Readers need to know where they are. Three cheap signals:

- **Headings that make claims or name tasks**, not topics: "Webhooks remove the 15-minute delay" beats "Webhooks". "Restart the worker" beats "Worker management".
- **A one-line purpose under the title**: "For whoever is on call: how to restart the notification worker, safely."
- **Explicit transitions** at section joins: "That fixes delivery. It does not fix duplicate notices — which is the next problem."

What to avoid: "Introduction", "Overview", "Miscellaneous", "Further considerations". These are labels for the writer's uncertainty.

## Tables, lists, and when prose wins

Use a table when the reader will **compare** items across the same attributes. Use a list when the items are **parallel and short**. Use prose when the relationship between ideas is the point — causality, trade-offs, sequence with dependencies.

The common mistake is listifying everything, which produces documents that are easy to skim and impossible to understand. A bulleted list of eleven items with no grouping communicates that you had eleven thoughts and no structure.

The second common mistake: a table with cells containing sentences. If the cell needs a paragraph, the table is the wrong format.

## Length is a decision

Every additional sentence costs a reader attention. Three questions before adding one:

1. Does it change what the reader does? If not, cut.
2. Does it duplicate something above? Cut.
3. Is it there because you found it interesting? Cut or move to an appendix.

The strongest technical writers are known for brevity not because brevity is elegant but because they have decided what the reader must know, and everything else is a tax on that.

Where length is justified: the runbook steps that prevent a mistake, the reference's error codes, the decision record's rejected options. All three save the reader from a specific failure.

## The skeleton first

Draft by outline, not by paragraph. Write the headings as claims or tasks, in order, and check the argument holds before writing prose. If the outline does not persuade, no amount of prose will.

Then write only the sections the reader needs, and put the rest in an appendix that you may never write. Half the value of a skeleton is the sections you decide not to write.

## Editing: the three passes

**Pass one — structure.** Does each section advance the claim? Move, merge, delete. Do not fix sentences yet.

**Pass two — sentences.** Active voice, subject-verb-object, one clause of qualification maximum. Cut adverbs, nominalisations ("the implementation of" → "implementing"), and hedges that hide a decision ("we may want to consider").

**Pass three — proof.** Numbers consistent between sections, links resolve, commands run, names spelled, no "TODO".

Three passes, twenty minutes for a page. Most engineers do pass three only, which is why their documents are error-free and badly organised.

## A worked restructure

**Before:**

> In recent weeks the team has been investigating the performance characteristics of the reporting endpoint. Various approaches were considered. After some discussion, it was felt that caching would be beneficial. There are, however, some caveats. The endpoint currently takes 2.4 seconds at p95, which exceeds the agreed target of 800 ms. It was decided to add a 60-second cache.

**After:**

> **Add a 60-second cache to the reporting endpoint.** It takes 2.4 s at p95 against an 800 ms target; the cache brings measured p95 to 240 ms. Cost: one hour of work and up to 60 seconds of staleness on the report.
>
> Rejected: precomputing the report hourly (six hours of work, still stale) and adding an index (helps by 200 ms, not enough).

Same facts, one third of the words, and the reader can decide in ten seconds. That is what structure buys.

:::practice "Restructure a real document"
1. Take a document you have written that nobody read.
2. Rewrite the first sentence so it states the claim or the action.
3. Rebuild it as claim → because → evidence → options → implications.
4. Convert headings to claims or tasks.
5. Cut 30% of the words without losing a fact. Then check the numbers are consistent.
:::

:::resources
WATCH | Inverted pyramid and BLUF writing for technical audiences (search: BLUF bottom line up front technical writing structure) | https://www.youtube.com/results?search_query=BLUF+bottom+line+up+front+technical+writing+structure | restructure one paragraph live while watching
READ | the chapter once more after the video | — | find one paragraph in your writing with two ideas
:::

:::checklist
- The first sentence states the claim, recommendation, or action.
- The document follows one of the four patterns, with a clear break between any two.
- Headings name claims or tasks, never topics.
- Tables are for comparison; prose is for causation and trade-offs.
- The three editing passes were run separately, structure first.
