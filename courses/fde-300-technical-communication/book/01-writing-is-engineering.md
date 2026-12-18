# Writing is engineering

> Forward deployed engineers are judged less by what they know than by what someone else can do with what they wrote. A runbook that works at 3 a.m., a reference with the unhappy paths, a decision nobody has to re-litigate — those are the deliverable, and they are testable.

## The artefact outlives you

Every engagement ends. The code stays, the system stays, the client's staff stay — and you do not. Six months after you leave, three people will interact with your work: the person operating the system, the person changing it, and the person who has to explain it to an auditor or a new hire. None of them can ask you a question.

That is the whole argument for treating documentation as engineering rather than as an administrative tax. Documentation is the interface between your work and everyone who comes after, and it fails in the same ways code fails: missing cases, wrong assumptions, silent breakage, no tests.

The consequence is blunt: **a system nobody else can operate is not delivered.** A client who has to call you to restart a service has purchased a dependency, not a system. An FDE who leaves behind an undocumented integration has left a trap with a delivery date on it.

## Four documents carry the weight

Most documentation is noise. Four forms are disproportionately valuable in client work:

**The runbook.** What to do when something is broken, at the worst possible moment, by someone who is stressed and has not slept. Its test: a named person on the client's team restores the service without asking a question.

**The reference.** What the interface does, including what it does when the input is wrong. Its test: an integrator can make a call fail on purpose, correctly, from the document alone.

**The decision record.** Why the system is the way it is, and what the team will refuse to change. Its test: a successor can predict which of two future changes the team would reject.

**The update.** What is happening during an incident or a change, written for someone who is not technical and is worried. Its test: it replaces twenty questions in a chat channel with one message.

Everything else — architecture diagrams, glossaries, onboarding checklists, style guides — earns its place only by making one of these four cheaper to produce or more likely to be read.

## Documentation has an interface

Treat a document like a function with callers, and specify it the same way:

| Field | Question |
|---|---|
| Reader | Who exactly, and what do they already know? |
| Trigger | What situation makes them open this document? |
| Entry state | What do they have when they start — access, a failing service, a URL? |
| Exit state | What is true when they close it? |
| Failure mode | How does the document mislead someone? |
| Owner | Who keeps it true, and how do they know it went stale? |

Most bad documentation fails at "trigger" and "exit state": it describes a topic rather than supporting a task. "Deployment" as a title promises nothing. "Deploy a release to staging when the build is green" names a trigger, an entry state, and an exit state, and it can be tested by handing it to someone.

## The three tests every document should pass

**The stranger test.** Someone who was not in the conversation reads it and produces the intended outcome, or asks a question you can answer by editing the document once. If they ask three questions, the document is not finished.

**The bad-day test.** It works when the reader is tired, panicking, or reading on a phone at 2 a.m. That means short sentences, numbered steps, the command before the explanation, and no paragraphs longer than four lines.

**The stale test.** There is a mechanism that detects when it stops being true — a link check, a run in CI, a review date, a test that executes the commands. A document with no staleness mechanism is a claim with an unknown expiry.

## Writing is how you think

The secondary benefit is the one that changes careers. Half of what engineers believe they understand dissolves when they try to write it down: the two sentences that turn out to contradict each other, the step that only works because of an undocumented assumption, the decision that was never actually made.

That is why the writing habit improves the engineering. A design doc written before the build finds the missing case; an ADR written before the argument prevents the argument; a runbook written before launch finds the steps nobody can perform without admin rights.

The professional version of this: **write the document before you believe you need it.** The one-page design, the operations note, the "what will break" list. It costs an hour and it finds problems while they are still cheap.

## What the client actually evaluates

In practice, clients rarely audit code quality. They audit:

- Did anything break, and did we know before the customers did?
- Can our team run it, or do we call you?
- Can a new developer work on it in six months?
- When we ask a question, how long until a written answer arrives?

Every one of those is a documentation question. The engineer who writes clearly looks competent even when their code is average; the brilliant engineer who explains nothing looks unreliable. This is unfair and it is also how the job works.

## The habit that produces all of it

Write while you do, not afterwards. Three practices, each under ten minutes:

1. **The decision log line.** When you choose something, one line: date, decision, options, evidence. It becomes the ADR later.
2. **The "what I just learned" note.** During a debugging session, capture the command that worked and the wrong path you took. Half of it becomes a runbook step.
3. **The read-back.** After any meeting, three lines to the people who were there: what was decided, what is open, who owns it. It costs four minutes and prevents most re-litigation.

Documentation written after the fact is a reconstruction, and reconstructions lose exactly the details that made the task hard.

:::practice "Write for the person after you"
1. Pick a task you did this week that someone else might need to do.
2. Write the six-field interface for the document: reader, trigger, entry state, exit state, failure mode, owner.
3. Draft the document in 400 words, numbered steps, commands first.
4. Hand it to someone and watch them follow it without help. Note every question they ask.
5. Fix the document, not their understanding.
:::

:::resources
WATCH | Documentation as an engineering artefact — specs, runbooks, and the cost of missing them (search: technical writing for engineers documentation) | https://www.youtube.com/results?search_query=technical+writing+for+engineers+documentation+runbooks | write the four artefacts from memory afterwards
READ | the chapter once more after the video | — | name the document your last project was missing
:::

:::checklist
- You can name the reader, trigger, and exit state for every document you own.
- The four artefacts exist: runbook, reference, decision record, update.
- Each document has a staleness mechanism, not just a date.
- You wrote at least one document before you believed you needed it.
- The stranger test was actually run, not imagined.
