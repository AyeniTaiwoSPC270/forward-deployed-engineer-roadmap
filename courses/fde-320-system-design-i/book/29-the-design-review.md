# The design review

> A review is not a presentation. It is a structured attempt to find the failure before production finds it, and it works best when the reviewer knows what to ask.

## Who is in the room

- **The author**: answers, does not defend.
- **A reviewer** with no stake, who asks the awkward questions.
- **An operator** who will run it at 3 a.m.
- **The client's owner** for decisions that are theirs: cost, risk, scope.

Four people is enough. A review with twelve is a status meeting.

## What to bring

- One page of requirements with numbers (Chapter 2).
- The architecture summary and the decision log.
- The capacity page.
- The failure matrix.
- The cost estimate.
- A list of open questions you want answered.

If the author cannot produce these, the review is premature. Say so kindly and reschedule.

## The question sequence

**Problem and scope**
- What problem, in one sentence?
- What is out of scope, and who agreed?
- What is the deadline, and what happens if it slips?

**Requirements**
- What are the latency and availability targets, with sources?
- What scale now, and at the horizon?
- Which requirement is the immovable constraint?

**The five decisions**
- What is the unit of work?
- Who is the source of truth for each fact?
- What consistency does each read need?
- What happens when each dependency is slow or dead?
- Which dimension grows, and what breaks first?

**Numbers**
- Show the QPS, storage, and working-set arithmetic.
- What is the p95 and p99 at peak, and where was that measured?
- What is the load test result, and the knee?

**Failure**
- Walk me through a database failover.
- Walk me through a vendor outage during peak.
- What is the retry chain, and does it multiply?
- Which queue can grow unbounded?

**Data**
- What is the hottest query, and which index serves it?
- What is the migration plan, and can it roll back?
- How do you know the data is correct? Show the reconciliation.

**Operations**
- What alerts fire first in each failure?
- What does the runbook say to do first?
- Who rotates the keys, and when were they last rotated?

**Cost**
- What is the monthly cost, and the largest line?
- What is the cost at 10×?
- What is the first cost risk?

**The decision**
- What would make you change this design?
- What are you uncertain about?
- What did you decide not to build, and why?

## Red flags in an answer

- "It will scale" with no numbers.
- "We will monitor it" with no alert or metric named.
- "The vendor guarantees it" with no fallback.
- "It never happens" about a failure that happens.
- "We will fix it later" with no date or ticket.
- A diagram with no data flow arrows, or with arrows in both directions and no explanation.

## The anti-pattern list

- **Distributed monolith**: services that must deploy together.
- **Chatty services**: a page with 40 calls.
- **Shared database between services**: coupling disguised as integration.
- **No idempotency on writes**: duplicates at the first retry.
- **Unbounded queues and lists**: memory and latency cliffs.
- **Caching without invalidation**: permanently stale data.
- **A queue as a database**: unbounded history, no queries.
- **Timestamps without zones**: reconciliation pain forever.
- **One giant transaction**: locks and timeouts.
- **No decision records**: the same argument every quarter.

Name them when you see them; the name makes the conversation shorter.

## How to disagree

- Attack the assumption, not the author.
- Ask for the number behind the claim.
- Offer the cheaper test.
- Accept a recorded risk with an owner and a date.
- If you still disagree, write your dissent into the record and move on.

A review that ends without a decision is a workshop. Sometimes that is correct; usually it is avoidance.

## The outcome

Every review ends with one of:

- **Accepted**: proceed, with the noted risks.
- **Accepted with conditions**: proceed after fixing two specific things.
- **Rejected**: the design needs rework, with the reason written.
- **Deferred**: more evidence needed, with the experiment named.

Write it down, link the record, and send it within a day. A verbal outcome is forgotten.

## Reviewing your own design

- Wait a day, then read it as a stranger.
- Ask the question sequence out loud.
- Find the three weakest answers and fix them before anyone else sees them.
- Ask a colleague for fifteen minutes with the red-flag list.

The self-review catches more than most external ones, because you know where you guessed.

:::practice "Run and be run"
1. Prepare the six documents and one open question.
2. Have someone run the question sequence on your design for 45 minutes.
3. Write the outcome in one of the four forms.
4. Fix the two weakest answers.
5. Record the review in the decision log.
:::

:::resources
WATCH | Running a design review — questions that find failures (search: system design review questions checklist architecture) | https://www.youtube.com/results?search_query=system+design+review+questions+checklist+architecture | learn the sequence
READ | the red-flag list once more after the video | — | find one in your design
:::

:::checklist
- The six documents are ready before the review starts.
- The question sequence is used, in order, covering numbers, failure, data, ops, and cost.
- Every answer has a number, a mechanism, or a recorded risk.
- The outcome is written in one of four forms and sent within a day.
- Weak answers are fixed and the review is recorded in the decision log.
