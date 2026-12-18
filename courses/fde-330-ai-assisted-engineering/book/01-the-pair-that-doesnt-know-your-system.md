# 1 · The pair that doesn't know your system

> Every model has read every public repository and none of yours. That sentence contains the whole skill: it knows the shape of code, and nothing about the constraints that make your code correct.

## A very well-read stranger

Imagine a contractor who has read every programming book, every open-source repository, every Stack Overflow answer and every postmortem that was ever published. They arrive on Monday, brilliant and fast, and they have never seen your product, your customers, your database schema, your deploy process, or the three invariants your team agreed on in 2023 after an incident.

That is the model you are pairing with. It can write a binary search from memory and cannot know that your `orders` table stores money in cents, that your API returns `202` for a queued job, or that a customer's contract forbids sending data to a third party. It will produce a plausible function and a confident explanation, and the plausibility is the danger: the confidence is a property of the writing, not of the correctness.

The useful mental model has two axes. The first is **task shape**: is this a pattern that exists a million times in public code, or a decision specific to your system? The second is **verification cost**: can you tell in seconds whether the answer is right, or does it take a day of testing? A model is strongest in the top-left corner — common pattern, cheap check — and weakest in the bottom-right — system-specific, expensive to verify.

| | Cheap to check | Expensive to check |
|---|---|---|
| **Common pattern** | Write a CSV parser, a retry decorator, a SQL join. Strong. | "Design our multi-tenant permissions model." Weak, but cheap to reject. |
| **System-specific** | Rename a field across 40 files. Strong if it can see the files. | "Why is checkout slow on Tuesdays?" Dangerous: plausible story, no evidence. |

The rule that follows: **spend the model where the check is cheap, and spend your own attention where the check is expensive.** A generated parser with 30 tests is a bargain. A generated architecture document is a liability dressed as an asset.

## What it cannot know

Five categories of knowledge are missing, always, no matter how good the prompt is.

**Your invariants.** "Refunds never exceed the captured amount." "A user can belong to many organisations but has exactly one active session." These are not in the code comments unless someone wrote them, and they are rarely in the public corpus.

**Your data.** Column meanings, nullable fields that are never null in practice, the customer whose name contains a null byte, the timezone bug in 2019. The model sees a schema; it does not see the 4 million rows that violate your assumptions.

**Your constraints.** The client will not approve a new dependency. The deploy runs on a 512 MB container. The team writes Python 3.11 without `match` statements because of a lint rule. None of this is inferable.

**Your history.** The reason the retry logic is hand-rolled, the incident that banned `SELECT *`, the vendor that broke webhooks twice. The model has no memory of your postmortems.

**Your judgement.** Which trade-off is acceptable here, now, for this customer. It can enumerate options; it cannot own the consequence.

A generated answer that ignores any of these is not wrong in the abstract. It is wrong *here*, which is worse, because it looks right.

## The five failure modes

In three years of practice these are the failures you will see most often.

**1. The invented API.** `client.fetch_all_pages()` does not exist; the real method is `client.paginate()`. The code reads perfectly, the tests fail at the call, and a beginner concludes they are bad at programming. They are not: the model confabulated a plausible interface because interfaces are highly regular and it optimises for regularity.

**2. The plausible algorithm.** A "debounce" that drops the last call, a rate limiter that leaks a token per error, a cache that never evicts. The shape is right and the edge is wrong. This is why edge-case tests matter more than happy-path tests.

**3. The unrequested refactor.** You asked for a null check; you got a new abstraction, a base class, a settings module, and 300 changed lines. Each individual change is defensible; together they are a review you did not budget for.

**4. The silent catch.** `except Exception: return None`. It makes the symptom disappear and the cause invisible. Models produce this because it is common in public code and it makes examples "work".

**5. The test that asserts nothing.** `assert result is not None`. It passes, it is green, and it proves nothing. Generated tests are often shaped like tests and empty of meaning.

Each failure has a matching defence, and the defences are the rest of this book: specify the interface (chapter 2), control the context (3), verify before trusting (4), review the diff (5), measure with evals (6), secure the boundary (7).

## A worked contrast

Two requests, same model, same day.

> "Write a function that validates an email address."

You get a 40-line regex, a `EmailValidator` class, and a note that "full RFC 5322 compliance is complex". It is untestable in the sense that matters: you cannot enumerate the addresses your customers will type, and the regex will disagree with your mail provider at the edges.

> "Write `normalise_email(value: str) -> str`. Strip whitespace, lowercase the domain only, reject values without exactly one `@`, reject empty local part, preserve dots and plus tags in the local part. Raise `ValueError` with the reason. Do not validate deliverability. Here are three examples: `' A@B.COM '` → `'A@b.com'`, `'a@@b'` → raises, `'a+b@c'` → `'a+b@c'`."

You get twelve lines you can read in a minute and eleven test cases that are obvious. The second request is not longer because it is more polite. It is longer because it moved the decisions — which the model cannot make — into the specification, where you make them.

This is the entire craft in miniature: the model supplies the typing, you supply the judgement, and the interface plus tests are where the two meet.

## Why this matters for an FDE

A forward deployed engineer works inside a customer's system, under a contract, with data that is not yours. The cost of a plausible-but-wrong answer is not a red test; it is a support ticket, a security review, or a clause in an agreement. You will be judged on whether the thing works in their environment, not on how quickly code appeared.

That is why this course treats the assistant as a **junior with perfect recall and no context**: fast, useful, confidently wrong at the boundaries, and entirely dependent on you for the definition of done. Treat it as a senior and it will hurt you. Treat it as a junior and it will make you faster than you have ever been.

:::resources
WATCH | Andrej Karpathy — Intro to Large Language Models | https://www.youtube.com/results?search_query=andrej+karpathy+intro+to+large+language+models | 60 min; what the model actually is, and why confidence is not knowledge
WATCH | freeCodeCamp — Prompt Engineering for Developers | https://www.youtube.com/results?search_query=freecodecamp+prompt+engineering+for+developers | 90 min; the mechanics you will use daily
READ | Simon Willison — "Prompt injection" tag | https://simonwillison.net/tags/prompt-injection/ | the failure mode you will meet in chapter 7
:::

:::practice "Audit your own assumptions"
1. Write down three invariants of a system you have used (a banking app, a booking site, your school portal). None of them are in the public code. That is the gap.
2. Take a function you wrote last month. Write the five-part specification for it as if handing it to a stranger. Notice which parts you had never articulated.
3. Find one place in your own code where a silent `except` hides a failure. Decide what should happen instead.
:::

:::checklist
- I know what the model cannot know about my system.
- I can name the five failure modes without looking.
- I choose tasks by verification cost, not by how impressive the output looks.
:::
