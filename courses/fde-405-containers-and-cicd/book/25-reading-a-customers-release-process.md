# 25 · Reading a customer's build and release process

> You have one hour and a stranger's repository. What you find in that hour decides whether the engagement is a two-week fix or a six-month rebuild.

## The hour, in four passes

**Pass 1 — the shape (10 minutes).** What exists? Read the tree, the CI config, the deploy scripts, the README.

```bash
ls -la
find . -maxdepth 2 -name "*.yml" -o -maxdepth 2 -name "*.yaml" -o -maxdepth 2 -name "Dockerfile*" | head -30
wc -l README* 2>/dev/null
```

**Pass 2 — the pipeline (15 minutes).** Open the workflow files and answer: what triggers it, what jobs run, what is required, what deploys, and with which credentials.

**Pass 3 — the last ten releases (15 minutes).** Look at the history, not the intention. `git log --oneline -20` on main, the tags, the deploy logs, the last five failed runs.

**Pass 4 — the humans (20 minutes).** Ask three questions: who can deploy, what happens when it breaks, and what was the last incident? The answers tell you more than the YAML.

## What the repository tells you

| Signal | What it usually means |
|---|---|
| no CI config at all | deploys happen by hand, and one person knows how |
| a 400-line workflow file with 12 jobs | history of patching, not design; expect hidden dependencies |
| `latest` tags in deploy files | nobody can say what is running; incidents take hours |
| no tests, or tests that are excluded in CI | the gate is a formality |
| secrets in the workflow as literals | the repo has leaked before, or will |
| deploy steps commented out | the pipeline rotted and the team works around it |
| a `deploy.sh` with 300 lines | the real process, undocumented, and fragile |
| migrations in the deploy script | rollbacks are probably one-way |

A repository is an honest witness. People describe their process as they wish it were; the files show what it is.

## The five questions that reveal the most

**1. "Show me the last deploy."** They will open a log, or a terminal history, or say "Sam did it". All three answers are informative.

**2. "How do you know what is running in production right now?"** A digest or a version number is a good answer. "It should be the latest" is a finding.

**3. "When did you last roll back, and how long did it take?"** The answer is either a number or a silence, and the silence is expensive.

**4. "What happens when the pipeline is broken?"** A documented manual path is maturity; blank looks are a single point of failure.

**5. "Who can change the deploy configuration?"** If the answer is "everyone with repository access", you have found the first fix.

## Scoring what you find

A simple four-part score, for the report and for your own planning:

| Area | 1 | 3 | 5 |
|---|---|---|---|
| Reproducibility | deploys by hand | scripted but undocumented | one command, versioned, reviewed |
| Traceability | "the latest" | a version number | digest plus commit plus release note |
| Reversibility | nothing | a script someone knows | tested rollback under two minutes |
| Safety | no tests in the gate | tests, sometimes skipped | required checks, pinned deps, scanning |

A project scoring 5/20 is not a crisis; it is a plan. A project scoring 18/20 does not need you, and saying so is a good use of an hour.

## What to say in the meeting

Twenty minutes, in their language, no jargon:

1. **What works.** Name two things. Every team has something to keep.
2. **The three risks**, in order, each with a consequence in their terms: "if the one person who can deploy is unavailable, releases stop".
3. **The smallest fix that removes the biggest risk**, with a time estimate.
4. **What you need from them**: a repository, an hour with the person who deploys, a staging environment that can be broken.

Then stop talking. The plan that gets agreed is the one they co-wrote, not the one you presented.

## The scope you propose

For a team at 5/20, three weeks, not three months:

- **Week 1:** one command to build, one to deploy, documented. The same artefact everywhere.
- **Week 2:** the pipeline runs those commands on main, with tests in the gate and a staging deploy.
- **Week 3:** rollback drilled, a manual path written, a README, a training hour.

That is a visible, bounded improvement that makes the next improvement possible. Proposing a platform rewrite to a team that cannot roll back today is how consultants lose the second meeting.

## What not to do

- **Do not rewrite their pipeline in week one.** You will break the thing that works and lose the room.
- **Do not add a tool before you have removed a risk.** Tool count is not maturity.
- **Do not score them in public with a number.** The four-part score is for your planning; the conversation is about consequences.
- **Do not promise zero downtime.** Promise a measured rollback, and deliver it.

## The note you leave

One page, in the repository, dated:

> Current: deploys by hand from `deploy.sh`, latest tag, no rollback procedure.
> Changed this week: `make build` and `make deploy <digest>`, staging deploy in CI, rollback drilled
> at 95 seconds. Next: pin base images, add the migration test, quarterly drill.

That page is the engagement's memory. Six months later, when someone asks what changed, it is the answer.

:::resources
WATCH | Assessing a codebase quickly | https://www.youtube.com/results?search_query=how+to+assess+a+codebase+quickly+code+review+first+day | 20 min; the first-hour method
WATCH | Release engineering fundamentals | https://www.youtube.com/results?search_query=release+engineering+fundamentals+reproducible+builds | 25 min; artefacts, versions, traceability
READ | The Twelve-Factor App | https://12factor.net/ | the vocabulary a client will use, in ten minutes
:::

:::practice "The one-hour audit"
1. Pick a public repository with a CI configuration and do the four passes. Time yourself.
2. Score it on the four areas, and write the three risks in plain language.
3. Write the three-week plan you would propose, with one deliverable per week.
:::

:::checklist
- I can read a pipeline in an hour and name its three risks.
- I ask for the last deploy and the last rollback before I propose anything.
- My plan starts with one command that reproduces their process.
- I leave a dated note in the repository.
:::
