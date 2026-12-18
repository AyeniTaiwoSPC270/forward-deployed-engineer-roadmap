# Failure, backups, and the disk that dies

> Every disk dies. Every database is restored from a backup eventually, and the only question is whether anyone has tested the restore. This chapter is the difference between an incident and a catastrophe.

## The failure ladder

Failures are not one thing. They form a ladder from annoying to existential, and each rung needs a different response.

**Transient.** A request times out, a connection resets, a lock is held for a moment. Response: retry with backoff and jitter, a bounded number of times, and only for operations that are safe to repeat.

**Partial.** One replica is down, one zone is unreachable, one dependency is slow. Response: degrade. Serve cached data, hide the feature, queue the write, return a clear message. The system stays useful at reduced quality, which is almost always better than an error page.

**Persistent.** A corrupted file, a bad deploy, a schema migration that deleted a column. Response: stop, assess, restore, and communicate. Speed matters less than not making it worse.

**Catastrophic.** The primary datacentre is gone, or the data is gone, or the credentials are leaked. Response: a written plan that was rehearsed, because you will not invent one at 3 a.m.

The engineering lesson: most of the value is in the transient and partial rungs, because they are where 99% of incidents live. Design for them first.

## Retries, and how they make things worse

A retry is the simplest resilience tool and the easiest to misuse.

```python
import random, time

def with_retry(fn, attempts=4, base=0.2):
    for i in range(attempts):
        try:
            return fn()
        except TransientError:
            if i == attempts - 1:
                raise
            time.sleep(base * (2 ** i) + random.uniform(0, 0.1))
```

Three properties make this safe. **Exponential backoff** gives a struggling dependency room to recover. **Jitter** stops a thousand clients retrying in lockstep, which is the thundering herd that turns a blip into an outage. **A bound** stops one request from occupying a worker forever.

Two rules make it correct. Retry only **idempotent** operations, or make them idempotent first with an idempotency key: a retried payment without one is a double charge. And retry only what can succeed on the second attempt: a 404 or a validation error will not.

The dangerous composition is retries at every layer. Three retries at the client, three at the gateway, three in the service, and three at the database is eighty-one attempts for one user action. That is how a small slowdown becomes a self-inflicted denial of service. Retry in one place, usually the outermost that understands the operation, and let failures propagate elsewhere.

## Timeouts are not optional

A call without a timeout waits forever, and a worker waiting forever is a worker that cannot serve anyone. Every network call needs a deadline.

```python
import requests
requests.get(url, timeout=(3.05, 10))   # connect, read
```

Set the connect timeout short — a connection that has not established in three seconds is not going to. Set the read timeout by the operation: a search may take 2 seconds, a report 60. And propagate a deadline across layers where the platform allows it, so the outer request's remaining time bounds the inner calls.

The failure mode without timeouts is the **cascading failure**: one slow dependency fills the connection pool, requests queue, health checks fail, the orchestrator restarts the service, the cold start hammers the already-struggling dependency, and the whole system falls over from a problem in one small part.

## Backups: the three questions

A backup is not a file. It is an answer to three questions.

**What is the recovery point objective?** How much data can you afford to lose? Five minutes means continuous replication or write-ahead log shipping. Twenty-four hours means a nightly dump. This is a business decision, and it determines the technology.

**What is the recovery time objective?** How long can you be down? Restoring a 500 GB database from object storage takes hours; a warm replica takes minutes.

**When did you last restore it?** This is the only question that matters, and the only one most teams cannot answer. A backup that has never been restored is a hypothesis.

The classic discipline is **3-2-1**: three copies, on two media, one off-site. For a solo project the practical version is: the live database, an automated daily dump in object storage, and a copy downloaded to your machine or a second provider once a week. For a business, add immutability (a backup that ransomware cannot delete) and retention long enough to notice a silent corruption.

Restore drills are cheap and rare. Once a quarter, restore the latest backup into a scratch environment, run the smoke tests, and write down the time it took. The first drill always reveals something: a missing extension, a credential that expired, a dump that excluded one schema.

## What actually causes data loss

It is almost never the disk. In rough order of frequency:

1. **A destructive command run against the wrong environment.** `DELETE FROM users` without a `WHERE`, on production, at 5 p.m.
2. **A migration that drops or renames a column** while old code still writes to it.
3. **A bad deploy that writes incorrect data** before anyone notices, so the "correct" state is already overwritten.
4. **Ransomware or a compromised credential.**
5. **A backup that silently stopped running** months ago because a token expired.
6. **Hardware failure.** Real, and last.

