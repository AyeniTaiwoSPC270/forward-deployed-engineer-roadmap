# 13 · Writing with a model

> Generated documentation is cheap and mostly true, which makes it more dangerous than generated code. Code fails loudly; a wrong README fails quietly, for months.

## The documents a client actually reads

An engagement produces four kinds of writing, and each has a different reader:

| Document | Reader | Test of quality |
|---|---|---|
| README | the next engineer | can they run it in ten minutes? |
| ADR (decision record) | the client's architect, in a year | can they see why, and what was rejected? |
| Runbook | whoever is on call at 3 a.m. | can they restore service without thinking? |
| Handover note | the person replacing you | can they continue without a call? |

All four are structured, repetitive and partly derivable from the code and commit history — which makes them ideal candidates for generation, and ideal candidates for a specific kind of failure: fluent, plausible, untested prose.

## Where generated docs fail

**They describe intent, not behaviour.** "The service retries failed requests with exponential backoff" — the code retries three times with a fixed 1 second delay. The sentence is what someone meant to build.

**They document the happy path only.** No mention of the `--force` flag's destructive behaviour, the required environment variable, or the migration that must run first. The omissions are exactly the parts that cause incidents.

**They are written at the wrong altitude.** A README that explains what HTTP is, or a runbook that assumes the reader knows the incident history. The model has no idea who is reading.

**They go stale silently.** Generated once, never regenerated, drifting from the code with every commit. A README that is 80% right is worse than no README, because it is trusted.

**They flatter.** "This robust, scalable architecture…" Nobody needs the adjective. The reader needs the command.

## The only reliable method

**Generate from artefacts, not from imagination.** Feed the model the actual files, the actual commands, the actual output. "Here is `docker-compose.yml`, `Makefile`, and the output of `make help`. Write the README's setup section using only these." Now the prose is constrained by evidence.

**Run every command.** A README is a testable artefact: copy each command into a fresh shell and run it. If it fails, the README is wrong. This takes ten minutes and catches most of the defects.

**Have someone follow it.** The real test of a README is a person who has never seen the project. Their questions are the missing sections.

**Keep it next to the thing it describes.** A `README.md` in the module, not a wiki. A runbook in the repository, versioned with the code it operates.

## The ADR

The architecture decision record is the highest-value document in an FDE engagement, and the one most often skipped. One page:

```
# ADR-007: Cursor pagination for the users API

Status: accepted
Date: 2027-11-14
Context: 100k users, inserts during paging, clients already paginate.
Decision: keyset pagination on (created_at, id), opaque base64 cursor.
Alternatives: OFFSET (rejected: duplicates under inserts, slow at depth);
  page-number API (rejected: same, plus unstable counts).
Consequences: cursors are opaque; clients must not construct them;
  index on (created_at, id) required; total count no longer available.
```

The model can draft this from the diff and the conversation, and it will do a good job of the alternatives section if you tell it what you rejected. What it cannot do is know what you rejected. That is your contribution, and it is the reason the document exists.

Write the ADR before the code, not after. The act of writing "alternatives considered" is what turns a preference into a decision, and it is much easier to change your mind on paper than in a migration.

## Runbooks

A runbook is instructions for a stressed person at 3 a.m. Rules:

- Start with the symptom, in the words the alert uses.
- Give the diagnostic command, then the decision tree.
- Every command is copy-pasteable and has an expected output.
- Say what not to do, and why.
- End with escalation: who, how, what to send.

Generated runbooks are usually too abstract — "check the logs" instead of `kubectl logs -n prod deploy/api --tail=100 | rg "ERROR"`. You fix this by testing them: run the runbook during a game day, with someone who did not write it, and record where they got stuck.

## Commit messages and PR descriptions

Small writing, high leverage. A generated commit message that says "update files" is worse than none, because it occupies the space where the reason should be. The rule: the subject says what changed, the body says why, and the why is something only you know.

A useful pattern is to write the why first, in your own words, then ask the model to compress it. You keep the judgement; it does the editing.

## Handover

The last document of an engagement, and the one clients judge you by. It contains:

- What was built, and what was deliberately not built.
- How to run, test, deploy, and roll back.
- The three things most likely to break, and what to do.
- Known limitations, in plain language.
- Where the decisions are recorded (the ADR index).
- Who to call, for how long.

Generate the skeleton from the repository, then fill the judgement by hand. A handover written by a model that never saw the client will read well and omit the one thing that matters: the thing you would tell your replacement in the lift.

## Documentation as evidence

In this programme, the public artefact is 10% of the mark and the code review 10%, and both are judged partly on the writing around the code. That is not academic fussiness. An FDE is paid to make a system legible to people who were not there when it was built. The README, the ADR and the runbook are how that happens, and they are the difference between a contractor and a vendor.

:::resources
WATCH | Google — Technical writing for engineers | https://www.youtube.com/results?search_query=google+technical+writing+for+engineers | 45 min; structure and audience
WATCH | Ady Stokes — Writing a good README | https://www.youtube.com/results?search_query=how+to+write+a+good+readme+developer | 15 min; the checklist
READ | Michael Nygard — "Documenting architecture decisions" | https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions | the ADR, from the source
:::

:::practice "Test a README"
Take any repository you have not used. Follow its README exactly, in a fresh environment, timing yourself and noting every point where you had to guess. Rewrite the section that cost you the most time. Then have the model regenerate it from the actual files and compare — the differences are the model's guesses versus your evidence.
:::

:::checklist
- Every command in the README was run in a fresh shell.
- The ADR names the alternative that was rejected.
- The runbook starts from the alert's words and ends with escalation.
- Commit messages say why, not just what.
- The handover lists what was not built.
:::
