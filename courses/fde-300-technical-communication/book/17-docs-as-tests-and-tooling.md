# Documentation as a test, and the tooling to enforce it

> The only documentation that stays true is documentation that fails loudly when it becomes false. Everything else is a promise about the future behaviour of strangers.

## Three levels of enforcement

**Level one: linting.** Link checking, spelling, anchor validation, style rules, front-matter schema. Catches the mechanical errors and costs an afternoon to set up.

**Level two: execution.** Commands in documents are run in CI against a disposable environment. Runbooks, quick starts, and tutorials are the highest value, because they are the ones that break silently.

**Level three: contract.** The document is generated from, or checked against, the thing it describes: API reference from the schema, configuration reference from the code's own metadata, deployment diagram from the infrastructure definition.

Level three is where documentation stops being able to lie. Everything below it is mitigation.

## Executing the commands

A small, high-yield harness:

```python
# tools/check_docs.py — extract fenced blocks tagged `run` and execute them
import re, subprocess, pathlib, sys

BLOCK = re.compile(r"```run\n(.*?)```", re.S)
failed = 0
for path in pathlib.Path("docs").rglob("*.md"):
    for i, block in enumerate(BLOCK.findall(path.read_text())):
        r = subprocess.run(block, shell=True, capture_output=True, text=True)
        if r.returncode != 0:
            failed += 1
            print(f"{path} block {i} failed:\n{r.stderr[:400]}")
sys.exit(1 if failed else 0)
```

Tag only the blocks that are meant to run, keep them idempotent, and point them at a throwaway database. Twenty blocks covering the quick start and the three most-used runbooks will catch most of the drift that makes documentation dangerous.

The discipline that makes this possible: write commands as they will be executed, not as illustrations. If a command cannot be executed in CI, say why in a comment next to it.

## Checking the claims that matter

Beyond commands, some claims can be checked mechanically:

- **Endpoint names and status codes** — parse the OpenAPI file and assert every documented route exists.
- **Configuration keys** — read the application's settings definition and compare with the reference table. Missing keys fail the build; documented keys that no longer exist fail too.
- **Screenshots** — regenerate from a headless browser on the documentation build, so the picture matches the current UI.
- **Dates and versions** — a check that any "as of" line is under 180 days old, or deliberately ignored with a comment.

These checks convert documentation review from "did someone read it" to "does it still parse", which is a different and much cheaper question.

## Templates as code

Templates drift when they live as prose examples. Keep them as files with placeholders and a schema:

```
templates/adr.md            context, decision, options, consequences
templates/runbook.md        seven fields plus last-executed line
templates/postmortem.md     timeline, impact, causes, actions
templates/design.md         summary, problem, goals, non-goals, alternatives, risks
```

A `make new-adr` that copies the template and pre-fills the number and date removes the only real barrier to writing one: the blank page. Teams that make the act cheap produce five times the records of teams that make it a decision.

## The documentation build

One command, run in CI and locally:

```
make docs      # build the site, check links, execute run blocks, verify schemas
```

Output that fits on a screen: a count of documents, a list of broken links, a list of failing blocks, and a summary of stale dates. If the build is slow, people stop running it locally and the checks become post-hoc. Two minutes is the budget.

## Metrics that are not vanity

Documentation metrics fail when they count pages. Four that track usefulness:

- **Search misses** — queries with no result, weekly. Each is a missing entry or a bad title.
- **Time to first task** for a new person — measured, not estimated.
- **Repeat questions** in the team channel — a rising trend means a document is missing.
- **Documents past their review date** — a queue length, not a percentage.

Search misses are the highest-value metric and almost nobody collects them, because the log is boring until you read it and discover that forty people a month searched for "reset password" and found the marketing page.

## The cost of enforcement, honestly

Every check adds friction: a red build for a documentation typo, a run block that fails because a staging password rotated. The mitigations that keep the harness alive:

- **Fail on facts, warn on style.** Broken command, failing link, missing config key: build fails. Prose style: warning at most.
- **Keep the failure message actionable**, with the file, the line, and the fix.
- **Let authors tag exceptions explicitly** (`<!-- docs:ignore -->` with a reason), so silencing is visible and reviewed rather than accidental.

A check that gets disabled within a month has negative value; it taught the team that documentation checks are noise.

## What enforcement does to culture

The second-order effect is the one that matters. When a pull request that changes a flag turns the documentation build red, the conversation about documentation moves from values to mechanics. Nobody has to be persuaded to care; the tool asks a specific question at the specific moment the answer is cheapest.

That is the whole strategy: replace exhortation with a check that fires at the right time, and keep the check fast enough to survive.

## Tools worth the setup cost

Most documentation tooling is not worth its maintenance. These are, in order of return:

**A link checker.** Ten minutes to configure, and it catches the most common rot — reorganised repositories, renamed pages, expired domains. Run it in CI and on a schedule, because links break without anyone editing the file.

**A schema generator for the API reference.** If the service already has an OpenAPI document, the reference should be built from it, with hand-written prose injected from the source. The cost is one afternoon and the return is that endpoint documentation cannot drift from behaviour.

**A settings-table generator.** Read the application's settings definition (Pydantic, Zod, `envconfig`, whatever exists) and render the reference table, including defaults and required flags. Then the reference cannot omit a key, which is the most common defect in configuration documentation.

**A template instantiation command.** `make adr`, `make runbook`, `make postmortem`. Twenty lines of shell. It removes the blank page and the numbering argument, which are the two reasons records do not get written.

**A search-miss report.** Whatever the knowledge base is, export the queries with no results once a month. This is the only tool in the list that tells you what to write rather than what is broken.

Deliberately lower on the list: style checkers with hundreds of rules (they generate noise and get muted), diagram generators that need a bespoke model, and anything that requires authors to learn a new markup language. Each can be justified, none should be adopted first.

## The failure mode of over-tooling

A documentation pipeline that takes fifteen minutes and fails for reasons unrelated to the content teaches the team to bypass it. The symptom is a `--no-verify` habit, or a disabled job, within two months.

Keep the pipeline under two minutes, keep the failure messages specific, and keep the set of blocking checks small enough that a red build always means the document is wrong. Everything else can be a weekly report nobody is paged for.

:::practice "Add one real check"
1. Pick the document most likely to be wrong in six months.
2. Give it one executable check: a run block, a schema comparison, or a link from a test.
3. Wire it into a `make docs` target and run it. Confirm it fails when you deliberately break the document.
4. Fix the failure message so it names the file, the line, and the fix.
5. Write down one thing you deliberately will not check, and why.
:::

:::resources
WATCH | Testing documentation and docs CI pipelines (search: docs as code CI link checking documentation tests) | https://www.youtube.com/results?search_query=docs+as+code+CI+link+checking+documentation+tests | list the checks you would add
READ | the chapter once more after the video | — | find the command in your docs that no longer runs
:::

:::checklist
- At least one document has an executable check wired into CI.
- Generated reference comes from the source, not from memory.
- Templates exist as files and are cheap to instantiate.
- The documentation build runs in under two minutes and fails on facts only.
- The tool list was adopted in order of return, starting with link checking and generators.
- Exceptions to checks are visible and reviewed.
