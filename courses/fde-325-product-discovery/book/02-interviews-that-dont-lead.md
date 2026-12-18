# Interviews that don't lead

> An interview is not a conversation and not a sales call. It is a structured attempt to recover what someone actually did, in what order, with what workaround — and the fastest way to ruin it is to ask what they want.

## Why "would you use this?" is a useless question

People answer hypothetical questions about their future behaviour with politeness, optimism, and a reasonable guess. The guess is almost always yes, because saying no requires a justification and saying yes does not. This is not dishonesty; it is social lubrication. It is also why product teams build features nobody uses while holding interview notes that say everyone loved them.

The reliable alternative is the **past-behaviour interview**: ask about specific, recent, completed instances of the task. "Tell me about the last time a shipment arrived late — what did you do, in what order?" Memory of a concrete event is imperfect, but people do not fabricate sequences with timestamps, names, and workarounds. They reconstruct them, and the reconstruction is data.

The rule for the whole session: **no hypotheticals, no futures, no features.** If the participant offers a solution, thank them, write it down separately, and go back one step: "what happened that made you think of that?"

## The mechanics of a session

Forty-five minutes, one participant, two roles: an interviewer who talks and a note-taker who does not. If you are alone, record the audio (with permission) and write notes within the hour; a session you remember but did not record is a session you will misquote.

The shape:

1. **Framing (3 min).** "I'm not selling anything, there are no right answers, I'm trying to understand how the work actually happens. I'll take notes; nothing you say gets attributed to you by name."
2. **Context (5 min).** Their role, a typical day, what the system they use is for. This exists to calibrate the rest, not to produce finding.
3. **The incident walkthrough (25 min).** Three or four specific recent instances, in sequence, with the artefacts on screen.
4. **Friction and workarounds (8 min).** The moment it went wrong, what they did instead, who they asked.
5. **Close (4 min).** "Who else does this differently?" and "may I come back with a follow-up?"

The participant should speak for at least 80% of the time. Time yourself; a discovery interview where the interviewer talks a third of the session has become a presentation.

## Questions that open, and questions that close

Openers that produce narratives:

- "Walk me through the last time you did this, start to finish."
- "What was on your screen when you started?"
- "Where did that number come from?"
- "What did you do when it didn't match?"
- "Who else touched this before it reached you?"

Closers to avoid, and their replacements:

| Instead of | Ask |
|---|---|
| "Would a button here help?" | "What did you try first?" |
| "Do you find this frustrating?" | "What did you do the last time it failed?" |
| "How often do you…?" | "Show me the last three times this week." |
| "What features would you want?" | "What do you currently do that takes longer than it should?" |
| "Is this a big problem for you?" | "What happened the last time it went wrong — who noticed?" |

"How often" is worth a note: frequency questions get rounded answers ("all the time", "occasionally") that cannot be used as reach in a business case. Count from artefacts instead — tickets, spreadsheets, timestamps.

## The strongest signal: the workaround

The second-strongest thing you can hear, after a signed pilot, is a workaround. A person maintaining a private spreadsheet, keeping a paper log, messaging a colleague to check a field, or re-keying data between two systems is paying a tax to work around a broken tool. That tax is your business case, and its size is measurable: hours per week times people times loaded cost.

Workarounds also reveal what the official process claims versus what happens. The documented process is what management believes; the workaround is the process. When the two differ, the difference is where the software will fail on day one.

Ask for the artefact. "Can you show me that spreadsheet?" is worth ten minutes of description, and a screenshot of a column of formulas is a design document.

## Recording without lying to yourself

Raw notes drift toward what you expected. Three habits reduce the drift:

- **Verbatim quotes for the important bits.** Write the sentence, in their words, in quotes. Paraphrase loses exactly the specificity that makes a theme credible later.
- **Separate observation from interpretation**, in two columns or two colours. "Exported to Excel, then sorted by hand" is observation. "Doesn't trust the system" is interpretation. Do not merge them in the same line.
- **Code by participant**, not by theme, during the session. Themes emerge across sessions; assigning them during the first interview biases every later one.

Write up within 24 hours. Not a polished report — ten bullets, the three best quotes, the artefacts seen, and one contradiction with what you believed going in.

## The session that goes wrong

**The participant who only speaks in solutions.** Accept the solution, ask what happened before it: "what did you do the last time you needed that?" Three rounds usually gets to the incident.

**The participant who is a manager describing their team's work.** Politely move to a person who does the task. Managers know the process as designed; operators know it as performed. You need both, in that order reversed.

**The participant who wants reassurance about job security.** Say plainly that you are not evaluating people, you are evaluating workflow — and then genuinely behave that way: never quote a participant in a way that identifies them as the problem.

**The participant who cannot remember.** Ask them to open the last case and talk from the artefact. The screen restores more than the memory.

## How many interviews

On a single-problem engagement, five to eight per user type is enough to see the pattern, if you are talking to the right people and asking about incidents. The tenth interview on the same role at the same site usually confirms the ninth. Diversity of role, site, and tenure buys more than volume: the newest hire and the twenty-year veteran will describe different systems, and the gap between them is a finding.

Stop when three consecutive sessions add no new friction and no new workaround. Say that in the report: "we stopped after nine because the last three added nothing new" is a methodological statement, and it protects the finding from "you only talked to three people".

:::practice "Run one real interview"
1. Pick a task you can observe: a friend's admin work, a family member's rota, a club's membership list.
2. Write six questions, all about past instances, none about futures or features.
3. Run 30 minutes, recording with permission. Talk for less than 20% of it.
4. Within an hour, write ten bullets: observations on the left, interpretations on the right.
5. List every workaround you saw, with the hours per week it costs.
:::

:::resources
WATCH | The Mom Test — asking about past behaviour instead of opinions (search: Rob Fitzpatrick The Mom Test talk) | https://www.youtube.com/results?search_query=rob+fitzpatrick+mom+test+interview+past+behaviour | listen for the three rules and write them from memory afterwards
READ | the chapter once more after the video | — | note the one question you asked badly and rewrite it
:::

:::checklist
- No question in your script asks about the future, a feature, or a preference.
- Each session is anchored on at least three specific recent incidents.
- Interviewer talk time is under 20%, checked by the recording.
- Observations and interpretations are kept in separate columns.
- Every workaround found is priced in hours per week.
