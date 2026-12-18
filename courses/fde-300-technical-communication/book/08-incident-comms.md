# Incident communication

> During an incident, every minute of silence is filled by someone's imagination, and imagination is worse than the truth. The update is a control surface, not a courtesy.

## What incident comms is for

Three audiences, three jobs:

- **The responders** need a shared picture: what is broken, what has been tried, who is doing what. This is coordination, and it lives in the incident channel.
- **The client** needs to know whether their business is affected, what you are doing, and when they will hear next. This is trust maintenance, and it lives in one status page or one email thread.
- **The organisation** needs a record: what happened, what it cost, what changes. This is the review, written after.

Confusing these produces the two classic failures: a client-facing message full of internal jargon and speculation, or an internal channel that becomes the only place the client's answer exists and is never sent.

## The update format

Four fields. Every update, same order:

```
Status:     Investigating / Identified / Monitoring / Resolved
Impact:     what customers experience, in their terms, with numbers
Action:     what we are doing right now
Next update: a time, not a duration
```

Example:

> **Status:** Identified. **Impact:** since 09:14, about 12% of orders fail at checkout with a payment error; approximately 300 orders affected. **Action:** we have disabled the faulty payment provider and are routing to the backup; retries are in progress. **Next update:** 10:05.

Note what is absent: the root cause hypothesis, the engineer's name, the word "intermittent" with no number, and any estimate of when it will be fixed. All four cause more problems than they solve.

## Time-boxed updates, not estimate-based ones

"Next update: 10:05" is a promise you can always keep. "Fix expected in 30 minutes" is a promise you cannot, and each broken one costs more trust than the silence it replaced.

The cadence: every 30 minutes during an active incident, every 60 during monitoring, hourly at most for long incidents. Choose the cadence at the start, state it, keep it, and if there is nothing new say so: "no change since 09:45; still monitoring; next update 10:45". A scheduled message saying nothing has changed is worth more than a gap, because it proves someone is watching.

## Impact in the customer's units

Translate everything:

| Internal | Client-facing |
|---|---|
| `payment-svc` 5xx rate 40% | About 40% of checkout attempts fail |
| `queue_depth` 82,000 and rising | Orders are delayed by roughly 20 minutes |
| `replica lag` 90 s | Some customers see order history that is a minute out of date |
| `redis` evictions | We are seeing slower page loads for some users |

Numbers, units, and the customer's own vocabulary. If you do not know the impact, say that: "we know checkout is failing; we do not yet know how many customers are affected and will report by 10:05". That sentence is honest and it buys you thirty minutes.

## What not to write

- **Speculation about cause.** "It might be the deployment" turns into a client's urgent call to their own team about the deployment. Say "we are investigating; we have not yet identified a cause".
- **Blame, including self-blame.** "The config was wrong" invites a conversation about who wrote it. Later, in the review, that conversation is legitimate. During the incident it is a distraction.
- **Reassurance without evidence.** "Everything is under control" is read as "they do not know". Facts reassure; adjectives do not.
- **Premature resolution.** Do not move to "Resolved" until you have watched the system stay healthy for the monitoring window. Undoing a resolution is the worst message you can send.

## The incident channel

Discipline inside the channel:

- **One incident lead.** They write the updates, make the calls, and are not the person debugging. Anyone can propose; the lead decides.
- **A scribe, or the lead writes as they go.** Timestamps on everything: 09:14 alert, 09:20 identified, 09:31 provider disabled.
- **Facts separated from hypotheses.** A hypotheses list is useful and should be labelled as such; unchallenged guesswork written in the same register as fact wastes twenty minutes.
- **No side channels.** The side conversation between two engineers is where the fix is usually found, and where the rest of the team loses the thread. Report the finding back in one line.

## The client's own incident

Sometimes the client is the one having the incident and you are the responder they call. The rules invert slightly: you are a guest, and the client's communications lead owns the external message. Your job is to supply accurate impact and action statements, fast, in their register, and to resist being drawn into public speculation.

Write to their comms lead, not around them. A forward deployed engineer who posts directly to a client's customers has created two problems.

## Handover during a long incident

Incidents outlive shifts. A written handover beats a conversation:

> **State:** checkout failing for 12% of orders; provider B disabled, routing to C; retries clearing at ~200/min, 4,000 left.
> **Working:** monitoring the retry backlog, expect clear by 11:20.
> **Not working / ruled out:** DNS, certificates, deploy (no deploy since Tuesday).
> **Open questions:** why did B's error rate spike; is it their outage or our config.
> **Next:** if backlog is not falling by 11:30, escalate to platform.

Ten lines, and the next person is as informed as the last. The failure mode this prevents — the oncoming engineer re-diagnosing what was already ruled out — is the most expensive form of duplicated work in operations.

## The postmortem, and the difference from the update

The update is for the duration; the review is for after. A useful one has: a timeline with timestamps, the impact in numbers, contributing causes (plural — single-cause stories are usually wrong), what worked, what did not, and actions with owners and dates.

Two rules make it real: **blameless in wording, specific in facts**, and **actions must be tickets**, not intentions. A review with eleven "we should" statements and no tickets has produced a document, not a change.

## Templates as a control

Keep the four-field update as a snippet in the incident channel's pinned message or a `/incident` command that inserts it. Under stress, people use what is already in front of them. The template is the cheapest way to make good communication the path of least resistance.

:::practice "Run a comms drill"
1. Write an update for a plausible incident: checkout failing for 12% of orders, cause unknown, five minutes in.
2. Compare with the four-field format. Remove speculation, blame, and estimates.
3. Write the "no change" update for thirty minutes later, and the resolution update stating what was watched before declaring it.
4. Write the handover for a shift change, in ten lines.
5. Write the postmortem skeleton with three contributing causes and two actions with owners.
:::

:::resources
WATCH | Incident communication and status updates under pressure (search: incident communication status updates SRE) | https://www.youtube.com/results?search_query=incident+communication+status+updates+SRE+postmortem | write the four-field template from memory
READ | the chapter once more after the video | — | find an incident update you sent that speculated
:::

:::checklist
- Every update has status, impact, action, and a next-update time.
- Impact is stated in the customer's units, with numbers.
- No speculation, blame, or time estimates.
- Cadence is set at the start and kept, including "no change" updates.
- Resolution waits for the monitoring window, and the review's actions are tickets.
