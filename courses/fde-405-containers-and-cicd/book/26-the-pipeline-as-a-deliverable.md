# 26 · The pipeline as a deliverable

> A pipeline you hand over is a product: someone else has to run it, fix it, and change it after you are gone. Most handovers fail at the third of those.

## What "handed over" means

Not "the files are in the repository". Handed over means:

- the client's engineer has changed it once, alone, and it worked;
- the failure modes are written down, with what to check;
- the credentials are theirs, not yours;
- the maintenance calendar exists and someone owns it.

The test is the same as every project in this programme: a stranger uses it without you in the room.

## The six artefacts

**1. A README for the pipeline**, not the application. One page:

```
Triggers:  PR → checks; main → build + push + staging; tag → production approval
Stages:    lint, test (unit, integration), build, scan, deploy staging, verify, deploy prod
Duration:  PR 4m10s, full 12m30s (p95, February 2028)
Deploy:    make deploy DIGEST=sha256:... ENV=staging
Rollback:  make rollback ENV=prod   (95 s, last drilled 4 Feb 2028)
Owner:     @name, reviewed quarterly
```

Six lines that answer 90% of the questions.

**2. A runbook for the failures that will happen.** Not every possible failure — the five likely ones:

| Symptom | First check | Fix |
|---|---|---|
| checks never report | is the job name right? is the runner pool up? | restore the job or the runner |
| build fails on a dependency | lockfile diff, registry status | `npm ci` / `pip install -r` with the committed lock |
| push denied | token expiry, registry permission | rotate per the inventory |
| deploy times out | `kubectl describe`, registry pull time | raise timeout, check image size |
| verification fails | which check, what code | rollback, then diagnose |

**3. The credential inventory.** Every secret and token, its purpose, owner, where it lives, how to rotate, and its expiry. Ten rows, and it is the document a security review asks for.

**4. The release record template.** The five-line release note from chapter 19, as a snippet someone can copy.

**5. The manual procedure.** For the day the pipeline is down. Written as steps, tested by two people.

**6. The maintenance calendar.** Four entries: pin updates (monthly), dependency refresh (monthly), base image rebuild (weekly, automated), rollback drill (quarterly).

## The training that makes it real

One hour, their machine, their application:

1. They make a change and merge it.
2. They watch the checks and read a failure.
3. They deploy to staging and read the verification.
4. They roll back and verify recovery.
5. They find the log of their own deploy and explain it back to you.

Do not type. If you type, they watched a video.

## The two-week window

For two weeks after handover, be available and quiet. Answer questions with a link to the artefact, not with a fix. When they ask "can you just do it", the answer is "let us do it together, you type".

After two weeks, ask one question: **what did you want to change and did not, because you were unsure?** Those answers are the missing documentation, and they are worth more than any review you could write yourself.

## What makes a handover fail

- **The pipeline depends on your account.** Your registry, your runner, your token. When you leave, it stops.
- **The knowledge is in the README but not in the calendar.** Nobody reads a README in month three; everyone sees a recurring event.
- **The clever parts are undocumented.** That cache config with `mode=max` and a custom key: if nobody knows why, someone will remove it, or worse, keep paying for it forever.
- **The pipeline is over-built for the team.** A service mesh and a canary controller for a team of two is a maintenance burden, not a gift.
- **No rollback drill.** The single most common gap, and the one that costs the most on the worst day.

## The handover conversation

Say this, once, out loud, in the meeting:

> Everything here is yours now. The credentials are yours, the repository is yours, and the
> calendar entry is yours. If the pipeline breaks, the runbook has five failures and their fixes;
> if it is something new, you can reach me for two weeks, and after that I will help you find the
> answer rather than give you one.

That last sentence is the professional boundary that keeps a relationship healthy, and it is honest.

## The measure

Did the client deploy in the month after you left, without asking you anything? If yes, the handover worked. If no, the pipeline was a dependency, whatever the documents say.

:::resources
WATCH | Writing runbooks that work | https://www.youtube.com/results?search_query=writing+effective+runbooks+oncall+sre | 25 min; the format that gets used
WATCH | Knowledge transfer in software teams | https://www.youtube.com/results?search_query=knowledge+transfer+handover+software+project | 20 min; why documentation alone fails
READ | Google SRE workbook: on-call | https://sre.google/workbook/on-call/ | runbooks, and what makes them usable
:::

:::practice "Hand over to a stranger"
1. Write the six artefacts for a pipeline you built.
2. Have someone who did not build it deploy and roll back using only the artefacts. Watch, do not help.
3. Add every question they asked to the runbook or the README, then have a second person repeat the test.
:::

:::checklist
- The client's own credentials are in place, and mine are removed.
- Five failure modes are in the runbook with first checks.
- Someone else has deployed and rolled back without me.
- There is a dated review entry in their calendar, with a name.
:::
