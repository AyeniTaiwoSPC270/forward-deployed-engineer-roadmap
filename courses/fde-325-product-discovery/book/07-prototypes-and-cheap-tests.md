# Prototypes and the art of fake systems

> A prototype exists to answer one question before you spend the money on the real thing. A prototype that answers five questions badly has answered none, and one that looks finished is the most expensive object in a project.

## Fidelity is a choice, not a ladder

The usual advice — start low fidelity, increase — hides the real rule: **fidelity must match the question.**

| Question | Prototype | Fidelity |
|---|---|---|
| Can a coordinator find the late route in under five seconds? | Paper or clickable mock, 5 tasks | Low, but realistic labels and data |
| Will people read a daily exception email? | A real email with real data, sent by script | High content, zero app |
| Can the legacy API return ETAs? | Throwaway script, 200 lines, no UI | Backend only |
| Will the dispatcher trust the suggestion? | Wizard of Oz: you produce the output by hand | Outcome real, mechanism fake |
| Does the flow survive interruption and resume? | Clickable prototype with deliberate interruption | Medium, with state |

Making a low-fidelity prototype that answers a high-fidelity question always costs more than doing the real thing, and making a high-fidelity prototype for a question about wording wastes weeks.

## Prototypes are disposables, and should be treated as such

Write the disposal date on the prototype before you start: "this code is deleted on 14 March, whatever we learn". Otherwise it becomes the seed of the product, carrying every shortcut into production, because the shortcut was invisible when it was a sketch and is invisible again once it is "our prototype".

If a prototype *must* become the product — sometimes the deadline makes it rational — then say so at the time, accept the cost, and put the shortcuts on the risk register. What is not acceptable is pretending the transition did not happen and then acting surprised at the technical debt audit.

## The prototype questions that pay

**Usability**: give five people a task with no help. Watch where they stop. Record task completion, time, and the exact moment of hesitation. Five sessions, one afternoon, finds most severe flow problems.

**Value**: does the output change what someone does? Send a real exception report to a real coordinator for a week and count how often they act on it. This tests desirability without building anything.

**Feasibility**: a spike with a hard timebox. "Two days to prove the ETA field is populated for 95% of active routes, else we change the design." A spike without a question and a timebox is just early development.

**Trust**: show a recommendation with a reason attached, then without, and ask which one they would act on. Trust is a design property, not a personality trait, and it is testable in twenty minutes.

## Wizard of Oz, and the debt it creates

Deliver the outcome manually: you receive the request, you compute the answer (in a spreadsheet, with a script, by asking a colleague), you send it back. The participant experiences the future product; you learn whether they want it, without building it.

It is the cheapest desirability test available for anything with a computational core. It also creates a trap: the manual version does not scale, and clients who have experienced it will ask for it in production. Say the exit date in writing — "this is a two-week test, after which we decide whether to build" — and log the hours you spend, because those hours are the true cost of the manual version and the reason the automated one is worth building.

Concierge (you do the whole service by hand) and Wizard of Oz (the user thinks it is automated) differ only in what the user is told. Both are legitimate; be honest about which you are doing if asked directly.

## Task tests that produce a number

A usability test without measures produces opinions. Measure per task:

- **Completion**: did they finish without help? Binary.
- **Time**: seconds to completion, or to abandonment.
- **Errors**: wrong outcome, wrong data entered.
- **Assistance**: how many prompts you gave, and what kind.
- **Severity**: what a real user in production would have done — ask them.

Run the same five tasks with the same wording across participants. If you change the task between sessions, you have five anecdotes, not a test.

Do not explain during the test. The instinct to help is strong and it destroys the data. Note the hesitation, stay silent, and ask afterwards: "what were you looking for just then?"

## Prototypes for the client's stakeholders

A clickable prototype in front of an executive does two things: it makes the abstract concrete, and it invites scope creep. Handle it explicitly:

- Label it: "non-functional prototype, data is fake, nothing is saved".
- Show the flow that maps to the problem statement, not the prettiest screen.
- Collect reactions as evidence, not as requirements: "you expected the status here — why?" is a question; "add a status column" is a change request.
- Never let a prototype be photographed into a requirements document without the label.

## When not to prototype

- When the question is answerable from data you already have. Query first.
- When the client has already decided and the prototype is theatre to justify it. Say so, and price the theatre.
- When the risk is viability, not usability. A prototype proves nothing about whether the finance director will pay for support.
- When it would take longer than the smallest real slice. A two-day slice that ships behind a flag beats a two-week prototype.

## The prototype review

Before you build: what question, what measure, what threshold, what disposal date. After: the answer, the evidence file, the decision taken, and what you would do differently. The review is a page, filed with the experiment, and it is what makes the second prototype cheaper than the first.

:::practice "Prototype one flow in a day"
1. Pick the flow from your problem statement with the most uncertainty in it.
2. Write the question it must answer and the one measure that decides.
3. Build the lowest fidelity that can answer it — paper, a static page, or a script with no UI.
4. Test with three people using identical tasks and no help.
5. Write the review: question, result, decision, disposal date.
:::

:::resources
WATCH | Prototyping to answer questions — fidelity, fidelity traps, and task testing (search: UX prototype fidelity usability test five users) | https://www.youtube.com/results?search_query=prototype+fidelity+usability+test+five+users+nielsen | note the five-user rule and where it does not apply
READ | the chapter once more after the video | — | list which of your assumptions a prototype cannot test
:::

:::checklist
- Each prototype states one question, one measure, and a disposal date.
- Fidelity matches the question rather than climbing a ladder.
- Task tests use identical tasks and record completion, time, errors, and assistance.
- Wizard-of-Oz tests have a written exit date and logged manual hours.
- Stakeholder reactions are recorded as evidence, not promoted to requirements.
