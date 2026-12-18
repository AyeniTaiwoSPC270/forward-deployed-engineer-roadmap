# READMEs and onboarding paths

> The README is the only document most people will read. Its job is not to describe the project; it is to get a competent stranger from a clone to a running system, and to tell them where to go next.

## The fifteen-minute test

Clone the repository on a clean machine. Start the clock. Follow only the README. Stop when you can make a request and see a response.

Under fifteen minutes: the README works. Over: every extra minute is a tax paid by every future developer, including you in six months. Count how many times you had to open another file, search a chat history, or ask someone. Each is a missing line.

The test is cheap and almost nobody runs it, which is why new joiners lose their first week to setup.

## The structure that works

```
# Project name
One sentence: what it is, who it is for.

## What it does
Three bullets, in the client's terms.

## Quick start
Prerequisites (versions, accounts, access requests)
1. clone, 2. configure, 3. run, 4. verify — with commands
Expected output after step 4.

## Running the tests
Command, expected duration, what a failure usually means.

## How it is laid out
Five-line map of directories, only the ones a newcomer needs.

## Operations
Link to runbook, dashboards, logs, who to page.

## Decisions
Link to docs/adr.

## Who to ask
Names and areas. Not "the team".
```

Two omissions are deliberate: no architecture essay and no feature list. Both go stale fast and neither helps someone get running.

## Prerequisites, written as blockers

"Requires Node 20" is not a prerequisite; it is a fact. A prerequisite is something the reader must obtain: "Node 20.11 — `nvm use` reads `.nvmrc`; if you have no `nvm`, see the laptop setup guide".

List them as things to obtain and verify, with a check command and the expected output. The setup guide for the client's laptop image — VPN, certificates, package registries, approved tool versions — is often the single most valuable page you can write in the first week of an engagement, because every future hire reads it.

## Configuration and secrets

The most common onboarding failure. Write it explicitly:

1. Copy `.env.example` to `.env`.
2. Fill these three values: `DATABASE_URL` (from the platform team's password manager, entry "orders-dev"), `STRIPE_KEY` (test key from the dashboard), `SENTRY_DSN` (optional; leave empty to disable).
3. Never commit `.env`.

Name where secrets come from, not just which ones are needed. "Ask in the channel" is a request, not an instruction, and it will be asked at 11 p.m. by someone in another timezone.

## Verification that proves it works

End the quick start with something the reader can check:

```
curl -s localhost:3000/health | jq
{"status":"ok","db":"ok","queue":"ok"}
```

Then one step further: "Open localhost:3000/orders, click Create, and you should see a new order appear in the list." A health check proves the process runs; a round trip proves the wiring. Both are worth the two lines.

## The map, not the tour

A newcomer needs to know where to look for a specific thing, not a guided tour of every directory. Five to eight lines:

```
src/api        HTTP handlers, one file per resource
src/domain     business rules, no framework imports
src/db         schema and migrations
scripts        operational scripts; runbooks reference these
docs/adr       decisions and their reasons
```

The line "no framework imports in `src/domain`" is more useful than another directory listing, because it tells the reader what the architecture is by way of a rule they can follow.

## Onboarding as a sequence of checkpoints

Beyond the README, onboarding works best as numbered stages with checkpoints, each ending in a small real task:

| Stage | Checkpoint | Small task |
|---|---|---|
| Access | Can log in to repo, cloud console, ticket system | Open a trivial PR |
| Local | Tests pass locally | Fix a typo in a doc |
| Understand | Can explain the data flow out loud | Draw the flow from memory |
| Contribute | PR merged | Take a small bug end to end |
| Operate | Can read a dashboard and a runbook | Shadow an on-call rotation |
| Own | Can be paged | Own one alert |

The small task at each stage matters more than the documentation. Knowledge that is not used within a week is not retained, and a newcomer who has merged one trivial PR knows ten times more about the system than one who has read everything.

## Writing for the person who is embarrassed

New joiners do not ask their third question, because asking makes them feel slow. Write the document so the obvious questions are answered pre-emptively, and add a line that licenses asking: "If any step fails, post the exact command and output in #help; a failing step is usually our documentation, not you."

That sentence measurably increases the rate at which people report broken setup steps, which is how the README stays true.

## Keeping it true

Three cheap mechanisms:

1. **The setup script.** A `make setup` that runs the documented steps. If the script works, the steps were right. If the script is the documentation, it cannot drift.
2. **A new-joiner test each quarter.** Someone who has not run setup recently follows the README on a clean machine and fixes what breaks.
3. **A "last verified" line** with a date, so a reader knows whether they are reading evidence or folklore.

The pattern is the same as runbooks: a document that is never executed is a hypothesis, and the only difference between a README and a runbook is who is in a hurry.

## The client-facing variant

When the client's own developers will work on the system, the README has an extra section: how to get access, who approves it, how long approval takes, and what is out of bounds. Access processes are frequently the true blocker and are almost never documented, which means every new developer starts by interrupting a senior engineer.

Write the access path as a runbook, with the form names, the approver, and the expected turnaround. It is unglamorous and it is the difference between a team that can grow and one that cannot.

:::practice "Build a README that passes the test"
1. Take a project you have. Delete your README's mental context and follow it on a clean checkout, or on a fresh container.
2. Log every question and every missing step with a timestamp.
3. Rewrite it in the structure above, with prerequisites as blockers and a verification step that performs a round trip.
4. Add the directory map with one architectural rule, and a "who to ask" list with names.
5. Have someone else run it while you watch without speaking.
:::

:::resources
WATCH | Writing READMEs and onboarding docs developers can follow (search: README best practices developer onboarding documentation) | https://www.youtube.com/results?search_query=README+best+practices+developer+onboarding+documentation | note the quick-start structure
READ | the chapter once more after the video | — | time your own setup from a clean checkout
:::

:::checklist
- The quick start runs from a clean machine in under fifteen minutes.
- Prerequisites are things to obtain, with check commands and expected output.
- Secrets name their source, not just their name.
- Verification proves a round trip, not just that a process started.
- The README was tested by someone who did not write it, this quarter.