Notice that five of six are human or process failures, which means they are addressable with process. Require a typed confirmation for destructive operations on production. Make migrations expand-and-contract: add the new column, dual-write, backfill, switch reads, remove the old one in a later deploy. Alert when a backup job does not report success — silence is not success.

## The postmortem, without blame

After an incident, write five things: the timeline, the impact, the cause, what made it worse, and the changes. Keep it factual and short. "The deploy at 14:02 removed the index; queries went from 20 ms to 9 s; the p95 alert fired at 14:05; we rolled back at 14:11" is a postmortem. "Dev was careless" is not.

The most valuable line is **what made it worse**: the retry storm, the missing timeout, the dashboard that showed green because it only checked the process was alive. Those are the fixes that prevent the next incident, and they are usually cheaper than the fix for the original cause.

## A small project's disaster plan

You do not need a runbook the size of a bank's. You need one page:

- Where the data lives, and who can delete it.
- The backup schedule, where the copies are, and the command to restore.
- The three credentials that matter, where they are stored, and how to rotate each.
- Who to tell, and how, if it breaks.
- The one command that redeploys the last known good version.

Write it before you need it. Update it when the architecture changes. Test one line of it each month — restore the backup, rotate a token, redeploy — so that the page is a capability rather than a hope.

## The five-minute failure review

Before you call a service finished, run this review out loud. It takes five minutes and it finds the embarrassing gaps.

**What happens if this process dies right now?** If the answer is "a request is lost", say so and decide whether that is acceptable. If it is "the database is left locked", you have a bug. If it is "nothing, it restarts", you have earned the right to move on.

**What happens if the thing it depends on is down?** Not slow: down. Does the service retry forever, fail fast with a clear error, or hang? All three are choices; only one of them is usually deliberate.

**What happens if it receives the same request twice?** Retries make duplicates inevitable. If the operation is a payment or an insert, you need an idempotency key, not optimism.

**What happens at 3 a.m. with no laptop?** The answer must be a command someone else can run, or a rollback that does not require you. A runbook that depends on your memory is a single point of failure with a pulse.

**What would you look at first?** Name the dashboard, the log line and the query. If you cannot name them, you will spend the first twenty minutes of the incident finding them.

Five questions, and the answers become the on-call notes. The point is not to eliminate failure; it is to make the failure boring, because boring failures are the ones that do not become incidents.

## Saying what is happening while it happens

The technical work of an incident is half the job. The other half is the sentence you send at 14:06, because the people around you are making decisions with less information than you have.

A useful update has four parts, in this order: **what is affected**, **since when**, **what you are doing**, and **when you will next update**. For example: "Checkout is failing for roughly 5% of orders since 14:00. We have rolled back the 13:55 deploy and are watching the error rate. Next update at 14:20."

That message contains no cause and no promise of a fix, and it is still enormously useful. The affected group can route around it, support can answer customers, and nobody has to interrupt you to ask whether you know. The "next update" time is the part people forget, and it is the part that stops a steady stream of "any news?" messages, which are exactly the interruptions that slow the diagnosis.

Three habits make this easier. Keep a timeline as you go, in a scratch file, with timestamps — you will need it for the postmortem and you will not remember the order. Say "I do not know yet" rather than guessing; a wrong cause stated confidently costs more trust than an honest gap. And when it is over, send a closing message that says what happened, what changed, and what will prevent it, even if the answer is "we will investigate and report by Friday".

None of this is soft skills added on top of engineering. It is the delivery mechanism for engineering under time pressure, and an FDE who cannot do it will be judged on the silence rather than the fix.

:::practice "Break it on purpose"
1. Create a SQLite database with 10,000 rows. Back it up with `.backup`, then delete the original. Restore it and verify the row count.
2. Write a script that performs a destructive operation only when `--confirm` is passed with the exact environment name. Try to run it wrong three ways.
3. Add a timeout and a retry with jitter to a call to a slow endpoint you control (`time.sleep`). Log every attempt.
4. Simulate a cascading failure: a server that sleeps 10 s per request, hit by 20 concurrent clients with no timeout. Observe the pool exhaust, then add a timeout and observe the difference.
5. Write the one-page disaster plan for your project, then have someone else follow it without your help.
6. Schedule a monthly reminder to restore a backup. Put the result in the file.
:::

:::resources
WATCH | Failure, backups, and the disk that dies — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+failure+backups+disk+dies | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can state my RPO and RTO in one sentence each.
- I have restored a backup and timed it, not just created one.
- My retries have backoff, jitter, a bound, and only run on idempotent operations.
:::
