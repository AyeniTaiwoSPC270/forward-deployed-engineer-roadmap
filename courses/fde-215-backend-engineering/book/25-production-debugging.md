# Debugging a service you cannot restart

> In development you attach a debugger. In production you have logs, a request id, and a client on the phone. The skill is narrowing the search without changing the system you are trying to observe.

## Triage before diagnosis

Four questions, in order, each of which can end the investigation.

**Is it all requests or some?** Check the error rate and latency by route, by tenant, by status code. "Checkout is slow" is often "checkout for one tenant on one plan is slow", which is a different bug.

**When did it start?** Correlate with deploys, config changes, traffic changes, and third-party status pages. A deploy five minutes before the first error is the hypothesis.

**Is it us or them?** Check downstream latency and error rates first. A third-party provider at 30% error is not a bug in your code, and the fix is a fallback, not a refactor.

**Is it one instance or all?** A single bad instance means a resource problem (memory, connections, disk); all instances means a code or dependency problem.

Four questions, two minutes, and they usually name the next step.

## Read the logs as a story

Filter by the request id, sort by time, and read the sequence across services.

```
10:11:12.001 request.start  POST /checkout rid=9f2c
10:11:12.040 db.query       SELECT cart... 38ms
10:11:12.380 http.client    POST payments 340ms status=200
10:11:12.381 db.query       UPDATE orders  0ms  <- deadlock?
10:11:12.382 error          deadlock detected
```

The story is the timing: 340 ms in the payment call, then an immediate deadlock on the update. The bug is probably a transaction held open across the HTTP call — the payment call happened inside the transaction, and the lock was held for 340 ms, long enough for a conflict.

That diagnosis comes from the sequence, not from the stack trace. Logs with timestamps at the phase boundaries are what make it possible.

## The five production failure shapes

**Latency rising with no errors**: a resource approaching saturation — pool, connections, CPU, or a downstream slow. Check the golden signals.

**Errors on one route**: a code change, a bad deployment to one instance, or data that only that route reads.

**Intermittent 500s**: a race, a connection dropped by a proxy, or a timeout that is slightly too short. Look for the pattern in the timing.

**Everything slow after a deploy**: a missing index in a migration, a config value not set, or a new synchronous dependency in the request path.

**A slow creep over days**: a memory leak, a connection leak, or an unbounded cache. Restarting fixes the symptom and hides the cause.

## Live inspection, safely

`py-spy dump --pid <pid>` prints the stack of every thread without stopping the process. It is the closest thing to a debugger in production, and it needs no code change.

`py-spy top` shows which functions are consuming CPU. `--duration 30` gives a profile over time.

```bash
py-spy dump --pid 1234
py-spy record -o profile.svg --pid 1234 --duration 30
```

The rule: read-only inspection is safe; anything that pauses the process (a breakpoint, a full memory dump on a large heap) is an incident of its own. Take a snapshot of the heap only when you must, and expect a pause.

## Feature flags as a debugging tool

A flag lets you turn off a suspect path in seconds, which is often more valuable than finding the bug immediately.

- **Kill switch per integration**: disable the payment provider and fall back to queued processing.
- **Flag per code path**: revert behaviour without a deploy.
- **Flag per tenant**: isolate a customer hitting an edge case.

The requirement: flags are read at request time (or cached for seconds), and the default is safe when the flag service is unreachable.

## Canary and rollback

The fastest fix for a bad deploy is the previous deploy.

- **Deploy to one instance**, route 5% of traffic, watch errors and latency for ten minutes.
- **Promote or roll back** automatically on the error-rate threshold.
- **Keep the previous image** ready, and make rollback one command.
- **Roll back before diagnosing.** Diagnosis happens better once users are served.

The discipline is boring and it is the difference between a five-minute incident and a forty-minute one.

## Reproducing without production

Once you have a hypothesis, reproduce it outside production: same input, same data shape, same timing. If it only reproduces under concurrency, reproduce with a load test.

If it cannot be reproduced at all, the next step is instrumentation, not guessing: add a log line at the suspected boundary, deploy, and wait. That is slow, which is why the existing logs should already be good enough for the first three hypotheses.

## Communication

While debugging, someone must talk to the client. Three updates:

**Acknowledged**: "We see the errors on checkout, investigating, next update in 20 minutes."

**Diagnosed or narrowed**: "The payment provider is returning errors; we have queued the affected orders."

**Resolved**: "Fixed at 10:42; 37 orders were queued and have been processed; here is what happened."

Technical debugging and communication are separate jobs, and one person cannot do both well. On a two-person team, the FDE often does both; on a client site, say explicitly who is doing which.

## The write-up

After the incident, four paragraphs:

1. **What happened**, in the client's terms, with timestamps.
2. **Why**, the mechanism, not the symptom.
3. **What caught it** — and what would have caught it sooner.
4. **What changes** — a test, an alert, a guard, with an owner and a date.

The value is in 3 and 4. An incident that ends with "fixed" and no change to the system that allowed it will recur, and the second write-up will be harder to write.

