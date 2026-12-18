# Project 2 — The delivery app

**Term 3 · medium · 5 weeks · a named customer and a public URL**

## The job

Build and ship a small product for a person or a small organisation, with a public URL, a real
deployment, and one deliberate rollback. This is the project where you find out that shipping
is a different skill from building.

A product, here, means: several screens, a database, real users (a dozen is plenty), and one
thing it does better than the spreadsheet it replaces.

## The customer

A named human, not a market. Someone who will send you a message at 21:00 saying it is broken.
Write down, before you start, how you will handle that message; it will arrive.

## Deliverables

1. **The application**, deployed, with a public URL and HTTPS.
2. **A release**, with the previous version still deployable. Then a **deliberate rollback**,
   timed and recorded, in front of the customer.
3. **Tests**: at least 15, covering the money path (or the equivalent path where a mistake
   would hurt). One test must fail if the main job breaks.
4. **README.md** for a stranger: what it is, who uses it, how to deploy, how to roll back.
5. **decisions.md**: five decisions, each with the alternative and its cost.
6. **known-issues.md** with the risk accepted by the customer, in writing.
7. **A public write-up** with one screenshot and the rollback time.

## Success test

Three strangers: one creates an account and does the main job; one reads the README and deploys
the app from scratch on a clean machine; one breaks it on purpose and follows your error
message to the fix.

## The constraints that make it real

- **The customer's constraints are the requirement.** If they will not pay for a managed
  database, design for the database they will pay for, and write the consequence down.
- **No feature without a user.** Every screen has a named user who asked for it.
- **One rollback is compulsory.** A release that was never rolled back is a release you do not
  know how to undo.

## Rubric notes

- **Works (30).** The main job works for real users for at least a week. Error rate and latency
  are visible somewhere; you can say what they were.
- **Usable (20).** A stranger signed up without help. The error pages say what to do next.
- **Durable (15).** Tests on the money path, a rollback with a time, a database backup you
  have restored once.
- **Legible (15).** `decisions.md` includes the decision you would make differently now.
- **Honest (10).** Known issues include the one you did not fix because of time, with the risk.
- **Shared (10).** The write-up explains a failure, not only a success.

## Anti-patterns

- A "portfolio project" with no users and a fake dashboard of invented data.
- Adding authentication you wrote yourself, badly, when a library would do.
- Deploying to a free tier that sleeps, then discovering it at the demo.
- A rollback plan that is "redeploy the old commit" and has never been tried.
- A README that starts with the tech stack instead of the customer's problem.

## The five weeks

| Week | Work |
|---|---|
| 1 | the customer, the one job, the screens, the data model |
| 2 | build the main path end to end, deploy early, give it to the customer |
| 3 | the second path, tests, error handling |
| 4 | polish, backups, monitoring, the deliberate rollback |
| 5 | docs, handover, the public write-up |

Deploy in week 2, not week 5. Everything you learn from a real deployment is learned too late
otherwise.
