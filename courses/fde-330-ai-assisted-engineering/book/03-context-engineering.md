# 3 · Context engineering

> The model can only be as right as the window is relevant. Context is a budget, not a dump.

## Attention is finite

A language model does not read your prompt the way you read a page. Every token competes for attention with every other token, and material that is irrelevant does not sit quietly in a corner — it changes what the model considers likely. This is why adding files can make answers worse: a repository full of `try/except` blocks teaches the model that `try/except` is the house style, even when your module deliberately has none.

There are three practical effects to design around.

**Dilution.** Ten files where two matter reduces the weight of the two. The signature you needed it to copy is now one paragraph among four thousand.

**Distraction by pattern.** If the window contains a pattern, the model will tend to reproduce it. Include an old module with a deprecated helper and the new code will call the deprecated helper.

**Silent truncation.** Long prompts get cut, or the model effectively ignores the middle. The instruction that mattered — "never log the token" — was on line 3 of 900.

The countermeasure is not a better model. It is selection: put the smallest set of material that determines the answer into the window, and put the decisive instruction where it will be read.

## What belongs in the window

For a coding task, the useful set is almost always:

1. The **interface** you must satisfy, copied exactly.
2. One **exemplar** of the pattern to follow.
3. The **schema or types** the code touches, trimmed to the relevant tables or classes.
4. The **failing test** or the error output, verbatim.
5. The **constraints** that are not inferable.
6. The **definition of done**.

That is often under 1,000 tokens. Notice what is not there: the whole repository, the README, the changelog, the 40 other tests, the config, and the three files you "might need". If the model needs them, it will say so or produce code that fails against them — and failing is cheap when the test is local.

Order matters. Put the task and the constraints first, the reference material second, and the definition of done last, so the last thing read is the check. Long windows degrade in the middle; do not bury the requirement there.

## Instruction files

A repository-level instruction file (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`) is context you do not have to repeat. It should be short enough that a human reads it in two minutes, and concrete enough to change behaviour.

What earns a line:

- The commands: how to install, run, test, lint. Exact, copy-pasteable.
- The layout: where routes, models, tests and migrations live.
- The conventions that differ from the default: error types, response envelope, async style, naming.
- The prohibitions: no new dependencies, no `SELECT *`, no secrets in logs, do not edit generated files.
- One pointer to an exemplar file per layer.

What does not: philosophy, mission statements, a list of every library, or a 300-line style guide the linter already enforces. If a rule is enforced by tooling, delete it from the file; the file is for what the tooling cannot see.

A good instruction file is under a page and reviewed like code, because it silently shapes every generation in the repository. When someone adds "prefer functional style" and the codebase is object-oriented, the file is now actively harming output — and nobody will notice for a month.

## Retrieval: grep first

For code, lexical search beats embeddings almost every time. You know the symbol name, the table name, the error string. `rg "def list_users"` returns three lines and the file; a vector search returns "conceptually similar" code that may be from another service.

The workflow that works:

1. Search for the symbol, the route, the table, the error.
2. Open the file, read it, decide what matters.
3. Paste only the relevant slice into the window, with the path as a heading.

For documentation and tickets, retrieval is useful, but it must be verified. A retrieved page may be the old version of the API, the vendor's marketing page, or an issue from 2019. The model cannot tell which, and it will confidently use the wrong one. Cite the source in the prompt and check the version.

For a large codebase, build a small "map" file — one line per module, what it owns — and include it instead of the tree. The map is cheap and tells the model where to ask you to look.

## The context contract

Treat the window like a function signature: if a piece of information changes the answer, it must be present; if it does not, it must be absent. In practice:

| Information | In the window? |
|---|---|
| The interface to implement | Always, verbatim |
| The failing test output | Always, verbatim |
| The schema for the tables touched | Yes, trimmed |
| The exemplar file | One, not five |
| The full repository | Never |
| Secrets, tokens, customer rows | Never |
| The deprecated module | Only if the task is to migrate away from it |

Write this table into your team's instruction file. It prevents the two opposite failures: the 40,000-token dump that produces generic code, and the three-line prompt that produces invented APIs.

## Tokens, cost and latency

Context is also money and time. Every token in the window is charged on input and slows the first response. On a hosted model, the difference between a 2,000-token prompt and a 40,000-token prompt is roughly the difference between a tenth of a cent and two cents — trivial per call, decisive at 100,000 calls a month in a product.

In a product feature, context design becomes architecture: what you retrieve, how much you keep, what you cache. A support assistant that sends eight retrieved chunks of 500 tokens is a different cost profile from one that sends the whole knowledge base. Chapter 6 treats this as an eval dimension; here the point is simpler: the smallest sufficient window is also the fastest and cheapest.

## A worked packing exercise

You must fix a bug in `invoices.py`. Which of these do you include?

- `invoices.py`, 600 lines, the function is at line 410.
- `tests/test_invoices.py`, 200 lines.
- The traceback, 12 lines.
- `models.py`, 300 lines, defines `Invoice` and `LineItem`.
- `pdf/render.py`, 900 lines, not in the traceback.

The answer: the traceback, the 60 lines around the failing function, the dataclass definitions for `Invoice` and `LineItem`, and the two tests that cover the function. Roughly 250 lines, maybe 3,000 tokens. `pdf/render.py` is irrelevant until the traceback mentions it.

If the first attempt fails, you now have new information — a new traceback or a failing assertion — and you add the file *that the failure names*. This iterative narrowing is faster and more accurate than front-loading everything, and it mirrors how you would debug with a colleague: start with the error, open the file it points at.

## What bad context looks like

Three real patterns, all common:

**The dump.** "Here is my entire project, fix the bug." The model picks the most statistically salient problem, which is rarely yours, and you spend longer reading its answer than you would have spent finding the bug.

**The stale paste.** A snippet copied from an old branch, missing the field that was added last month. The generated code compiles against a schema that no longer exists.

**The leak.** A prompt containing a real customer email, an API key, or a production connection string. This is a security incident, not a productivity tip — chapter 7 covers the response.

Context engineering is the discipline of choosing, trimming, ordering and citing. It is the highest-leverage skill in this course after verification, and it is entirely learnable: the feedback is immediate, because a better window produces code that nearly passes, and a worse one produces code that fails at the first call.

:::resources
WATCH | Anthropic — Context engineering for agents | https://www.youtube.com/results?search_query=anthropic+context+engineering+for+agents | 30 min; why the window is a budget
WATCH | Hamel Husain — How to build a code RAG that works | https://www.youtube.com/results?search_query=hamel+husain+code+rag | 40 min; retrieval over code, and its limits
READ | Anthropic — Context windows | https://docs.anthropic.com/en/docs/build-with-claude/context-windows | the mechanics of truncation
:::

:::practice "Shrink a prompt"
Take a prompt you have used that included a whole file. Cut it to the interface, the failing test, the two types, and the constraints. Run both on the same task. Record tokens, time, and whether the code passed. The smaller prompt usually wins on all three; where it loses, the missing piece tells you what belonged in the window.
:::

:::checklist
- I include the interface and the failing test verbatim.
- I include one exemplar, not five.
- I never paste secrets, tokens or customer data.
- I put the definition of done last.
- My instruction file is under a page and true.
:::
