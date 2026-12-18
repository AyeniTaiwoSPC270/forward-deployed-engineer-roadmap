# What engineering practice is

> You are not paid for the code. You are paid for a change the client can trust on a Tuesday.

A forward deployed engineer arrives at an organisation with a working product inside their head and no permission to break anything. The gap between those two facts is engineering practice: the set of habits that let other people review, run, deploy, and undo your work without you in the room.

None of it is checked by the compiler. All of it is checked by the client, usually in the first month, usually in a sentence like "can you show me how to roll this back?".

## Practice is what survives your absence

Consider two engineers who both ship the same feature.

The first commits directly to `main` at 23:40, deploys from a laptop, and writes a message that says "fixes". The feature works. Three weeks later a bug appears in that area; nobody can tell which change introduced it, the deployed artifact cannot be rebuilt from the repository, and the one person who understood it is on another engagement.

The second opens a pull request of 180 lines with a description that names the risk and the rollback, gets one review, watches a pipeline finish in four minutes, deploys a tagged artifact, and writes a runbook entry with the metric to watch. The feature also works. When the bug appears, the team finds it in twenty minutes, and the second engineer is not called.

The difference is not talent. It is that the second engineer's work has *edges*: a boundary you can inspect, a version you can name, a procedure you can follow. Practice is the manufacture of those edges.

:::box note "The client test"

A useful question to ask about any artefact: could a competent stranger use this without asking me a question? If the answer is no, the artefact is not finished — no matter how good the code is.

:::

## The four artefacts of a change

Every change that reaches production, however small, can be described by four things:

1. **A diff** — exactly what changed, small enough to read in one sitting.
2. **A reason** — why now, what it fixes, what it might break.
3. **A verification** — the evidence that it behaves as claimed, produced by a machine that will produce it again.
4. **A recovery** — how to get back to the previous state, and how you know you are back.

If any of the four is missing, the change is not deployable; it is a hope with a timestamp. Most of this book is about producing those four cheaply, because expensive practice is abandoned the first week the client is unhappy.

## Why "it works on my machine" is a process bug

The phrase sounds like an excuse. It is a measurement: the environment the developer used differs from the environment that matters, and nothing in the process detected the difference before a human did. The fix is not discipline; it is a build that runs in the same image everywhere, and an artifact that is promoted rather than rebuilt.

This is why the pipeline chapter comes before the release chapter, and why the release chapter comes before the writing chapter. The order is the order of dependencies: you cannot release what you cannot build; you cannot hand over what you cannot release.

## The cost curve

Practice has a cost, and it is front-loaded. A pull request description takes eight minutes; the incident it prevents takes an afternoon and a client relationship. A runbook takes two hours; the 2 a.m. call without one takes four and produces a worse outcome.

The engineer who skips practice is not saving time. They are borrowing it at a high interest rate, and the lender is whoever is on call when the bill arrives.

:::practice
Pick the last change you made to any codebase — a course exercise counts. Write, in four lines, its diff summary, its reason, its verification, and its recovery. If you cannot fill a line, that is the chapter of this book to read twice.
:::

## What this course does not teach

It does not teach you to be a manager, to run a sprint, or to write a status report. It teaches the technical artefacts that make those activities possible: a review someone can act on, a pipeline a client can watch, a release that can be undone, a document that answers the question without you.

Those are portable. They work at a bank, a logistics company, a startup with four engineers, and a government department where the deployment window is 40 minutes on a Sunday. The tools change; the artefacts do not.

:::resources
WATCH | What engineering practice is — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+engineering+practice | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can name the four artefacts of a change.
- I can explain why a rebuild is not a promotion.
- I have looked at my last change and found the missing artefact.
- I know which chapter covers the artefact I am worst at.
:::

:::pullquote

Practice is not the paperwork around engineering. It is the part of engineering that other people can verify.
