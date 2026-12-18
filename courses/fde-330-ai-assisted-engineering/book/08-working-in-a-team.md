# 8 · Working in a team

> One person with an assistant is faster. A team with no norms is slower than it was before, and nobody can say why.

## The coordination problem

When everyone generates code, four things change at once:

- **Volume rises**, so review queues grow and reviews get shallower.
- **Style diverges**, because each person's prompt produces a different dialect of the same codebase.
- **Knowledge thins**, because the person who merged the code may not be the person who understands it.
- **Provenance disappears**, because nobody records what was generated and what was written.

None of these is solved by a policy document. They are solved by a small number of enforceable norms, written down where the tool reads them.

## The instruction file is a team artefact

`AGENTS.md` (or the equivalent your tools read) is the shared context. Treat it as code: owned, reviewed, versioned.

Its job is to encode the decisions the team has already made, so each generation starts from them:

- Commands: install, test, lint, run. Exact.
- Layout: where each kind of file lives.
- Conventions: error types, response shape, naming, async.
- Prohibitions: dependencies, patterns, files not to touch.
- Exemplars: one file per layer to imitate.
- Data rules: what may never be sent to a model.

Keep it under a page. A 600-line instruction file is not read by humans and dilutes the model's attention; both failures are fatal. When a rule becomes enforceable by tooling, delete it from the file.

Review changes to the instruction file like an API change, because that is what it is: it silently alters every future output in the repository.

## Review policy

The team needs an explicit answer to "how much generated code can one person merge?" A workable policy:

- **Small diffs only.** One behaviour, one file, one test.
- **Author explains.** The PR description states the task, the model, what was changed after generation, and what was verified.
- **Tests are reviewed harder than code.** A weak test is a permanent false signal.
- **No unexplained lines.** If the author cannot explain a line, it does not merge.
- **Security-sensitive paths get a second reviewer**, generated or not.

This is not bureaucracy; it is the minimum that keeps review meaningful when volume triples. The alternative — reviewing everything at the same depth as before — is arithmetically impossible, and pretending otherwise produces rubber stamps.

## Metrics that do not lie

The tempting metric is lines of code or PRs merged. Both rise when generation rises and say nothing about value. Use these instead:

| Metric | What it tells you | Bad sign |
|---|---|---|
| **Change failure rate** | % of merges that cause an incident or rollback | Rising while volume rises |
| **Review latency** | Time from PR to first substantive review | Rising: the queue is saturating |
| **Diff size** | Median lines per PR | Growing: scope is drifting |
| **Escaped defects** | Bugs found after merge, per 100 changes | Rising: verification is thin |
| **Rework rate** | % of changes reverted or heavily rewritten within 2 weeks | High: generation without fit |
| **Time to first deploy** | From branch to production | Rising: process is the bottleneck |

Measure before and after, on the same team, for at least a month. "We feel faster" is not data, and the honest answer is often that individual throughput rose while team throughput stayed flat because review became the constraint.

## The junior problem

This is the most important and least discussed consequence. A junior who generates code they cannot explain is not learning; they are accumulating a debt of understanding that comes due in an interview or an incident.

Three practices protect against it:

**Explain before merge.** The author writes two sentences per non-obvious hunk. If they cannot, they do not understand it, and understanding is the deliverable.

**Do it by hand first.** For a new concept, the first implementation is typed without a model: a loop, a query, a test. The second can be generated. This is slower for a week and faster for a year.

**Review other people's generated code.** Reading a diff and deciding whether it is correct is the skill; producing one is the cheaper half.

A team that hires juniors and hands them a model without these practices is not training engineers. It is training reviewers who cannot build — and the market for that is small.

## Pairing with the assistant, in a team

Useful patterns that survive contact with real work:

**The navigator.** One person drives the prompt and the other reviews the output live. The reviewer catches invented APIs while the driver is still typing, and both learn the patterns.

**The test-first handoff.** One person writes the failing test; the other generates the implementation against it. The interface becomes the contract between two people, not just between a person and a model.

**The red-team pass.** Before merging anything security-sensitive, a second person tries to break it with adversarial inputs, including prompt injections in fixtures.

**The weekly diff review.** Once a week, read one generated change as a group, slowly. Fifteen minutes. It calibrates everyone's sense of what "good" looks like and surfaces drift early.

## Documentation and provenance

Record, per significant change: the intent, the tool and model version, the prompt if it is reusable, and the verification. This is not for blame; it is for the future engineer — often you — who needs to know why the code is shaped this way.

Keep a `prompts/` directory for the prompts that are reused: the migration prompt, the test-generation prompt, the release-notes prompt. Review them like scripts, because they are: they produce artefacts that enter the codebase.

## Norms for a client engagement

When you are the FDE inside a customer's team, the norms are negotiated, not imposed:

- Which assistant, and is it approved by their security team?
- What data may be sent, and where is the boundary documented?
- Who reviews generated changes, and does their policy require disclosure?
- What is the audit trail, and who owns it?

Get these in writing in the first week. The technical work is easier than the conversation about a transcript that should not have been pasted, and the conversation is much easier before it happens.

## What good looks like

A team that has this right looks unremarkable from the outside. Diffs are small. Reviews are quick and specific. Tests fail when behaviour changes. Incidents are rare and short. New people can read the instruction file and the last twenty PRs and understand how the codebase works.

The assistant is invisible in that picture, which is the point. It is a tool that made the team's existing discipline cheaper to maintain, not a substitute for the discipline. Teams that get this backwards become very fast at producing code nobody understands, and then very slow at everything else.

:::resources
WATCH | Gergely Orosz — AI and software engineering careers | https://www.youtube.com/results?search_query=gergely+orosz+ai+software+engineering+careers | 40 min; the labour-market view
WATCH | LeadDev — Code review at scale | https://www.youtube.com/results?search_query=leaddev+code+review+at+scale | 30 min; review as the bottleneck
READ | Google — "How to do a code review" | https://google.github.io/eng-practices/review/reviewer/ | the standard, briefly
:::

:::practice "Write the norms"
For a team of four using one assistant, write a one-page policy: instruction file contents (bullet outline), review rules, data rules, metrics, and what a junior may and may not generate in their first month. Then have someone else try to violate it using only the document — every ambiguity they find is a missing rule.
:::

:::checklist
- The instruction file is under a page, owned, and reviewed.
- Diffs are small and the author explains them.
- Tests are reviewed harder than code.
- Metrics include change failure rate and review latency, not lines.
- Juniors type the first implementation of a new concept.
- Client data rules are in writing before the first prompt.
:::
