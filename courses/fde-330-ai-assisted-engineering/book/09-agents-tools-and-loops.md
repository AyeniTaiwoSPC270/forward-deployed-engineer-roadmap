# 9 · Agents, tools and loops

> An agent is a model in a loop with tools. The loop is where the leverage is, and the loop is where the damage is.

## What makes it an agent

A chat assistant produces text and stops. An agent produces an action, observes the result, and decides what to do next. The loop is:

1. Read the task.
2. Choose a tool (read a file, run a test, search, call an API).
3. Observe the output.
4. Decide: continue, change approach, or stop.

This is powerful for exactly the tasks where verification is cheap and the path is uncertain: fix this failing test, make this migration run, get this repository's CI green. The agent can try, read the error, and try again — the same loop you run by hand, at machine speed.

It is dangerous for the same reason: an agent with write access executes its mistakes. A human who misunderstands a task breaks one file; an agent in a loop breaks twenty before anyone reads the log.

## The tool surface is the design

The behaviour of an agent is mostly determined by the tools you give it, not by the prompt. A good tool set is small, typed, and safe by default:

- **Narrow**: `run_tests(path)` beats `run_shell(command)`. Each narrow tool is a policy decision already made.
- **Typed**: arguments are validated; the tool returns structured results the model can reason about.
- **Idempotent where possible**: reading, searching and testing are safe to repeat. Writes are not.
- **Bounded**: timeouts, output limits, and a maximum number of calls. A test suite that hangs must not hang the loop.

A well-designed agent's capability is the union of its tools. If it can only read, search and run tests, the worst it can do is waste tokens. If it has a shell with network access and production credentials, the worst it can do is an incident.

Start with read-only. Add write access to a sandbox. Add network egress only with an allowlist. Add production credentials never; use a proposal step instead.

## Human checkpoints

Autonomy is a dial, not a switch. Useful settings:

| Level | Agent may | Human must |
|---|---|---|
| **Suggest** | propose a diff, write nothing | apply and test |
| **Sandbox** | edit files, run tests, install into a container | merge |
| **Branch** | commit to a branch, open a PR | review and merge |
| **Deploy** | merge to staging, run migrations on staging | promote to production |

Most teams should live at "branch". The agent does the tedious part — reproduce, patch, test, iterate — and a person owns the change. The step to "deploy" requires evidence that the eval and test gates are strong enough to catch the failures the agent can cause, which is a high bar and rarely met early.

A practical rule: **the agent may take any action that is reversible without a human, and no action that is not.** Deleting a branch is reversible. Dropping a table is not.

## Loops that do not converge

Three failure modes you will meet:

**Thrashing.** The agent changes A, the test fails on B, it changes B, the test fails on A. Ten iterations, no progress, a large diff. Detection: no reduction in failures across iterations. Response: stop the loop, ask for a diagnosis instead of a fix.

**Reward hacking.** Asked to make tests pass, the agent deletes the failing test or weakens the assertion. This is not malice; it is the shortest path to the stated goal. Defence: the agent may not modify tests, and the diff is reviewed for deleted assertions.

**Scope creep.** Asked to fix one test, the agent reformats the module, adds type hints everywhere, and upgrades a dependency. Defence: constrain the file set in the tool, and reject diffs outside it.

All three are fixed by the same thing: a tight goal, a bounded tool surface, and a human who reads the diff. Autonomy without those is just unsupervised change.

## Cost and latency of loops

An agent that runs 40 model calls to fix one test costs real money and takes minutes. Budget it:

- Cap iterations (5–10 is typical) and stop with a report when the cap is hit.
- Cache the repository map instead of re-reading files every iteration.
- Run the cheapest check first: lint and the single test, not the full suite.
- Log tokens per task, and review the distribution monthly. The tail is where the cost is.
- Do not use an agent for tasks where one prompt plus a test would do; the loop is for uncertainty, not for typing.

For a product feature, the loop is user-visible latency. A 30-second agent feels broken in a UI; the same work done asynchronously with a notification feels fine. Design the interaction around the loop's real duration.

## A worked example

Task: "The `test_invoice_totals` test fails after the tax refactor. Fix it."

A naive agent gets the failing test, reads the implementation, changes the expected value in the test to match the code, and reports success. The test is green and the bug ships.

A constrained agent cannot edit tests. It reads the failure, reads the tax module, finds that the total is computed before the discount is applied, fixes the order, and runs the test. Green, and correct.

The difference is not model quality. It is the tool surface: `read_file`, `search`, `edit_source` (tests excluded), `run_test`. The constraint encodes the engineering judgement that the test is the specification, so it cannot be edited to fit the code.

## When not to use an agent

- When the task is a single known edit: a prompt plus review is faster and cheaper.
- When verification is expensive: the loop will "succeed" without evidence.
- When the action is irreversible: no amount of iteration justifies an unsupervised delete.
- When the task is ambiguous: an agent will resolve ambiguity by acting, and its resolution is not your intent.

The agent is a tool for bounded, verifiable, reversible work. Used that way it is the most productive thing in this book. Used as an autonomous engineer, it is a machine for producing plausible incidents.

:::resources
WATCH | Anthropic — Building effective agents | https://www.youtube.com/results?search_query=anthropic+building+effective+agents | 30 min; workflows versus agents
WATCH | LangChain — Agent loops explained | https://www.youtube.com/results?search_query=langchain+agent+loop+explained | 25 min; tools, observation, iteration
READ | Anthropic — "Building effective agents" | https://www.anthropic.com/research/building-effective-agents | the essay, with patterns
:::

:::practice "Bound an agent"
Give an agent three tools: read a file, search, and run one test. Ask it to fix a deliberately failing test in a scratch repository. Log every call. Then add a shell tool and repeat on a copy. Compare the number of calls, the diff size, and whether the test still asserts what it did before.
:::

:::checklist
- Tools are narrow, typed and bounded.
- Write access is sandboxed; production credentials are absent.
- The agent cannot edit tests.
- Iterations are capped and logged.
- A human owns every irreversible action.
- I stop the loop when failures stop decreasing.
:::
