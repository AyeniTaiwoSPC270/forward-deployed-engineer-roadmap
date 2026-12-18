# 22 · When the pipeline is the outage

> One bad pipeline change can block every deploy in a company. It is production infrastructure, and it deserves the same care as the service it ships.

## Five ways a pipeline takes everything down

**1. A required check that can never pass.** A typo in a workflow name, a removed job, a secret that expired: the check never reports, so the merge is blocked. The team discovers it at the worst moment, usually mid-incident.

**2. A deploy job that fails halfway.** The image was pushed, the deploy started, then the step timed out. Now the deployment is partially applied and the pipeline reports failure without telling you where it stopped.

**3. A shared credential or runner removed.** Someone rotates a token, or a self-hosted runner is decommissioned, and every pipeline that used it stops.

**4. A registry outage or quota.** The push fails, or worse, the pull on the target nodes fails during a rollout, and pods cannot start. This is why mirrors and pull-through caches exist.

**5. A pipeline change that deploys broken images.** The build passes, the deploy succeeds, and the application is wrong — because a build argument changed or a base image moved.

Each of these is a *process* failure, not a code failure, and each has a specific prevention.

## The resilience rules

**Do not make the pipeline a single point of failure for recovery.** Rollback must work when the pipeline does not:

- the previous digest is recorded outside the pipeline (in the release note, the repo, the runbook);
- the rollback command is a `kubectl` line or a platform button, not a workflow;
- the credentials for rollback are available to a human on call, not only to CI.

**Do not let one required check be the only gate.** Prefer two independent checks that prove different things; a single check is a single point of blockage.

**Keep a manual path, documented and boring.** A written procedure for "deploy this digest by hand" that a second person has followed once. Not for everyday use; for the day the pipeline is down and a security patch must ship.

**Pin what you depend on.** Actions by commit SHA, base images by digest where practical, package mirrors you control. Every unpinned dependency is a future outage with someone else's name on it.

## The discipline of pipeline changes

The pipeline is code. It gets:

- a pull request, with a reviewer who will be on call;
- a test: run it on a branch, verify it works, then merge;
- a rollback plan: what happens if this change breaks deploys, and how to revert;
- a change note: one line in the operations log.

The common failure is a "small fix" pushed straight to the default branch at 17:55 on a Friday. It has caused more outages than any application bug, because it affects every deploy.

## Detecting a pipeline outage before the team does

Two checks, run on a schedule, from outside the pipeline:

1. **A heartbeat deploy** to a throwaway environment, every hour: build a trivial image, push, deploy, verify, tear down. If it fails twice in a row, alert.
2. **A freshness check**: if no deploy has happened in 48 hours on a busy service, something is wrong — either the team stopped shipping or the path is broken. Alert on the second, ask about the first.

The heartbeat costs a few minutes of CI a day and catches the class of failure nobody notices until a release is blocked.

## The incident response, in sequence

When the pipeline is down and a release is due:

1. **State the impact**: cannot deploy, cannot roll back, or both. Those are different severities.
2. **Check the last deploy**: is production on a known-good digest? If yes, you have time.
3. **Revert the last pipeline change** if there is one. This restores most outages in under five minutes.
4. **If not**, follow the manual deploy procedure, with two people: one typing, one reading.
5. **Record the bypass** and the follow-up issue before you go home.
6. **Postmortem within 48 hours**, with the detection gap named.

Step 1 matters more than it sounds. "We cannot deploy" during a quiet week is an inconvenience; "we cannot roll back" during an incident is an emergency. Say which one you are in.

## The postmortem questions

- Did we detect it, or did the team notice?
- How long were deploys blocked?
- Was the rollback path affected? If so, why did it depend on the pipeline?
- What was the last change to the pipeline, and was it reviewed?
- What unpinned dependency was involved?
- What is the one change that prevents the repeat?

Six questions, one page. This is the same postmortem discipline as any other incident, applied to the machinery that ships everything else.

## What a client should hear after one

> A pipeline change on 3 February blocked deploys for 40 minutes. Production was unaffected and
> stayed on the previous digest throughout. The change was reverted, and we have since added a
> heartbeat deploy that alerts within an hour, plus a requirement that pipeline changes are
> reviewed by the on-call engineer.

Four sentences: impact, containment, fix, prevention. That is the whole shape of an incident report, and the honesty in sentence two is what earns trust.

:::resources
WATCH | CI CD outage lessons | https://www.youtube.com/results?search_query=ci+cd+pipeline+outage+postmortem+lessons | 20 min; how build systems fail
WATCH | Registry outage and pull-through cache | https://www.youtube.com/results?search_query=container+registry+pull+through+cache+high+availability | 15 min; surviving a registry outage
READ | Postmortem culture | https://sre.google/sre-book/postmortem-culture/ | the blameless review, in full
:::

:::practice "Break your pipeline on purpose"
1. Remove a required check's job from the workflow on a test repository. Watch the merge block.
2. Restore it, then add a heartbeat workflow that builds and deploys a trivial image hourly.
3. Write the manual deploy procedure, and have someone else follow it without your help.
:::

:::checklist
- My rollback does not depend on the pipeline working.
- Pipeline changes get a review and a revert plan.
- A heartbeat deploy alerts when deploys are blocked.
- I have written the manual deploy procedure, and someone else has used it.
:::
