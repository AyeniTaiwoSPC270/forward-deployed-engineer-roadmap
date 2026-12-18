# 15 · Prototyping without debt

> A prototype is a question, not a product. The skill is keeping the answer and throwing away the code.

## What a prototype is for

A prototype answers a question that reading cannot: will the customer use this, does this integration work, is this interaction fast enough, does the model produce acceptable output on real documents. The answer is information, and the code is the instrument that produced it.

That framing decides everything else. If the prototype's purpose is to answer a question, then the questions to ask before starting are:

1. **What decision does this change?** "Build or not", "which design", "is the vendor's API usable".
2. **What is the cheapest instrument that answers it?** Often a script, a notebook, a single endpoint — not an app.
3. **When is it over?** A day, three days, a week. Written down.

A prototype without a question becomes a product by accident: it has no tests, no error handling, no auth, and it is now in front of a customer. This is the most common way AI-assisted teams accumulate unmaintainable systems, because generation makes the accidental product cheap to start and expensive to stop.

## The spike

A spike is the disciplined form: timeboxed, throwaway, and reported.

```
spike/cursor-pagination/
  README.md          # the question, the timebox, the answer
  prototype.py       # allowed to be ugly
  findings.md        # what we learned, what we would do in production
```

Rules that make a spike useful:

- **One branch, one directory.** Never mixed into the production tree.
- **No dependency added to the main project.** If the spike needs a library, install it in the spike's own environment.
- **The README states the question before the work starts.** Otherwise you will answer a different one.
- **The output is `findings.md`, not code.** The code is deleted; the finding is kept.

A good finding is specific: "keyset pagination over 100k rows returns a page in 12 ms at depth 99,000, versus 340 ms for OFFSET; the cursor must include the id to break ties on identical timestamps; the index on (created_at, id) is required." That paragraph is worth more than the prototype, and it is what goes into the ADR.

## Generating a prototype fast

This is where the assistant shines. You want breadth and speed, not correctness:

- "Write a single-file FastAPI app with an in-memory list of 100k orders, cursor pagination, and a `/bench?depth=99000` endpoint that times the query."
- "Write a script that calls this API for 200 documents and prints the JSON fields returned, the p95 latency, and the cost estimate."
- "Write a Streamlit page that loads this CSV and lets me filter by date and category."

None of these will survive contact with production, and none of them needs to. The verification is whether the answer to the question is believable, not whether the code is clean.

Two guardrails. First, **never point a prototype at production data**. Use a copy, redacted. Prototypes have no auth, no rate limiting, and they get shared in Slack. Second, **never let the prototype's URL reach a customer** without a clear "demo, not a product" label and an expiry date. A demo that works is a commitment.

## The dangerous middle

The expensive state is neither prototype nor product: it is the demo that someone started using. It has real users, no tests, hard-coded values, and one person who understands it. Every week it survives, it becomes harder to replace and more likely to cause an incident.

The way out is a decision, made explicitly, within a week of the first real user:

- **Promote**: rewrite it properly, with the prototype as the specification. Budget the rewrite; do not "clean it up incrementally" while users depend on it.
- **Retire**: announce an end date, offer the export, turn it off.
- **Replace**: buy or reuse something that already exists.

What you must not do is drift. Write the decision down, with a date, and put it in the ADR log. The prototype's lifespan should be a choice, not an accident.

## What to keep from a prototype

Keep four things, discard the rest:

1. **The findings**, including the numbers.
2. **The acceptance criteria** discovered while building — the edge cases the customer mentioned, the fields that were always null, the latency that was unacceptable.
3. **The test data**, if it is synthetic and useful. Real data does not leave the client's environment.
4. **The prompt or query that worked**, if it will be reused. That goes into the library (chapter 14).

Discard the implementation. A promoted prototype is a rewrite with a specification, and pretending otherwise is how a demo becomes a legacy system with no tests.

## A worked example

Question: can we extract line items from this client's PDF invoices well enough to replace manual entry?

Timebox: two days. Instrument: a script that runs 50 sample invoices (redacted copies) through a vision model, then compares extracted line items with the client's spreadsheet.

Day 1: the script. It extracts 48 of 50 documents; two scanned invoices return empty. Accuracy on line items is 91%, with errors concentrated in a discount column that the model reads as a separate line.

Day 2: try a preprocessing step (render page 1 at 200 dpi, crop the table) and a stricter schema. Accuracy rises to 97%, the two scans now parse, cost is $0.04 per invoice, p95 latency 4.1 s.

Finding: viable for clean PDFs, needs a human review queue for scans and discounts, cost is acceptable at 3,000 invoices/month ($120), and the review queue is the real cost (about 15 minutes per 100 invoices). Recommendation: build with a review UI, not full automation.

The prototype is deleted. The finding, the 50-case eval set, and the prompt are kept. That is a successful spike, and it took two days instead of a three-week build that might have been cancelled.

:::resources
WATCH | Google — Design sprint and prototyping | https://www.youtube.com/results?search_query=design+sprint+prototyping+google+ventures | 25 min; timeboxed learning
WATCH | Fireship — Build a prototype fast | https://www.youtube.com/results?search_query=fireship+prototype+app+fast | 15 min; speed over polish
READ | Martin Fowler — "SacrificialArchitecture" | https://martinfowler.com/bliki/SacrificialArchitecture.html | why throwaway code is a strategy
:::

:::practice "One-day spike"
Pick a question you can answer with a script: which of two APIs is faster, whether a model extracts a field reliably, whether a query scales. Write the question and the timebox in a README, build the smallest instrument, and finish with a one-page findings note containing at least three numbers. Delete the code.
:::

:::checklist
- The question and the timebox were written before the code.
- The prototype touches no production data.
- The finding contains numbers, not impressions.
- The code is deleted; the finding and the acceptance criteria are kept.
- Any prototype with users has a written promote/retire date.
:::
