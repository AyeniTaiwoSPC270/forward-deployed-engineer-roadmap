# Audience, context, and the lie of "general reader"

> There is no general reader. There is a named person with a specific problem, a specific amount of time, and a specific thing they are afraid of. Writing for anyone produces text that helps no one.

## The reader inventory

Before a paragraph, answer three questions about one real person:

- **What do they know?** Which terms are safe, which need a definition, which will actively mislead. A DBA and a support agent both understand "index"; only one understands "composite index on (tenant_id, created_at) with a partial predicate".
- **What are they trying to do?** Not "learn about the system". The task: restore the nightly job, add a field to a form, answer a customer's question about latency.
- **What are they afraid of?** Dropping production data, breaking the integration, looking incompetent in front of a manager, missing a deadline. Fear decides how much you explain and where you put the warnings.

Write those three lines at the top of the draft, in a comment. Then delete them before publishing. The act of naming a reader changes every sentence.

## The four audiences in forward deployed work

**The operator.** Reads at 3 a.m., under stress, on a laptop with 40 tabs open. Wants: numbered steps, exact commands, the expected output, and a "if this fails, go here". Does not want: architecture context, history, or the reasoning behind the choice.

**The integrator.** A developer at the client or at a third party. Wants: endpoints, payloads, authentication, error codes, rate limits, and a working example they can paste. Reads in an editor, not a browser page full of prose.

**The decision-maker.** Reads for ten minutes, often on a phone, and decides whether to continue funding. Wants: the recommendation first, the cost, the risk, the date, and the ask. Does not want: methodology, unless there is a reason to doubt the numbers.

**The successor.** The engineer who inherits the system in a year. Wants: why it is shaped this way, what has been tried and rejected, what will break first, and where the bodies are buried. The only audience that reads long documents willingly — and the one most often forgotten.

One document rarely serves more than one. Splitting is cheap; a document that tries to serve all four is unreadable to each.

## Context: what the reader has on screen

The overlooked variable. A runbook read on a phone during an incident cannot show a wide table. A reference read in a terminal cannot show colour-coded warnings. A design doc read in review is read once, quickly, by five people who already disagree.

So: design the format for the medium.

- **Incident-time documents**: short lines, numbered steps, monospace commands, no tables wider than a phone screen.
- **Reference documents**: a stable URL per item, copyable examples, an index, consistent structure so a reader's third visit is fast.
- **Decision documents**: a one-paragraph summary at the top, then the evidence, then the options. Read in ten minutes or not at all.
- **Onboarding documents**: numbered paths, checkpoints ("you should now see…"), and a next link.

## Register: the one the client will accept

Three registers, and mismatching them costs trust:

**Plain business.** Short sentences, active verbs, no jargon unless defined. For decision-makers, support staff, and any written client communication.

**Technical.** Precise, dense, assumes shared vocabulary. For engineers who share your context.

**Operational.** Imperative, terse, numbered. For someone doing something under time pressure. "Run `systemctl restart api`. Expect `active (running)`."

Most bad client documentation is technical register aimed at a business reader, which reads as evasion. Most bad runbooks are business register aimed at an operator, which reads as padding.

## Assumed knowledge, stated

Every document assumes something. The professional move is to state the assumption in one line so the reader can decide whether to continue:

> Assumes you can SSH to the host and have `sudo`. If not, see *Access requests*.

That line saves a reader twenty minutes of confusion and saves you a support message. It also forces you to notice when your document depends on something only you have.

## Writing for a hostile or hurried reader

Two habits:

**Front-load the useful part.** The first sentence should contain the action or the answer. "Restart the worker with `make worker-restart`; it takes about 40 seconds." Not "The worker is a background process that…".

**Write scannable structure.** Headings that are questions or commands; the first two words of each bullet carrying the meaning; bold on the term being defined, not on the emotion.

A hurried reader reads: title, first line, headings, first words of bullets, the code block. Write so that path alone is enough to succeed, and the prose is for the second visit.

## Translation, not dilution

When you must explain something technical to a non-technical reader, do not remove the precision — translate it:

- Instead of "the queue backs up", say "when more than 200 orders arrive in a minute, the system takes up to 15 minutes to catch up".
- Instead of "latency is bad", say "the page takes 4 seconds to load on a normal office connection; we want under 1".
- Instead of "we need to refactor", say "the change is safe to make now; in six months it will require rewriting the billing module".

Numbers, units, and consequences survive translation. Adjectives do not.

## The audience test

Before publishing, name one real person who will read it and predict their first three questions. Then check whether the document answers them in the first screen. If not, restructure.

If you cannot name a real person, you have not identified the reader, and the document will be written for nobody — which is how documentation ends up as a description of the system rather than a tool for a task.

## Two rewrites of the same content

**Before (topic-shaped, general reader, technical register):**

> The notification service is responsible for dispatching alerts to customers. It consumes events from the message bus and integrates with several downstream providers. Configuration is managed via environment variables, and the service should be restarted if issues are encountered.

**After (task-shaped, operator, operational register):**

> **Restart the notification service**
> 1. SSH to `notif-01` (`ssh deploy@notif-01`).
> 2. Run `sudo systemctl restart notifier`. Expect `active (running)` within 5 seconds.
> 3. Check the queue: `curl -s localhost:9090/metrics | grep notif_queue_depth`. It should fall below 50 within two minutes.
> 4. If it does not, see *Escalation* — providers are probably failing, not the service.
>
> Assumes SSH access and `sudo`. Takes about 3 minutes.

The second version contains more information in fewer words, and its reader can succeed without understanding the architecture. That is the whole point of knowing your audience.

:::practice "Rewrite for three readers"
1. Take one paragraph of system description you have written before.
2. Rewrite it three times: for an operator at 3 a.m., for an integrator, for a decision-maker.
3. For each, write the reader's first three questions and check they are answered in the first screen.
4. Note which version was hardest and why.
:::

:::resources
WATCH | Writing for a specific reader — audience, register, and task-shaped docs (search: technical writing audience analysis documentation) | https://www.youtube.com/results?search_query=technical+writing+audience+analysis+reader+task+documentation | write the four audiences from memory
READ | the chapter once more after the video | — | find the document you wrote for "everyone"
:::

:::checklist
- Every document names one real reader, their goal, and their fear.
- The register matches the reader: plain, technical, or operational.
- Assumed knowledge is stated in a single line up front.
- The first line contains the action or the answer.
- A hurried reader could succeed from headings, first words, and code blocks alone.
