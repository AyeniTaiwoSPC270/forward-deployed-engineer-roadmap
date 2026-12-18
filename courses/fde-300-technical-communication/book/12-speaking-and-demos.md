# Demos, talks, and teaching

> A demo is a piece of writing that happens out loud. It has a claim, a structure, and a failure mode, and it is rehearsed for the same reason a runbook is tested.

## The demo's claim

Every demo answers one question for one person. Write it down before you open the editor:

> "This demo shows that the reconciliation job finds mismatches the manual process misses, in under a minute, without anyone opening a spreadsheet."

If you cannot state that sentence, the demo will be a tour of features, and tours do not persuade.

The demo's audience is usually the person who controls whether the work continues. They are not evaluating the code; they are deciding whether to trust the team and whether the thing solves their problem. Optimise for that decision, not for coverage.

## The structure that survives interruptions

Attendees interrupt. The demo that depends on proceeding linearly collapses at the first question. Structure it so any section can be abandoned:

```
Claim        30 s — the question this answers
Baseline     60 s — how it works today, with the pain visible
Change       3 min — the smallest flow that shows the difference
Evidence     60 s — a number, a before/after, a real record
Failure mode 30 s — what it does when the input is bad
Ask          30 s — what you want next
```

Five to seven minutes total. Long demos fail because attention is a budget and the claim is forgotten by minute four.

## Live data, and the decision to use it

Live production data makes a demo credible and makes it dangerous. Three rules:

- **Use a real record that the audience recognises**, with identifiers visible. "Order 48213, which you escalated last week" is worth ten synthetic examples.
- **Never demo a write path against production**, even as an admin. Use staging with a recent copy.
- **Have a recording.** Screen capture of the happy path, thirty seconds, ready to play if the network, the VPN, or the provider fails. Demo failures are survivable; demo silences are not.

## The empty database problem

A demo on an empty system shows a UI; a demo on realistic data shows a solution. Seed the environment with enough data to make the point: two hundred orders, a few failures, one record that tells a story.

Prepare the story record deliberately: the one that demonstrates the edge case without requiring you to construct it live.

## Showing failure on purpose

The strongest demos include a moment where the system refuses something correctly. Give it bad input and show the clear error; try the forbidden action and show the block.

This does three things: it proves the error handling exists, it pre-empts the "what if" question the technical attendee is about to ask, and it signals that you are not hiding anything. It is the demo equivalent of documenting the unhappy path.

## Demoing something not built yet

Prototypes are legitimate and must be labelled. Say, in the first sentence, what is real and what is simulated: "the screen is real; the data is mocked; the integration is not built."

Then be scrupulous. A prototype demoed without that sentence becomes a promise, and the promise is remembered more accurately than the caveat. Write the caveat on the slide, not just in speech, because the slide is what gets screenshotted.

## Talking without slides

Slides are a poor default for engineering audiences, and you have been asked not to make them. Three formats that work better:

**The whiteboard explanation.** Two boxes, an arrow, and one number. Draw the old flow, draw the new flow, mark where time is spent. The audience follows because they watch it being built.

**The live document.** Open the design doc or the runbook and walk its structure. The artefact remains afterwards, which a slide deck does not.

**The code walk.** Ten lines, one screen, large font, and a single question: "what does this do when the input is null?" Narrating real code teaches more than any diagram of it.

When slides are mandatory (some clients insist), one idea per slide, a claim as the title, no bullet lists longer than three items.

## Teaching a skill, not a fact

When you teach a client's team something, the structure is different from a talk:

1. **Why it matters**, in their terms, in one minute.
2. **The smallest complete example** that works end to end.
3. **They do it**, while you watch and say nothing.
4. **The failure case**, deliberately triggered.
5. **Where to look it up**, so the knowledge is not dependent on you.

Step 3 is the one that gets skipped in a hurry, and it is the only step that produces capability. A session where you demoed and they watched produced admiration; a session where they typed produced a skill.

## The handover talk

At the end of an engagement, one session should transfer the system. Its content is a written document read aloud with the client's team interrupting:

- the five things that will break first and what to do;
- the three settings that cause the most trouble;
- the two decisions they will be tempted to reverse, and why not;
- the one alert that matters most, and its runbook;
- what we would do next, in priority order.

Record it, with permission, and attach the recording to the handover pack. Six months later, a new hire watching twenty minutes of that session is worth more than any document, because tone and hesitation carry information that text does not.

## Rehearsal, and the checklist

Rehearse once, out loud, on the actual machine, with the actual data, timed. Fix what broke. Then have a fallback for each of: network, provider, data, and your own voice.

The pre-demo checklist, thirty seconds before:

- screen share shows the right window and no notifications;
- browser tabs are the ones needed, nothing else;
- the recording is ready in another tab;
- the story record's identifier is written down;
- the claim sentence is on a sticky note in front of you.

Most demo failures are environmental, and all of them are preventable with ten minutes of preparation.

:::practice "Demo in seven minutes"
1. State the claim in one sentence, for one named person.
2. Build the seven-part structure: claim, baseline, change, evidence, failure, ask.
3. Seed the environment with a record that tells a story, and write its identifier down.
4. Demo it to one colleague, timed, and let them interrupt. Note where the thread was lost.
5. Record a thirty-second fallback of the happy path.
:::

:::resources
WATCH | Giving technical demos and talks that persuade (search: technical demo presentation skills engineering) | https://www.youtube.com/results?search_query=technical+demo+presentation+skills+engineering+talk | note how the speaker opens
READ | the chapter once more after the video | — | write your claim sentence for the next demo
:::

:::checklist
- Every demo states one claim for one named person.
- The structure can be abandoned mid-way without losing the point.
- Realistic data, a story record, and a recorded fallback exist.
- Failure is demonstrated on purpose.
- The session where you taught a skill had the client typing, not watching.
