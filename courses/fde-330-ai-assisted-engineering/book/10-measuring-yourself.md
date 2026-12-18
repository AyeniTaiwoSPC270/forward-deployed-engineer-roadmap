# 10 · Measuring yourself

> The tool changes the shape of your learning. If you do not measure what you can do without it, you will not know what you know.

## The competence illusion

Reading generated code feels like understanding it. The code is clean, the names are sensible, the explanation is fluent, and your brain accepts the fluency as comprehension. Then an interviewer asks you to implement a rate limiter on a whiteboard, or a production incident asks you to reason about a connection pool at 3 a.m., and the fluency is gone.

This is the central risk of learning with an assistant, and it is not hypothetical: it is the most common way people who "learned to code with AI" fail technical screens. The knowledge was in the room, but it was not in the person.

The defence is measurement. Not vibes, not hours, not the number of courses finished: a small set of observations about what you can do unaided.

## Four measurements

**1. Unaided recall.** Once a week, close everything and answer: what does this function do, why is it shaped this way, what breaks if I remove this line? If you cannot, the understanding is borrowed.

**2. Unaided construction.** Once a week, build something small without a model: a paginated endpoint, a retry with backoff, a SQL query with a window function. Thirty minutes. The point is not the artefact; it is the evidence that the knowledge is yours.

**3. Explanation to a stranger.** Record a five-minute explanation of something you built this week, with no notes. Watch it back. Umming over the core mechanism is data, not failure.

**4. Defect ownership.** When something you merged breaks, can you debug it without the model? If the answer is no, you merged code you did not own.

These four are the practice equivalent of the eval set: a fixed instrument, repeated, compared over time. They take about an hour a week and they are the difference between a portfolio and a competence.

## The velocity trap

The assistant makes you faster at producing code, which makes you feel more senior, which makes you skip the fundamentals that make seniority real: data modelling, debugging, performance reasoning, security judgement.

A useful rule: **spend the speed-up on depth, not on volume.** If a task that used to take four hours takes one, do not ship four tasks; ship one and spend three hours understanding the system around it — the query plan, the retry semantics, the failure mode under load. That is how the speed becomes skill instead of debt.

The opposite pattern is common and seductive: ship more, learn less, and let the portfolio grow faster than the engineer. It works until the interview, the incident, or the first client who asks a question the model cannot answer in the room.

## Learning loop: read, practise, build, apply

Every chapter in this programme is built on the same four-step loop, and the loop is the method:

**Read** the idea, with its history and its traps. Reading gives you the vocabulary and the map; it does not give you the skill.

**Practise** the smallest unit, repeatedly, until it is boring. A function, a query, a test, a prompt. Boring is the signal that the mechanics have moved from working memory to habit.

**Build** something that did not exist, with a definition of done and a real user — even if the user is you. Building is where the pieces have to fit together, and where the assumptions you did not know you had become visible.

**Apply** it under constraint: a deadline, a client, a review, a production system. Application is where you learn what you actually know, because the constraints remove the options you were relying on.

A course that gives you only the first step is a lecture. A course that gives you all four, with the assessment attached to the last two, is training. That is why the labs in this programme are graded by hidden tests and the projects by a stranger's ability to use the thing.

## Keeping a log

The log is not bureaucracy; it is the instrument. One line per session:

```
DATE | WEEK | COURSE | MINUTES | WHAT I DID | EVIDENCE | ONE THING I LEARNED
```

The evidence column is what makes it honest: a commit hash, a test count, a score. A log full of "studied React" is a diary; a log full of "built the pagination cursor, 11 tests green, commit a3f9" is a record you can defend.

Once a month, read the log and answer three questions: what can I do now that I could not do a month ago? What did I avoid, and why? What is the one thing I would fail if asked today? The answers set the next month's practice, and they are far more useful than a completion percentage.

## A portfolio that survives scrutiny

Three artefacts, in order of value:

1. **A deployed thing a stranger can use.** One URL, one sentence of instruction, no help from you.
2. **A repository with tests and a readable history.** Small commits, meaningful messages, a README that explains the trade-offs.
3. **A written decision record.** Why this design, what you rejected, what you would change. This is the artefact that distinguishes an engineer from a code producer, and almost nobody has one.

Generated code is fine in all three, provided you can defend every line in an interview. The oral defence in this programme exists precisely because that is the claim an employer will test.

## The three-year view

By 2029 you will be competing with people who also have assistants. The assistant will not be a differentiator; everyone will have one. What will differentiate you is the thing the assistant cannot supply: judgement about systems, the ability to verify, the willingness to own a failure, and the depth to answer "why" three times in a row without reaching for a tool.

That is what this programme is for. The books, labs, exams and projects are not there to fill 1,830 hours; they are there to make those four qualities measurable, week by week, until they are true.

You will know it is working when the assistant makes you faster and you can still explain everything you shipped — and when a bug in your own code is something you can find at 3 a.m. without asking anyone.

:::resources
WATCH | Ali Abdaal — How to learn anything faster | https://www.youtube.com/results?search_query=ali+abdaal+how+to+learn+anything+faster | 20 min; retrieval practice and spacing, the evidence
WATCH | The Coding Train — Learning to code in the age of AI | https://www.youtube.com/results?search_query=the+coding+train+learning+to+code+with+ai | 25 min; keeping the craft
READ | Cal Newport — "Deep work" excerpts | https://www.youtube.com/results?search_query=cal+newport+deep+work+summary | the argument for unaided practice
:::

:::practice "Measure one week"
For seven days, log every session with evidence. On day seven, do three things unaided: explain the week's most complex change aloud for five minutes, rebuild one small piece from scratch, and answer ten questions about the system from memory. Write down what you could not do. That list is next week's practice plan.
:::

:::checklist
- I can explain everything I merged this week without notes.
- I built something unaided this week.
- The log has evidence, not adjectives.
- The portfolio has one deployed thing, one tested repo, one decision record.
- I spent the speed-up on depth, not volume.
:::
