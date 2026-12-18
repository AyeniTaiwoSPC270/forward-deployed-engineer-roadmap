# Contextual inquiry: watching the work happen

> Interviews recover what people remember. Contextual inquiry recovers what they actually do — including the four steps they no longer consider steps, and the screen they keep open in a second window because the real process needs it.

## Why the room beats the meeting

The setting does something to the account. In a meeting room, a participant describes an idealised version of their job, because that is what meeting rooms are for. At their desk, with their queue open and a customer on hold, they narrate what is genuinely in front of them: "I'd normally check the credit flag first — see, there it is, I click through to the other system because this screen doesn't show it."

You are not there to audit a person. You are there to see the shape of the work: what is on screen at the start of a task, what is copied between systems, what is written on a sticky note, which side channel is open, and where the task stalls.

## The four principles

**Context.** Observe in the place the work happens. For desk work that is the desk; for field work it is the van, the ward, the site. A warehouse process observed on video is a different process from the one observed standing in the aisle at 6 a.m. with a scanner that keeps losing signal.

**Partnership.** The participant is the expert on their work; you are the expert on noticing. Say so out loud: "you know this job, I don't — I'll ask dumb questions as we go." This converts an inspection into a collaboration and gets you the commentary that is the whole point.

**Interpretation.** Share your reading as you form it, in a form the participant can correct: "so it sounds like the real check is the printed sheet, and the system is the record afterwards — is that right?" Their correction is often the finding.

**Focus.** Have a question, not a script. "How does a late delivery get noticed, and by whom?" is focus. A thirty-item checklist is a survey with clipboards.

## The observation protocol

For a two-hour session:

1. **Ask for the last three instances of the target task**, and watch the most recent one end to end, narrating.
2. **Note artefacts**: printed sheets, spreadsheets, sticky notes, side chats, browser tabs. Photograph with permission, redact names later.
3. **Time the phases.** Arrival to first action, action to decision, decision to hand-off. Three numbers per phase beat any impression.
4. **Follow the hand-offs.** Who does the next step, and how do they learn it happened? This is where queues and rework live.
5. **Ask about the interruption**, because there will be one. How does the task resume? Interruption recovery is where most "workflow tools" fail.
6. **Close by drawing it.** Sketch the flow on paper and ask them to correct it. The corrections are the best notes of the session.

Do not take over the keyboard. The moment you drive, you stop seeing their workaround and start demonstrating your own competence.

## Artefact analysis: the documents are the process

Every organisation runs on artefacts that no one has listed: the "real" rota in a spreadsheet, the price list in a PDF emailed monthly, the mapping table maintained by one person who is on holiday next week. Collect them, with permission, and treat them as specifications.

For each artefact, record: who maintains it, how often, from what source, what happens when it is wrong, and what would break if it disappeared. That last question identifies the load-bearing human, and the load-bearing human is the biggest delivery risk on the engagement.

A useful tally while you observe:

| Observation | Why it matters |
|---|---|
| Two systems open, one field copied between them | Integration or shared identifier needed |
| Printed list beside the screen | The screen does not answer the question in the order the work needs |
| Colleague messaged to confirm a value | Trust in data is low; a validator or provenance display is required |
| Task abandoned and restarted after a call | State must survive interruption |
| Search by customer name, not by order number | The user's mental index differs from the schema's |

## Shadowing, and when it is the wrong tool

Shadowing is contextual inquiry with less talking: follow a person for a shift and record the sequence without interrupting. It is the right tool when the participant is too busy to narrate, or when narration would change the behaviour (a busy operator will perform the "correct" process if asked to explain it).

The cost is interpretation: without commentary you will misread intent. So pair shadowing with a short debrief at the end — fifteen minutes, "here is what I wrote down, correct me".

Shadowing is the wrong tool when the work is confidential (clinical, legal, HR), when the participant has not consented to a full shift, or when the task is rare — you cannot wait a week for the exception to occur. For rare tasks, use a retrospective walkthrough of the last incident with the artefact on screen.

## Remote observation, honestly

Screen-sharing is a weak substitute and often the only option. Compensate:

- Ask them to share the whole screen, not a window. The second monitor and the side chat are the interesting part.
- Ask them to narrate continuously, and prompt with "what are you looking for?" rather than "what are you doing?".
- Have them open the last three relevant records rather than describing them.
- Record with consent, and watch it back at 1.5× looking only at the sequence of clicks.

What you lose remotely: the physical artefacts, the ambient interruption, and the colleague leaning over. Name that limitation in the report instead of pretending the observation was equivalent.

## Ethics and the awkward parts

Consent first, in writing if the client has a policy. Say what you will record, who will see it, and how long you keep it. Do not photograph screens with customer data unless it is agreed; redact before anything leaves the client.

If you observe someone doing their job badly, that is not your finding and not your report. Report the **system** that made the bad outcome likely — missing validation, ambiguous policy, impossible queue — because the system is what you can fix, and blaming a person ends your access to the floor.

If you see something that looks like a legal or safety issue (a workaround that bypasses a safety check, credentials on a sticky note), escalate it the same day through the client's channel. Say what you saw, do not attribute it, and record that you escalated.

## Turning observation into design constraints

Observation output should be constraints, not screens. From a morning on the floor you might write:

- The task must survive interruption: state persists without an explicit save.
- The identifier users search by is the customer's name and postcode, not the order id.
- The list must print legibly in black and white for the depot wall.
- The status must be set in one action, because the current app takes four and people skip it.
- The person completing the task has one hand free and gloves on: target size and voice input matter.

Those five lines are worth more than a wireframe, because they are testable and they survive redesigns.

:::practice "Observe one real workflow"
1. Find a process you can watch for an hour: a shared kitchen, a library desk, a bike repair, a family business.
2. Ask for the last three instances and watch one end to end.
3. Time four phases and note every artefact and side channel.
4. Draw the flow; have the person correct it.
5. Write five design constraints, each stated as a testable requirement.
:::

:::resources
WATCH | Contextual inquiry — master and apprentice model of field research (search: contextual inquiry UX research method) | https://www.youtube.com/results?search_query=contextual+inquiry+master+apprentice+field+research+UX | write the four principles down before the video ends
READ | the chapter once more after the video | — | list the artefacts you missed on your first pass
:::

:::checklist
- The observation happened where the work happens, not in a meeting room.
- You watched at least one complete instance of the task.
- Every hand-off and side channel is recorded.
- Artefacts were collected with consent, and their maintainer is named.
- Output is a set of testable constraints, not a wireframe.
