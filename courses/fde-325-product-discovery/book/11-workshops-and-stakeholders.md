# Workshops and stakeholders

> A workshop is a decision-making instrument with a start and an end, not a meeting with sticky notes. If it does not change anything by the time the room empties, it was a social event with better stationery.

## Decide the output first

Every workshop should be able to fill in this sentence: "By 16:00 we will have *[artefact]* agreed by *[who]*, and *[name]* will own the next step."

Examples of a real output: a ranked scope sheet with the cuts named; a signed-off problem statement with its cost; a decision log entry on authentication; a journey map with three prioritised friction points. If you cannot name the artefact, cancel the workshop and send a document instead — documents are cheaper and usually decide as much.

## Who is in the room

Four roles, and the workshop fails if any is missing:

1. **The decision-maker** — the person who can say yes. Without them, the output is a recommendation, which is fine, as long as the workshop's purpose says so.
2. **The operator** — someone who does the work. They will veto designs that ignore reality, and their veto is the most useful one in the room.
3. **The technical owner** — integration, data, security, or infrastructure. Their constraints are often the real scope.
4. **The scribe** — not the facilitator. The facilitator watches the room; the scribe captures decisions, dissent, and open questions verbatim.

Cap at eight. Beyond eight, the room forms factions and the quietest person stops contributing.

## Divergence before convergence, and not at the same time

The failure mode of group work is **anchoring**: the first idea stated becomes the reference, and every later idea is discussed relative to it. The fix is structural:

1. **Silent generation**: everyone writes ideas alone, in silence, five minutes. No discussion.
2. **Round-robin**: each person reads one idea, no critique, no comment, until all are on the wall.
3. **Cluster and name**: group by mechanism, name each cluster.
4. **Dot vote**: each person gets three votes, including the decision-maker. Silent.
5. **Discuss the top three only**, with the decision-maker last to speak.

That sequence costs fifteen minutes and prevents the senior person's first sentence from becoming the answer.

## The HiPPO problem

The highest-paid person's opinion dominates. You cannot remove the HiPPO and you should not pretend to; they hold authority and often knowledge. You can, however, change the order and the form of their contribution:

- **Speak last.** Ask them explicitly to hold their view until others have spoken: "can I get your read after we've heard from the floor?"
- **Ask for evidence, not preference.** "What have you seen that suggests that?" converts opinion into data.
- **Write the disagreement down.** "Client believes users want X; operators describe Y; we will test with five users on Thursday." That is a decision to test, and it is fair to everyone.
- **Separate the two questions**: what is true (evidence) and what will we do (authority). The HiPPO has the second; the evidence still governs the first.

If the decision-maker overrides clear evidence, say so once, in writing, with the risk — then execute. The decision log entry is your protection, and the client's memory is shorter than the document.

## Facilitation mechanics that matter

- **The parking lot**: a visible list for off-topic items, with names. Emptying it at the end takes five minutes and prevents the "we never talked about my thing" grievance.
- **Timeboxes on the wall**, not in your head: 5, 10, 15. Announce the remaining time once, then move.
- **No laptops unless required.** Half-attention is the normal state of a bad workshop.
- **Stand up for short sessions**, or walk the wall for long ones. Physical motion changes participation more than any technique.
- **Silence after a question**: count to ten. The room will fill it, and the filling is usually the honest answer.

## Conflict, and what to do with it

Two kinds of disagreement, different responses:

- **About facts**: resolve with evidence, in the room if possible ("let's look at the ticket count now"), or assign it as a question with a date. Do not average it.
- **About goals or values**: will not be resolved by more data. Name it: "it sounds like we disagree on whether speed or reliability matters more here — can we agree which one governs this release?" Escalate if it cannot be agreed, in writing, with the two options and their costs.

The dangerous state is ambiguous conflict: the room disagrees, nobody says so, the workshop "concludes" with a vague scope, and the disagreement re-emerges as a change request in week three.

## Remote workshops

Keep: silent generation (a shared doc, five minutes), dot voting (a poll tool), the parking lot (a section of the doc), and the decision log. Lose: the energy, the side conversations, and the ability to read the room. Compensate with strict timings, cameras for the decision-maker, and a named facilitator plus scribe — the roles cannot be combined remotely.

Record the session with consent. The recording is not for the client's entertainment; it is how you write verbatim quotes about disagreements later.

## After the room empties

Within 24 hours, send one page:

- **Decisions made**, in one line each, with the owner.
- **Open questions**, each with an owner and a date.
- **Parked items**, with who asked and when they will be addressed.
- **What changed** relative to the previous plan.

The silence test: if nobody replies within two days, the decisions stand and the next meeting opens with them. Say that in advance, in the workshop, and follow through.

## The kickoff specifically

The first workshop of an engagement sets the pattern, so it is worth over-preparing:

1. **The problem statement**, read aloud, with the client confirming or correcting each slot.
2. **The evidence so far**, including what you do *not* know.
3. **The scope sheet**: in, out, assumed, risky. Ask for objections now, while they are free.
4. **How we will work**: weekly demo, decision log, change log, who can stop the work, how to reach you.
5. **The first slice and its acceptance criteria.**
6. **The exit criteria and what "done" means for the engagement.**

Ninety minutes, and the rest of the engagement goes more calmly because of it.

:::practice "Design and run a 45-minute workshop"
1. Write the output sentence: artefact, agreeers, next-step owner.
2. Invite the four roles; write the agenda with timeboxes to the minute.
3. Run silent generation, round-robin, cluster, dot vote.
4. Record decisions, open questions, and parked items.
5. Send the one-page summary within 24 hours and note what the room got wrong.
:::

:::resources
WATCH | Facilitating decisions — divergence, convergence, and handling the HiPPO (search: workshop facilitation techniques decision making divergence convergence) | https://www.youtube.com/results?search_query=workshop+facilitation+divergence+convergence+hippo+decision+making | write the sequence you would use for a scope workshop
READ | the chapter once more after the video | — | find the moment in a past meeting where anchoring decided the outcome
:::

:::checklist
- The workshop's artefact and decision-maker were named before the invitation.
- Generation was silent and the decision-maker spoke last.
- Every decision is written with an owner, and every parked item with a date.
- Disagreement about facts is assigned evidence; disagreement about goals is escalated.
- The one-page summary went out within 24 hours, and silence means the decisions stand.
