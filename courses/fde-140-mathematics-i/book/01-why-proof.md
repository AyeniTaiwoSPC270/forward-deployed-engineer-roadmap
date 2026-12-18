# Why proof, and what this course is not

> The most expensive bug I have seen in production was not a null pointer. It was the word "or" in a permissions rule, read two ways by two teams for eleven months.

Mathematics has a reputation as the subject with no application, taught by people who already know the answer. That reputation is wrong in one specific way that matters to you: maths is the discipline of writing down what you mean precisely enough that someone else can check it. Every specification you will write as a forward deployed engineer is a small mathematical document, and most of the ones that fail, fail for mathematical reasons — a quantifier in the wrong place, a set operation confused with another, a claim about cost that nobody checked.

This course is the subset of discrete mathematics you will use in the next three years. It is not calculus, it is not a proofs course for its own sake, and it contains no theorem you will not meet again inside a program.

## Three failures, one subject

**The permissions bug.** A customer's rule says: "Managers can approve invoices under $10,000 or flagged as urgent." The implementation becomes `amount < 10000 or flagged` evaluated for everyone, so a junior clerk can approve any urgent invoice regardless of value. The English is ambiguous — does "managers can" scope over both clauses? — and the code resolved the ambiguity silently. A set written out formally has no such gap: `approvers(invoice) = Managers ∩ (Under10k ∪ Urgent)` says that the approver must be a manager *and* the invoice must satisfy one of the two conditions. One line, two parentheses, no eleven months.

**The slow report.** A support engineer says the nightly reconciliation "gets slower every month". Is the data growing, or is the code quadratic, or is the database missing an index? Three different curves, three different fixes. Without the vocabulary of growth rates you cannot tell them apart from a screenshot of a timer, and the usual outcome is a month of micro-optimisation on the wrong line.

**The disappearing customer.** An engineer writes `if customer_id in customer_ids` where `customer_ids` is a list of 200,000 ids, inside a loop over 200,000 orders. That is forty billion comparisons; it takes the service down at peak. The fix is one line, and the reason it is one line is that "membership in a hash set is constant time on average" is a theorem about a data structure, not a matter of taste.

None of these requires calculus. All three require the habit of stating things exactly, and then checking them.

## What "proof" means here

A proof is an argument that a claim is true for **every** case in its scope, built from steps each of which can be checked. That is all. It is the same standard as a good code review comment: not "this works, I ran it", but "this works because of this invariant, and here is why the invariant survives each iteration".

The contrast is with testing, which shows that a claim holds for the cases you tried. Testing is how you find out *that* something is wrong; proof is how you know it is right. You need both, and you already test. This book adds the second half.

:::box "A claim you can check by running is not a proof"
`f(n) = n² + n + 41` is prime for every n from 0 to 39. That is forty confirmations in a row — more evidence than most code gets. At n = 40 it equals 1681 = 41². The counterexample was one step past where the person stopped looking.
:::

The practical payoff is not that you will write theorems. It is that you will stop accepting "it worked on my machine" as an argument, from others or from yourself.

## The four things you will actually do

By the end of this book you can do four things that show up weekly in client work:

1. **Write a specification as a set or a logical formula**, so that "all active users in the EU, excluding trials" has exactly one meaning. (Chapters 2 and 3.)
2. **Prove a loop or a recursive function correct** by finding its invariant, which is also the fastest way to find the off-by-one. (Chapter 4.)
3. **Predict a cost** before running the code, using recurrences and asymptotics, and say what happens when the data grows tenfold. (Chapters 10 and 12.)
4. **Know when to stop.** Some problems are believed to have no fast algorithm; recognising one saves you a week of trying. (Chapter 13.)

The two chapters that feel least connected to code — relations and counting — are the ones that come back most often in data work. Equivalence relations are how you de-duplicate; partial orders are how you sequence migrations; the pigeonhole principle is why your 300 test accounts cannot cover 500 combinations.

## How to work through it

This book is deliberately thin on exercises that ask you to compute, and heavy on exercises that ask you to *check a claim about a program*. Every chapter ends with a practice; do them on paper first, then in Python. The labs turn two of them into tools with tests, because a proof checker you wrote yourself is the only one you will trust.

:::practice "Before chapter 2"
1. Find one sentence in a specification you have written or read — a ticket, a README, a client email — that could be read two ways. Write both readings.
2. The claim "caching makes this endpoint faster" — write down what "faster" would have to mean for the claim to be testable, and one case where it would be false.
3. `f(n) = n² + n + 41`: verify the claim for n = 0, 1, 2 and 40 in Python. Then find the smallest n for which `n² + n + 41` is composite, and notice how far past 39 it is or is not.
:::

The rest of this book is one long answer to a single question: what would you have to know to be sure?

:::resources
WATCH | Why proof, and what this course is not — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+proof+course | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
