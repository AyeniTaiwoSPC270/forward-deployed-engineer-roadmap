# Working inside someone else's environment

> At a product company, you own the servers, the deploy pipeline and the database. As a forward deployed engineer, you usually own none of them. The engineering is the same; the permissions, the change control and the consequences are not.

## What changes when it is their building

Five differences, and each one changes how you work.

**You do not have root.** Access is granted per system, often per person, often time-limited. The command that would take thirty seconds on your laptop needs a ticket, an approval, and a maintenance window.

**Change control is real.** A production change may need a CAB review, a rollback plan, a test evidence pack and a named approver. The process exists because their business depends on it, and treating it as bureaucracy is the fastest way to lose the account.

**The data is not yours.** It belongs to their customers, under a contract and often a regulation. Copying it to your laptop for debugging is a data-protection incident, not a convenience.

**The blast radius includes their revenue.** A mistake is not a failed test; it is orders not taken, invoices not sent, a regulator asking questions. That should make you careful, not paralysed.

**You are a guest.** Their engineers will maintain this after you leave. Every artifact — script, document, dashboard — is either a gift or a burden, and the difference is whether it explains itself.

## Access: the minimum, in writing

Start with an access inventory, before you need it. For each system: what you need, why, for how long, and who grants it.

```text
System        Access needed        Purpose                 Duration   Owner
Prod DB       read-only replica    diagnose data issues    90 days    DBA lead
App server    deploy via pipeline  release changes          ongoing    Platform
Logs          read, 30-day window  incident response        ongoing    SRE
Secrets vault read app/*          rotate credentials       ongoing    Security
```

Three practices that prevent pain.

**Request the least privilege that works.** Read-only replicas instead of primary, a scoped role instead of admin, a short window instead of permanent. If read-only is enough, asking for write access costs you trust for no benefit.

**Get it in writing, and record the expiry.** Verbal access granted by someone who leaves is access you cannot justify in an audit. A one-line email is enough; keep it with the project.

**Never share accounts.** Your work must be attributable to you. A shared `admin` login means nobody can tell who changed what, which is exactly the question asked after an incident.

When access is slow — and it will be — plan for it. The first week of an engagement should be discovery and setup that does not need production, so that the week the access arrives is not the week the work starts.

## Change control, without the theatre

The process is not the enemy; surprise is. Four habits make change control work for you.

**Read the process once, and ask what the approver needs.** Usually: what changes, why, how it was tested, how it rolls back, and when. Produce those five things and most reviews are short.

**Batch changes sensibly.** One change with a clear scope is easier to approve than twelve small ones, and easier to roll back than a tangle. But do not batch unrelated risk: a database migration and a UI tweak should not share a rollback.

**Rehearse in a lower environment that resembles production.** If the only difference is data volume, say so and test with a realistic volume. "Works in staging" is not evidence when staging has 500 rows and production has 5 million.

**Have the rollback written before the deploy.** A command, a flag, a pipeline step. If the rollback is "redeploy the previous version", confirm the previous version still works with the current schema — the expand-and-contract discipline from the migrations course.

## Data handling, precisely

The rules are usually simpler than the fear around them, and stricter than you expect.

**Never copy production data to a personal device.** Not a CSV, not a database dump, not a screenshot with customer names. If you need realistic data, generate it or use an approved masked extract.

**Redact in logs and screenshots.** Ticket numbers are fine; email addresses, card numbers and access tokens are not. Before pasting a log into a ticket, scan it.

**Know the residency rule.** Data may be contractually forbidden from leaving a country or a network. That decides where your tooling runs, and it is a question to ask on day one, not after you have built a pipeline that ships data to a US SaaS.

**Delete when done.** Temporary extracts, debug dumps, local copies. A retention habit is part of access hygiene.

If you are unsure, ask the security contact and write the answer down. "I assumed it was fine" is not a defence in a data-protection review.

## Designing for their operations team

The system will be run by people who did not build it. Three design choices make that survivable.

**One command to check health**, with output a non-expert can paste into a ticket.

**Configuration in one place**, documented, with a `.env.example` and a list of required values. Nothing hidden in a shell profile.

**Logs they can find and rotate**, in a documented path, with retention. And a documented backup and restore command that their team has run once, with you watching.

Write the runbook for the person on call at 3 a.m. who has never seen your code. Then have that person — or someone like them — follow it while you watch silently. Every question they ask is a missing line.

## The handover is the deliverable

The engagement is not done when the feature works. It is done when their team can run, monitor, debug and change it without you.

A handover pack that earns its name:

1. **Architecture**, one diagram and five sentences on the data flow.
2. **Runbook**, the ten operations they will actually perform, with commands.
3. **Access inventory**, who has what and how to remove it.
4. **Known limitations**, honest, including the thing you would fix first.
5. **Decision record**, the three choices you made and the alternatives rejected.
6. **A recorded walkthrough**, thirty minutes, of a deploy and a rollback.

Then run a reverse-shadowing session: they do it, you watch and say nothing unless something breaks. That session finds more gaps than any document review, because the gaps are exactly the things you do automatically and never wrote down.

## The professional posture

Three sentences worth internalising.

**"I don't know yet, and here is how I will find out."** Customers trust this more than confident guesses, because they have been burned by confident guesses.

**"That change needs their approval; here is what I will send them."** You are not bypassing the process to be helpful; you are making the process fast by preparing the evidence.

**"This will be maintainable by your team; let me show you how."** The goal is not dependency on you. It is capability that stays.

:::practice "Write the guest's checklist"
1. Build the access inventory for a project you work on: system, access, purpose, duration, owner.
2. Find one place where you have more access than you need. Request the reduction.
3. Write the five-part change request for a deploy you have done: what, why, tested how, rollback, when.
4. Take a production log line and redact it for a ticket. List what you removed and why.
5. Write a runbook for one operation, then have someone follow it without your help. Fix every question they asked.
6. Run a reverse-shadowing session: someone else deploys, you watch silently. Record the gaps.
:::

:::resources
WATCH | Working inside someone else's environment — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+working+inside+someone+else%27s+environment | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I have least-privilege access, documented, with an expiry and an owner.
- Production data never touches my laptop, and my logs and screenshots are redacted.
- Every engagement ends with a handover their team has actually performed.
:::