:::practice "Debug without a debugger"
1. Take a service with a deliberately introduced deadlock; find it from logs and `pg_stat_activity` only.
2. Use `py-spy dump` on a process stuck in a blocking call.
3. Correlate a latency spike with a deploy time in the logs.
4. Add a kill switch for one integration and verify the fallback.
5. Run a canary deploy with automatic rollback on error rate.
6. Write the four-paragraph incident note for the drill.
:::

:::resources
WATCH | Debugging a service you cannot restart — lecture (search: backend engineering api) | https://www.youtube.com/results?search_query=backend+engineering+api+debugging+service+cannot+restart | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I triage with four questions before forming a hypothesis.
- Logs carry a request id and phase timings, so a request reads as a story.
- Rollback is one command, and it happens before diagnosis.
:::

## The on-call notebook

The difference between a forty-minute incident and a four-hour one is usually a page of notes written before it started. Keep it in the repository, not in someone's head.

**The dashboard URL** and the three panels that matter: error rate by route, p99 by route, pool saturation.

**The queries** for the five failure shapes: blocked queries, connections in use, queue depth, recent deploy times, top routes by error count.

**The commands** for a restart, a rollback, a feature-flag flip, and a log query by request id — each copy-pasteable, each tested.

**The escalation list**: who owns the database, the payment provider account, the DNS, and the deploy pipeline, with a phone number and a timezone.

**The last three incidents** in one line each: what broke, what fixed it, how long it took.

That page is not documentation for the reader; it is the tool the person at 3 a.m. reaches for. Write it while calm, review it after each incident, and delete the entries that no longer work.

## The post-incident review that changes something

A review with no owner and no date is a meeting. Three questions turn it into work:

**What would have caught this sooner?** An alert, a test, a log line, a canary. Pick one and file it.

**What made it worse?** A missing timeout, a retry storm, a slow rollback, an unclear runbook. Fix the amplifier, because it will amplify the next incident too.

**What did we get lucky with?** The honest answers here are the most valuable, because luck is not a control.

Then close the loop: the follow-up items appear in the next sprint, and the review is linked from the incident, not lost in a document store. A team that reviews incidents and ships the follow-ups gets monotonically better; a team that writes eloquent reviews and ships nothing gets the same incident annually with a new author.

## A worked drill

A realistic exercise, runnable in an afternoon with a small service and a database.

**Set up.** An endpoint that reads the database inside a transaction and then calls a slow fake payment service (a local server that sleeps 400 ms). A load generator at 20 requests per second.

**The failure.** Under load, the endpoint starts returning 500s with "deadlock detected", and p99 rises to 3 seconds. Nothing in the code mentions a lock.

**The investigation.** The error rate is 8% and rises with load; the p99 of the payment call is 400 ms; the pool is at 95% utilisation. The logs show the transaction opening before the payment call and committing after it. The holding time is 400 ms per request, and 20 requests per second over a 10-connection pool guarantees contention.

**The fix.** Move the payment call outside the transaction: read what you need, close the transaction, call the provider, then open a new short transaction to write the result. Holding time drops from 420 ms to 5 ms, and the deadlocks disappear.

**The lesson.** The bug was not the deadlock; it was the transaction boundary. A deadlock is a symptom that says "locks held too long", and the fix is almost always to shorten the critical section rather than to add retries.

**The guard.** A code-review rule: no network call inside a database transaction. Enforce it with a test that asserts the provider is called after the commit, or with a lint that flags `await client.` inside `async with db.transaction()`.

That drill exercises the whole chapter: triage by error rate, a hypothesis from log timing, confirmation from pool metrics, a structural fix, and a guard so it cannot recur. Running it once is worth more than reading the checklist twice.

## What to instrument before you need it

Three additions to a service pay for themselves the first time it misbehaves, and all three are cheap.

**A slow-request log.** Any request over one second logs the route, the total time, and the time in each phase. It turns "it was slow at 14:20" into a list of exactly which requests were slow and where.

**A dependency latency metric** per downstream, with p50 and p99. When a provider degrades, that metric moves before your own error rate does, which gives you minutes of warning.

**A deploy marker** on every dashboard. Every latency graph should show a vertical line at each deploy, because the correlation is the single most useful piece of context in an incident and the single most annoying thing to reconstruct afterwards.

None of these require a new system. Three log lines, one histogram, one annotation, and the next incident starts with three hypotheses already eliminated.

## Checklist for the first ten minutes

A list to read while the client is on the phone, in order.

1. **Confirm the symptom** with a number: error rate, p99, which route, since when.
2. **Check the deploy log** for anything merged in the last hour.
3. **Check the provider status page** for every dependency the route touches.
4. **Open the dashboard** and look at the golden signals, in that order.
5. **Pull one failing request** by id and read its log sequence.
6. **Check the pool and the queue depth** before forming a theory.
7. **Roll back** if a deploy is the likely cause; diagnosis is easier with users served.
8. **Post an update** with a time for the next one.
9. **Write the hypothesis down** and the evidence for and against, so the next person can continue.
10. **Only then** change code.

The order matters: steps 1–4 are almost free and eliminate most hypotheses; step 7 is the one teams skip because diagnosis feels more productive than reverting. It rarely is.
