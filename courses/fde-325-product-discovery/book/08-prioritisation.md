# Prioritisation

> Prioritisation is not a feeling about importance. It is a comparison of options under a constraint, made explicit enough that someone can disagree with the reasoning instead of the ranking.

## The constraint comes first

Most prioritisation arguments are actually capacity arguments wearing a scoring costume. Before any framework, state the constraint: three engineers for six weeks, one designer half-time, a hard customer deadline on 30 April, and a compliance requirement that cannot slip.

Given a constraint, prioritisation is a packing problem: which subset of the work fits, and what do we deliberately leave out. Given no constraint, prioritisation is a wish-ranking exercise, and every item is a Must.

Write the constraint at the top of the page. When a new request arrives, the question is not "is this important?" (always yes) but "what does it displace, and is it worth more than that?"

## RICE, and its three lies

`(Reach × Impact × Confidence) ÷ Effort`.

- **Reach**: how many users or events per period are affected. Must be a number per period, from data, not a T-shirt size.
- **Impact**: effect per person, on a fixed scale — 3 massive, 2 high, 1 medium, 0.5 low, 0.25 minimal.
- **Confidence**: percentage, reflecting evidence quality. 100% only for observed data; 80% for a strong signal; 50% for a plausible hypothesis.
- **Effort**: person-weeks, including test, review, and deployment, not just coding.

The three lies:

1. **Reach inflated.** "All 400 employees" when only 30 touch the workflow. Reach must be the people who experience the change, not the size of the company.
2. **Confidence inflated.** Calling a hunch 80% because the client said they wanted it. Confidence measures evidence, and client enthusiasm is not evidence of usage.
3. **Effort measured in best case.** The one-week estimate excludes review, tests, accessibility pass, deployment, and the two days of data migration nobody counted. Use a three-point estimate or add a stated buffer.

RICE output is a number, and its purpose is to expose the inputs. When two people disagree about a ranking, the disagreement is almost always about reach or confidence, and that argument is productive — unlike "I just think this one is more important".

## Cost of delay, and the shape of urgency

RICE ignores timing. Cost of delay asks: what does a month of *not* having this cost? Revenue, contractual penalty, risk exposure, onboarding cost, or a learning opportunity that gates other work.

Cost of delay divided by duration gives CD3 — a rough sequencing signal that favours short, high-cost work. Four shapes to recognise:

- **Expedite**: high cost now, decays. Do it immediately.
- **Standard**: constant cost per unit time. Sequence by CD3.
- **Fixed date**: cost jumps at a deadline (regulatory, seasonal, contractual). Must be complete before the date or it earns nothing.
- **Intangible**: no direct cost; the strategic bet. Fund deliberately, not by accident.

Most operational work is expedite or fixed-date, and most roadmaps are built as if everything were standard.

## MoSCoW, and why it fails

Must, Should, Could, Won't. Excellent for communicating scope in a contract; dangerous as a method, because "Must" absorbs every request and the list grows until it no longer fits.

The repair: **Must is capped by capacity.** If the Musts do not fit in the timebox, the scope is a wish. Force the arithmetic — write person-days against each Must and total them against available days. The moment the total exceeds capacity, someone has to move an item to Should, and that conversation is the actual prioritisation.

Won't is the most valuable column and the one most often deleted. "Won't, this release, because…" with a reason is a decision. Without the Won't column there is no scope, only a queue.

## Weighted decision matrix

For options that differ on several criteria, a matrix with criteria and weights **agreed before scoring**:

| Criterion | Weight | Option A | Option B |
|---|---|---|---|
| User impact | 30% | 4 | 2 |
| Revenue | 20% | 2 | 4 |
| Risk reduction | 20% | 5 | 3 |
| Effort (inverted) | 20% | 3 | 4 |
| Strategic fit | 10% | 3 | 3 |
| **Weighted** | | **3.5** | **3.1** |

The value is not the arithmetic; it is that the weights are visible and can be argued separately from the scores. Run it twice with different weights: if the ranking flips, the decision is sensitive to the weights and you have found the real disagreement.

Beware precision theatre: scores of 4 versus 5 on a subjective scale do not justify a confident decision. If two options land within 10%, the matrix has told you they are equivalent, and you should choose on risk, learning, or reversibility.

## Sequencing: what to do first

Ranking is not sequencing. Three ordering principles on top of priority:

- **Dependencies**: things that unblock other things go first, even at lower value.
- **Learning value**: an item that resolves a high-impact assumption is worth doing before a higher-value item that teaches nothing.
- **Reversibility**: cheap-to-undo work can be parallelised; hard-to-undo work waits for evidence.

A useful practical output is a two-column plan: **this slice** (what ships in the next two weeks and what it proves) and **next** (what the evidence would unlock). Anything not in those two columns is not prioritised, however high it scored.

## Saying no in a way that keeps the relationship

The FDE's specific problem is that the person asking for the item is often the person who signs the invoice. Refusing badly costs the engagement; accepting everything costs the delivery.

A workable script:

1. **Acknowledge the outcome they want**, not the feature. "You need the finance report on the 5th."
2. **State the constraint honestly.** "That is two weeks of work; we have six days before the pilot."
3. **Offer the trade.** "We can do it instead of the exception emails, or we can do a manual version this month and automate next."
4. **Record the decision.** In the decision log, with the date and who chose.

The thing that keeps relationships is not compliance; it is predictability. A client who knows what will ship on what date and why, and who is offered real trades, trusts the plan far more than one who is told yes to everything and then watches deadlines slip.

## The decision log

One table, appended to weekly, is the highest-leverage document on the engagement:

| Date | Decision | Options considered | Evidence | Decided by |
|---|---|---|---|---|

It ends the "we never agreed that" conversation, it is the raw material for the end-of-engagement report, and it is proof of engineering judgement in an interview. Write decisions when they are made, in one line, not reconstructed later.

:::practice "Prioritise five items under a real constraint"
1. Take five candidate items from your project.
2. Write the constraint: people, days, hard dates, non-negotiables.
3. Score with RICE using sourced reach and honest confidence. Note where you had to guess.
4. Compute cost of delay and classify each item's urgency shape.
5. Re-score with a weighted matrix using different weights. Where does the ranking flip?
6. Write the Won't list with reasons, and the decision log entry.
:::

:::resources
WATCH | Cost of delay and CD3 — sequencing under a constraint (search: Joshua Arnold cost of delay CD3 prioritisation) | https://www.youtube.com/results?search_query=joshua+arnold+cost+of+delay+cd3+prioritisation | classify your own backlog into the four urgency shapes
READ | the chapter once more after the video | — | find one item in your list whose reach you inflated
:::

:::checklist
- The constraint is written down before scoring, with people, days, and hard dates.
- Reach and effort are sourced numbers per period, not sizes.
- Must in MoSCoW fits within capacity, arithmetically checked.
- The Won't list exists and each entry has a reason.
- Every decision made this week is in the decision log with its evidence.
