# The five projects

Five pieces of work, one per term from Term 2 to Term 6. They are what you show an employer
when the conversation moves from "what did you study" to "what have you built".

Each is judged the same way. Not by a grade from a tutor, but by a stranger using it.

## The standard

A project is shipped when **three people who did not build it** can do all of these without
asking you anything:

1. Find it — a URL or a repository, with a README that says what it is and who it is for.
2. Run it or use it — one command, one page, one click, no secrets to guess.
3. Do the one thing it is for — the job described in the first paragraph of the README.
4. Understand what happened when it failed — an error message that says what to do next.
5. Find out how it is looked after — who to contact, what it costs, what is known to be broken.

If they need you in the room, it is not shipped. That is the whole rule, and it is harder
than it sounds.

## The rubric

Every project is marked out of 100 with the same weights.

| Area | Marks | What earns them |
|---|---|---|
| Works | 30 | the main job works for the intended user, reliably, under normal conditions |
| Usable | 20 | a stranger completed the job unaided; the README is accurate |
| Durable | 15 | tests or checks that prove it still works; a rollback; no single point of failure you cannot name |
| Legible | 15 | the decisions are written down: what was rejected, what it costs, what is still wrong |
| Honest | 10 | known issues listed with the risk accepted; no claim unsupported by evidence |
| Shared | 10 | a public write-up: what it does, what broke, what you learned |

Pass is 70. A project below 70 is redone, not patched.

## The five

| # | Project | Term | File |
|---|---|---|---|
| 1 | The support tool | 2 | `p1-support-tool/brief.md` |
| 2 | The delivery app | 3 | `p2-delivery-app/brief.md` |
| 3 | The deployment | 4 | `p3-deployment/brief.md` |
| 4 | The data product | 5 | `p4-data-product/brief.md` |
| 5 | The engagement | 6 | `p5-engagement/brief.md` |

## What each one teaches that a course cannot

- **P1** that finishing is a skill: scope small, ship, hand over, stop.
- **P2** that a customer's constraints are the requirement, not an obstacle to the design.
- **P3** that running something in someone else's environment is a different job from building it.
- **P4** that data is only useful if someone can trust it, and trust is built with checks.
- **P5** that money changes the conversation: pricing, contracts, and the moment a client says no.

## Where the evidence goes

Keep one folder per project in your own repository, outside this programme:

```
project-name/
  README.md          what it is, who it is for, how to run it
  decisions.md       three decisions, the alternative each rejected, and the cost
  known-issues.md    what is broken, and the risk accepted
  evidence/          screenshots, a restore drill, a test run, a restore timing
  retro.md           half a page: what broke, what you would do differently
```

Add the URL to `progress/labs.csv` with `lab_id` = `P1`…`P5` and `passed` = `yes` when the
three strangers have used it. That row is what `tools/make_badges.py` reads.
