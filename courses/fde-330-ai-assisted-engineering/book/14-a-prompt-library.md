# 14 · A prompt library

> A prompt that worked once is an anecdote. A prompt that works every time, for everyone on the team, is a tool. The difference is a file, a version and a test.

## Why keep prompts at all

Most prompts should not be kept. A one-off "explain this function" does not need a home. But some prompts are used weekly, by several people, and their output enters the codebase: the migration prompt, the test-generation prompt, the review prompt, the release-note prompt, the incident-summary prompt.

Those are scripts. They deserve the treatment you give scripts: a name, a version, a place in the repository, a review when they change, and a way to tell whether a change made them better or worse.

## What a prompt file contains

A useful prompt file has five parts, and the first is the one everyone forgets:

```
# prompts/test-from-spec.md
version: 4
model: <pinned model and version>
owner: @team/backend
used-by: lab generation, PR test scaffolding

## Task
Given a function signature, its docstring and one usage example, write
pytest tests that pin the contract. Do not test private helpers.

## Inputs
- function source (required)
- docstring (required)
- one call site (optional)

## Rules
- One behaviour per test, named after the behaviour.
- No sleeps, no network, no real clock.
- Assert values, not just "no exception".
- If the contract is ambiguous, list the ambiguities instead of guessing.

## Output
A single fenced Python block, then a list of ambiguities.

## Changelog
v4 2027-11-20 — forbid network; require ambiguity list
v3 2027-10-02 — one behaviour per test
```

The changelog is not decoration. It is how you answer "why did the tests get worse in October?" and how you avoid re-litigating a decision someone made deliberately.

## Versioning and evaluation

A prompt change is a code change: it alters behaviour for every future use. So it needs the same gate. If the prompt is used for something with an eval (chapter 6), the eval runs on the prompt change. If it is used for code generation, the gate is a small set of representative tasks with known-good outputs, reviewed by a human.

The cheap version, which is much better than nothing: keep ten example inputs with the outputs you accepted last time. When the prompt changes, run the ten, diff the outputs, and read the diff. This catches the common regression — the prompt got better at the case someone was fixing and worse at everything else.

Pin the model in the file. A prompt is a pair with a model; changing either changes the output. When the provider updates the model, you re-run the ten and record the date.

## Sharing without leaking

A team prompt library lives in the repository, which means it is visible to everyone with access — usually fine, occasionally not. Check before committing:

- No customer names, ids, or data in the examples.
- No internal URLs, hostnames, or bucket names.
- No credentials, even expired ones.
- No text under NDA (a client's policy document makes a tempting example).

Use synthetic examples in the file, and keep the real ones in a private eval set. The prompt is shareable; the data is not.

## The four prompts worth having first

**1. Test-from-spec.** Signature plus docstring to tests. The highest-value prompt in the library, because tests are the verification that makes everything else safe.

**2. Explain-this-diff.** A diff to a plain-language summary with a list of risky changes. Use it as a first pass before your own review, never as a replacement.

**3. Migration.** "Here is the old schema, the new schema, and the backfill rule; write the migration and the rollback." Always reviewed by a human, always run against a copy first.

**4. Incident summary.** Timeline and logs to a blameless summary with a timeline table and three contributing factors. Saves an hour after a long night; still edited by the incident owner.

Notice that all four produce artefacts a human then verifies. None of them is "decide for me".

## Anti-patterns

**The mega-prompt.** One 800-line prompt that "does everything". It is unmaintainable, its failures are unattributable, and nobody can tell which line caused the regression.

**The personal prompt.** Screenshots pasted into a chat, living only in one person's history. When they leave, the capability leaves.

**The prompt without an example.** Abstractions produce abstractions. One worked input/output pair beats a paragraph of instructions.

**The prompt that hides the model.** No version, no date, no owner. Six months later nobody knows why the output changed.

## Measuring a prompt library

Three numbers, once a quarter:

- **Adoption**: how many of the team's changes used a library prompt? (Low adoption means the prompts are not better than ad hoc work.)
- **Rework**: what fraction of outputs were substantially edited before merge? (High rework means the prompt is not doing its job.)
- **Regression**: how many prompt changes were reverted after review? (Rising means the evaluation is too weak.)

These are the same metrics as code, applied to a different artefact, which is the point: a prompt that shapes production code is production code.

## A worked example

A team's test-generation prompt produced tests that passed but rarely failed. They added three rules — one behaviour per test, assert a value, no network — plus two examples of good and bad tests. Rework fell from 60% to 25%, and mutation testing found that the new tests killed twice as many mutants.

The change was made in a PR, reviewed by two people, with the two examples attached and the ten-case comparison in the description. That is what "treating prompts as code" means in practice, and it takes about an hour.

:::resources
WATCH | DAIR.AI — Prompt engineering for developers | https://www.youtube.com/results?search_query=dair+ai+prompt+engineering+for+developers | 60 min; templates and patterns
WATCH | OpenAI — Prompt versioning and evaluation | https://www.youtube.com/results?search_query=prompt+versioning+evaluation+llm | 20 min; prompts as artefacts
READ | Prompt Engineering Guide | https://www.promptingguide.ai/ | the reference you will skim for years
:::

:::practice "Write one prompt file"
Take the prompt you use most often for code. Write it as a file with the five parts, a version, an owner, a changelog, and two example inputs with accepted outputs. Then change one rule and run the two examples. Did the output improve, regress, or stay the same? Record the answer in the changelog.
:::

:::checklist
- The prompt has a name, version, owner and changelog.
- The model is pinned.
- Examples are synthetic and contain no client data.
- A change runs the example set before merge.
- I measure rework, not just usage.
:::
