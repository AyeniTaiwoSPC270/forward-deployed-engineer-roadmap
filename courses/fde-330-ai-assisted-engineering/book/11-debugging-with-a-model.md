# 11 · Debugging with a model

> The model is a good rubber duck and a bad detective. It will reason fluently about evidence you have not gathered, and fluently is the problem.

## Why debugging is different

Writing code and finding a bug are different tasks with different failure modes. When you generate code, you can verify it immediately: run it, test it. When you debug, the answer is a hypothesis, and the cost of a wrong hypothesis is another hour.

A model asked "why is this failing?" will produce a confident causal story from whatever you pasted. If you paste the wrong 40 lines, the story will be about those 40 lines. It has no ability to know that the real cause is a race in a different service, a stale cache, or a migration that ran twice.

So the model's role in debugging is narrow and useful: it helps you **generate hypotheses and read unfamiliar code**, and it is unreliable at **diagnosis** until you have evidence.

## The twenty-minute rule

Before you ask anything:

1. **Read the error.** The whole message, including the part you skipped. Most bugs are described accurately and read carelessly.
2. **Reproduce it.** A bug you cannot reproduce is a bug you cannot verify a fix for. Write the smallest command that fails.
3. **Check the obvious.** Wrong branch, stale dependency, environment variable missing, migration not applied, the test hitting a different database.
4. **Add one observation.** A print, a log line, a breakpoint. Not ten — one, at the boundary you suspect.

Twenty minutes of this will resolve a surprising fraction of bugs, and it produces something far more valuable than a prompt: evidence. A question with evidence is a different question.

> "Here is the traceback, the input that reproduces it, and the two lines I printed showing `total` is 0 before the discount is applied."

versus

> "My code doesn't work, can you fix it?"

The first gets an answer in one turn. The second gets a plausible rewrite of code that was never the problem.

## Use it to read, not to guess

The best debugging use of a model is comprehension of unfamiliar territory: a stack trace through a framework, a library's error message, a regex, a query plan, an unfamiliar language's idiom.

Paste the code and ask **what it does**, not **what is wrong**. "Explain this function line by line, including what happens when `items` is empty" produces understanding you can check against the source. "Fix this" produces a diff you cannot evaluate.

For a traceback, the useful question is: "Here is the traceback and the function at the top frame. Which line in the library would raise this, and what are the possible values that reach it?" You are using the model as a well-read colleague who has seen this framework's errors before. That is a real advantage and it is verifiable: open the library source and check.

## Bisect, don't brainstorm

When a regression appears and you do not know where, the model will happily list twenty possible causes. That list is noise. Use `git bisect` instead: it turns "which of these twenty" into a binary search with evidence at each step.

The workflow:

1. Write a script that exits non-zero when the bug is present.
2. `git bisect start`, mark good and bad commits.
3. Let it run; each step is a fact.
4. At the first bad commit, read the diff — that is where the cause lives.

The model can help write the check script and explain the offending commit. It cannot replace the search, and asking it to guess the commit from a description is how you spend two hours on the wrong file.

## The five questions that work

When you do ask, ask in a shape that produces checkable answers:

**1. "What are the possible values of X at this point?"** Forces enumeration of states rather than a story.

**2. "What would have to be true for this line to raise?"** Converts a symptom into a precondition you can test.

**3. "Which of these three hypotheses is most consistent with this evidence, and what would distinguish them?"** The distinguishing test is the useful output, not the ranking.

**4. "What am I not seeing in this traceback?"** Occasionally surfaces the frame you skipped.

**5. "Write the smallest failing test for this behaviour."** Turns a vague bug into a specification, which is the actual fix for most "it doesn't work" reports.

Notice that four of the five produce an experiment, not an answer. That is the correct ratio.

## A worked session

Symptom: an endpoint returns 500 for one customer, 200 for everyone else.

Bad prompt: "Why does my endpoint return 500?" → "Check your database connection, your error handling, and your environment variables." Useless, and it took four seconds to be useless.

Good sequence:

- Reproduce: `curl` with the customer's id returns 500. The traceback ends in `decimal.InvalidOperation`.
- Observation: the customer's `balance` field is `"1,234.50"` with a comma; everyone else has `"1234.50"`.
- Prompt: "Here is the traceback and the value. `Decimal(value)` raises on a thousands separator. Where in this codebase should normalisation happen, and what are the two risks of doing it at the API boundary?" → a discussion of locale and of writing normalised data.
- Fix: normalise on ingest, add a migration for the one bad row, add a test with a comma. The model proposed the regex; you checked it against `1.234,50` (European format) and rejected it in favour of a strict parser that raises on ambiguity.

The model contributed a regex and a framing. The debugging was the observation, and the observation came from printing the value.

## When the model is actively harmful

Three situations:

**Production incidents.** Time pressure plus a confident wrong hypothesis is how you restart the wrong service. Follow the runbook, gather evidence, and use the model afterwards to write the postmortem.

**Security bugs.** "Why is this authorisation check failing?" can lead to removing the check. Any suggested fix that weakens a control needs a second pair of human eyes, always.

**Flaky tests.** The model will suggest `sleep`, retries, or loosening the assertion. All three hide the bug. The correct fix is determinism: freeze the clock, seed the randomness, isolate the state.

## The habit

Debug with evidence, ask for hypotheses, verify every claim against the source, and keep a note of what the actual cause was. Over three years those notes become the most valuable debugging tool you own: a personal record of how systems fail, written by you, in your own words, with the evidence attached.

:::resources
WATCH | mCoding — Debugging Python with pdb | https://www.youtube.com/results?search_query=mcoding+python+debugger+pdb | 25 min; the tool that beats guessing
WATCH | Julia Evans — How to debug anything | https://www.youtube.com/results?search_query=julia+evans+how+to+debug | 30 min; a systematic method
READ | Julia Evans — "The pocket guide to debugging" | https://jvns.ca/blog/2022/12/07/tips-for-debugging/ | short, practical, memorable
:::

:::practice "Twenty minutes first"
Take a bug you have open. Spend twenty minutes with no model: read the error, reproduce, add one observation. Write down what you learned. Only then ask for a hypothesis, and require the answer to include an experiment. Compare the two halves of the session.
:::

:::checklist
- I reproduced the bug before asking.
- I pasted evidence, not a description.
- I asked for hypotheses and experiments, not fixes.
- I verified every claim against the source.
- I never weakened a check to make a symptom disappear.
:::
