# Handover and the demo

> A demo is not a product tour. It is an argument that the thing works when the client uses it.

The forward deployed engineer's engagement ends, by design. The measure of the work is not what you built while you were there; it is what the client's team can run, change, and fix after you leave.

Handover is an engineering activity, not a meeting at the end.

## Handover starts on day one

The artefacts that make a handover work are cheap to create continuously and expensive to reconstruct:

- **The README**, tested by a stranger.
- **The runbook**, rehearsed by the client's on-call engineer.
- **The ADRs**, explaining why, not just what.
- **The access inventory**: every account, role, token, and subscription, with an owner and a rotation date.
- **The known-issues list**: the five things you know are fragile, with the first symptom of each.

If you write these in the last week, they will be incomplete and the client will discover the gaps in production.

## The access inventory

Most handover failures are access failures: a deploy key held by a contractor who left, a domain registered to a personal email, an environment variable only in someone's shell history.

Keep a single table:

| Item | Where | Owner | Rotation | Notes |
|---|---|---|---|---|
| Production DB | cloud console | client platform team | 90 days | admin role; break-glass only |
| Deploy token | CI secrets | FDE, until handover | on handover | revoke after transfer |
| Domain | registrar | client marketing | annual | auto-renew on |

Every row without a client owner is a row that becomes an outage or a security finding. The table is also a checklist for offboarding: revoke everything in the "FDE" rows on your last day, and confirm it.

## Shadowing, then reverse shadowing

Knowledge transfer that works has two phases:

1. **You do, they watch.** Walk through a deploy, a rollback, and a runbook procedure, narrating decisions.
2. **They do, you watch.** They execute the same procedures while you say nothing unless something is about to break.

The second phase is the one that reveals gaps. A runbook that seemed clear becomes three questions when someone else follows it. Fix the runbook, not the person.

Do this at least twice per critical procedure, and once with the client's actual on-call engineer — not their manager.

## The demo

A demo has one job: show the client that the thing does what they asked, with their data, in their environment. Everything else is decoration.

Rules that make demos useful:

- **Demo the boring path first.** The main workflow, end to end, slowly. Then one edge case you handled.
- **Use real data**, or data that looks real. Fake names and three records tell the client nothing about performance or fit.
- **Show the failure mode.** Deliberately trigger a validation error, or show the alert firing in staging. It builds more trust than a perfect run.
- **Know what you will not show**, and say so before they ask.
- **Leave the environment running** for a week, with a link and a test account.

:::box warn "The demo that lies"

A demo on a laptop, with a local database, seeded data, and a mocked payment provider proves that the code runs. It does not prove the client can use it. If the real environment is not ready, say so and demo what exists — the credibility you keep is worth more than the feature you fake.

:::

## The final week

A handover week that works looks like this:

| Day | Activity |
|---|---|
| Mon | Access inventory review with the client owner; revoke what is not needed |
| Tue | Reverse-shadow deploy and rollback with the client engineer |
| Wed | Reverse-shadow the runbook for the top two alerts |
| Thu | Known-issues walkthrough; agree owners for each |
| Fri | Final demo, documentation index, and a written "what I would do next" |

The last document — "what I would do next" — is the one clients quote back a year later: the technical debt you did not pay, the three improvements with the highest return, and the one thing you would fix first if you had another month.

## Saying no at the end

Handover often comes with a request to "just add one more thing". The professional answer is a written trade-off: what it would cost, what it would delay, and what risk it adds to the handover. Sometimes the right call is to build it; sometimes it is to leave it on the list with a clear description.

What is never right is to leave the client believing the system does something it does not. The truth, written down, is the deliverable.

:::terminal
$ git tag -a handover-2027-06 -m "State at handover, 20 Jun 2027"
$ git push origin handover-2027-06
$ ./scripts/access-audit.sh    # lists every credential and its owner
:::

:::practice
Write the handover index for a project you have worked on: README, runbook, ADRs, access table, known issues, and "what I would do next". One page, with links. Then ask someone unfamiliar to follow the README and note every question they ask.
:::

:::resources
WATCH | Handover and the demo — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+handover+demo | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every credential has a named client owner.
- A client engineer has executed a deploy without my help.
- A client engineer has executed a rollback without my help.
- I have a known-issues list with first symptoms.
- I have written "what I would do next".
:::
