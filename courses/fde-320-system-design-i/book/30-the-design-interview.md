# The 45-minute design interview

> A design interview is a review under time pressure with a stranger. The structure is the same as a real review; the discipline is saying the important things early.

## What is being assessed

Not a perfect diagram. The assessors look for:

- Clarifying requirements before designing.
- Numbers, even rough ones.
- A clear data model and source of truth.
- Explicit trade-offs.
- Failure behaviour.
- Communication: signposting, checking understanding, admitting uncertainty.

A candidate who says "I would need to know the read/write ratio" scores higher than one who draws boxes immediately.

## The five-minute opening

1. Restate the problem in one sentence.
2. Ask three questions: scale, latency, consistency.
3. State the assumptions you will proceed with.
4. Sketch the scope: what is in and what is out.

```text
"I will design a URL shortener. Before I do: what is the read/write ratio,
what latency do we need on redirect, and do we need analytics?
Assuming 100:1 reads, 50 ms p95 redirects, and basic click counts..."
```

That opening structure is half the score.

## The next ten minutes: the model

- Entities and their relationships.
- The access patterns: the five queries that matter.
- The storage choice, with a reason.
- The API, briefly: create, redirect, stats.

Say the numbers: "At 500 redirects/s, with a 1 KB row and 5 years of retention, that is about 8 TB; I would shard by short code."

## The next fifteen: the core design

- The write path: generate a code, store the mapping, handle collisions.
- The read path: cache in front, database behind, 301 or 302 and why.
- The cache: key by code, TTL, and invalidation on change.
- The shard key: hash of the code, with a note on hot links.

Draw it once, with arrows showing data flow, then talk.

## The next ten: failure and scale

- What happens when the cache is cold or down? Fall back to the database with a rate limit.
- What about a hot link at 50,000 rps? Cache, and possibly a dedicated path.
- What if the database primary fails? Replica promotion, brief write unavailability.
- How do you count clicks without slowing the redirect? Queue the event asynchronously.

Each answer names the mechanism and the cost.

## The last five: trade-offs and questions

- "The main trade-off is cache staleness versus database load; I chose a 60-second TTL because a deleted link returning for a minute is acceptable."
- "If you needed exact click counts in real time, I would change the write path to synchronous, at the cost of latency."
- Ask one question back: "Is there a requirement I have not covered?"

Ending with a trade-off and a question signals seniority.

## What good looks like

- Requirements clarified, assumptions stated.
- Numbers for scale and storage.
- A data model that serves the queries.
- A read path that handles the common case cheaply.
- Failure behaviour for each dependency.
- Trade-offs named, and one alternative offered.
- Time managed: core design done by minute 30.

## What fails

- Drawing boxes without requirements.
- No numbers at all.
- A design that ignores the read/write ratio.
- Caching mentioned but not invalidated.
- No answer to "what if it is down?".
- Over-engineering for a scale nobody asked for.
- Silence while thinking; narrate instead.
- Running out of time before the core design.

## The habits to practise

- Timebox out loud: "I will spend five minutes on requirements."
- State assumptions rather than asking endless questions.
- Draw one diagram, then refine it rather than replacing it.
- When stuck, say what you know and what you would look up.
- Check in: "Does that match what you had in mind?"

## Practising alone

- Take one prompt per day: a rate limiter, a chat app, a news feed, a ticket system, a file store.
- Use a 45-minute timer and a blank page.
- Write the five decisions, the numbers, and the failure behaviour.
- Compare with a reference design afterwards, and note what you missed.
- Keep a list of the questions you did not ask; that list is your improvement plan.

## The prompts worth knowing

- URL shortener (hashing, cache, analytics).
- News feed (fan-out, ranking, cursors).
- Chat (websockets, ordering, presence, delivery).
- Rate limiter (token bucket, distributed state, clocks).
- Ticket booking (inventory, locks, idempotency).
- File storage (metadata, signed URLs, deduplication).
- Search autocomplete (trie, cache, ranking).
- Payment ledger (idempotency, double-entry, reconciliation).

Each maps onto the chapters of this book, and each has the same shape: requirements, model, core path, failure, trade-offs.

## The honest close

If you do not know something, say so and say how you would find out:

"I have not run a sharded Postgres at this size; I would start with a single primary plus replicas, measure, and shard by tenant only if the write path saturates."

That sentence scores higher than a confident wrong answer, and it is what a real review sounds like.

:::practice "Run three interviews"
1. Pick one prompt and run a timed 45 minutes, out loud.
2. Write the five-minute opening verbatim and use it next time.
3. Score yourself against the "what good looks like" list.
4. Note the questions you did not ask.
5. Repeat with a different prompt, and compare.
:::

:::resources
WATCH | The system design interview — structure and trade-offs (search: system design interview structure 45 minutes tradeoffs) | https://www.youtube.com/results?search_query=system+design+interview+structure+45+minutes+tradeoffs | write the opening script
READ | one reference design, then redo yours | — | list three differences
:::

:::checklist
- The five-minute opening clarifies, assumes, and scopes.
- Numbers appear in the first fifteen minutes.
- The core design is finished by minute thirty.
- Failure behaviour is answered for each dependency.
- The close names a trade-off and asks one question.
