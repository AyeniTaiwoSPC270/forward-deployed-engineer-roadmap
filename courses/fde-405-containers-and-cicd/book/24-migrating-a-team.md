# 24 · Moving a team onto a pipeline without a revolt

> A pipeline nobody uses is a document. Adoption is the deliverable, and it needs a plan with names and dates.

## Start with what they already do

Every team has a release process, even if it is not written down. Usually it is:

- one person who knows the deploy commands, and a README that is 60% accurate;
- a manual build, a manual copy, a restart;
- a change window on Thursday evenings;
- a rollback that is "call Sam".

The first task is not to replace it. It is to write it down: what happens, in order, with timings, and who does each step. That document is your baseline, your credibility and your measurement.

## The plan, in five phases

**1. Baseline (week 1).** Observe two real releases. Time them. Note the failures. Write the process down and get the team to agree it is accurate. No changes yet.

**2. One command that does what they do by hand (week 2).** A build script that produces the same artefact, then a deploy script that does what the manual process does, run by a human. No automation of triggering, no new platforms. It must be boring and equal.

**3. The pipeline in parallel (weeks 3–4).** Run the pipeline on main, deploy to a staging environment, and let one volunteer use the pipeline output while everyone else keeps the old path. Fix the gaps they find.

**4. Cut over the deploy (week 5).** Make the pipeline the only way to deploy. Keep the manual procedure as an emergency path with a two-person rule.

**5. Lock it in (week 6).** Branch protection, required checks, a rollback drill, and a page of documentation. Now it is the process, not the project.

Six weeks is realistic for one small team. Compressing it into one sprint produces a pipeline and a set of workarounds, which is worse than either.

## The objections, and honest answers

**"This will slow us down."** Show the baseline timing and the pipeline timing for the same change. If it is slower, fix that before asking for adoption. If it is faster, the argument is over.

**"The last attempt failed."** Find out why. Usually: no rollback, no staging, or a pipeline that only one person could fix. Address that specific reason in the plan.

**"We need to deploy at any time."** Then the pipeline must run in under five minutes and not require approval for a hotfix. Design for the constraint rather than arguing with it.

**"What if the pipeline is broken?"** The manual path, documented, with two people, and a bypass log. This answer is usually what gets the agreement, because it removes the fear of being blocked.

**"Who owns it?"** Name one person, publicly. A pipeline owned by "the team" is owned by nobody and rots.

## Making it stick

Three habits decide whether the pipeline survives its first quarter:

1. **Deploy through it every week**, including the unglamorous config changes. The manual path must not stay warm.
2. **Fix its failures immediately.** A pipeline that is broken for two days teaches everyone that the old way is faster.
3. **Show the numbers.** Duration, deploys per week, failed deploys, rollback time. A team that sees its own numbers improves them.

## The training that actually works

One hour, hands on, with their own application:

- make a one-line change, watch the checks run, merge;
- watch the deploy, read the verification output;
- break it on purpose, roll back, verify;
- find the log of their own deploy and explain what happened.

Four steps, each done by them, on their machine. A slide deck about pipelines teaches nothing; this teaches the whole loop in an hour and produces a team that can recover without you.

## What to leave behind

- The pipeline files, in the repository, reviewed.
- A one-page README: triggers, stages, how to deploy, how to roll back, who to call.
- The rollback drill, recorded once.
- The manual procedure, for the day the pipeline cannot help.
- A quarterly review date in the team's calendar: pin updates, dependency refresh, a drill.

That list is the difference between a delivery and a dependency. A pipeline that only the consultant can fix is a business risk dressed as an improvement.

## The metric that matters

**Deploys per week, and rollback time.** If deploys go up and rollbacks get faster, the migration worked. If deploys stay the same and only the tooling changed, the team has adopted a ceremony, and the next change will be resisted the same way.

:::resources
WATCH | Rolling out CI CD to a team | https://www.youtube.com/results?search_query=introducing+ci+cd+to+an+existing+team+adoption | 20 min; the change management problem
WATCH | DevOps culture and DORA metrics | https://www.youtube.com/results?search_query=dora+metrics+explained+deployment+frequency+change+failure | 25 min; what to measure, without theatre
READ | Continuous delivery in practice | https://continuousdelivery.com/ | the book's site; the patterns are still right
:::

:::practice "Baseline, then improve"
1. Write the current release process for a project you know, with timings and names.
2. Script the build and deploy so one command does what the manual process does.
3. Run the new path once in parallel and compare times. Write one paragraph a non-engineer would understand.
:::

:::checklist
- I have written down the existing process before changing it.
- There is one owner, named, and a manual path for emergencies.
- I have shown the team the before and after times.
- I have left a README and a quarterly review date behind.
:::
