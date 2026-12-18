# Saying no, and negotiating scope

> The most valuable engineering skill that is not engineering: turning "can you also..." into a decision with a date, without damaging the relationship.

## Why engineers say yes to everything

Three reasons, all understandable and all expensive.

**Optimism.** "It's just a small change." It rarely is, because a change is small only if you count the typing, not the testing, review, deploy, documentation and support.

**Conflict aversion.** Saying no feels like refusing to help, and the person asking is often senior, or the customer, or friendly. So the no becomes a silent yes that arrives late and half-done.

**No shared language for trade-offs.** If the only options in the room are "yes" and "no", and no feels rude, yes wins. The fix is to add a third option: "yes, and here is what moves".

## The shape of a good no

A useful refusal has four parts, and none of them is the word "no".

1. **Acknowledge the goal.** "You want the finance team to stop exporting to Excel." The request is a proposed solution; the goal is what matters.
2. **State the constraint, with evidence.** "That change touches the billing path, which needs a migration and a change window; the next available window is the 18th."
3. **Offer options with costs.** "We can do the full version by the 25th, or a read-only export by the 12th. Which is more useful?"
4. **Make the trade explicit.** "If it must be the 12th and the full version, something else moves. The candidates are the SSO work or the mobile layout."

That is not a refusal. It is a decision handed back to the person who owns the priority, with the information they need. Most of the time they choose, and they choose well, because they know things you do not.

## The three currencies

Every scope conversation trades in one of three things. Naming which one you are spending makes the conversation honest.

**Time.** "Yes, and it lands three weeks later." Valid when the date is soft.

**Scope.** "Yes to the core, not to the integrations this quarter." Valid when the date is fixed and the value is in the core.

**Quality.** "Yes, with a manual step instead of an automated one, and a ticket to automate it later." Valid only when the manual step is safe and someone owns the follow-up. Never trade quality silently on anything touching money, security or data integrity.

The fourth currency — working evenings — is not a currency. It is a cost paid by a person, and it does not appear in any plan. Refuse to trade in it, politely, and offer one of the three.

## Distinguishing a request from a requirement

Many "requirements" are hypotheses about a solution. Five questions separate them, and they take two minutes.

**What happens if we do not build this?** If the answer is "nothing immediate", it is not urgent, whatever the tone.

**Who is the user, and what do they do today?** If nobody can name a user, the request is a preference.

**What is the smallest version that proves the value?** Often a spreadsheet, a script, or a manual run. Build that first.

**How will we know it worked?** If there is no measure, there is no definition of done, and the work will expand until the budget runs out.

**Is this ours to build?** Sometimes the answer is a vendor, a platform team, or the customer's own IT. Saying so is help, not deflection.

A request that survives these five is worth planning. A request that does not is a conversation about the goal, which is usually more productive than building the thing.

## Scope creep inside the work

The dangerous creep is not the big new feature; it is the series of small generosities while you are already in the file.

```text
While I'm here: rename the field, add validation, handle the edge case,
refactor the helper, update the docs, fix the flaky test.
```

Each is defensible. Together they double the diff, delay the review, and make the rollback ambiguous. The discipline is a **parking lot**: a list in the pull request description titled "out of scope, noticed while working", with one line each. The work is not lost; it is scheduled. And the reviewer can see that you noticed and chose.

For a customer-facing engagement, the same list goes into the weekly update. It demonstrates diligence and it creates the opportunity for them to say "actually, that one matters more than what we asked for".

## Renegotiating a date you have already given

The moment you know a date is at risk, say so. The conversation gets harder every day you wait, because the other person is making plans on a false premise.

A structure that works:

> "The date we agreed was the 21st. The data migration turned out to have three source formats instead of one, which we found on Tuesday. The work is now 4–5 days more, so the 21st is not achievable. I can either deliver the reporting without the historical backfill on the 21st, or the full version on the 28th. Which do you want?"

Four properties: the original commitment is restated, the new information is named, the new estimate is a range, and the choice is real. What is missing — deliberately — is an apology for a discovery you could not have made earlier, and any promise that it will not happen again.

## When the answer must be no

Sometimes none of the options work: the request is unsafe, or outside the contract, or technically impossible in the environment. Then say no clearly, once, with the reason, and offer the nearest safe alternative.

"The data cannot leave the customer's network, so we cannot use the hosted service. We can run the open-source version inside their VPC, which needs two weeks of platform work. Do you want me to scope that?"

A clear no with a path is more useful than a vague maybe that consumes three meetings and ends in the same place.

## The relationship

Scope negotiation is not combat. The person asking usually has a real problem and a boss. Your job is to be the person who makes their decision easy and their expectation accurate.

That means: never surprise them, never blame them for asking, and never agree to something you know will fail. The engineer who says "that will take three weeks and here is why" is trusted more than the one who says yes to everything and delivers half. Reliability is a reputation made of accurate commitments, and accurate commitments require the ability to say what you cannot do.

:::practice "Negotiate three requests"
1. Take a real request you said yes to recently. Write the four-part response you should have given.
2. For one current piece of work, list the three currencies and which one you are spending.
3. Run the five questions on a request in your backlog. Decide: build, defer, or decline.
4. Add a parking lot to your next pull request. Put three out-of-scope observations in it.
5. Write the renegotiation message for a date you know is at risk. Send it today.
6. Practise a clear no with an alternative, out loud, in under thirty seconds.
:::

:::resources
WATCH | Saying no, and negotiating scope — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+saying+no+negotiating+scope | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I answer requests with options and costs, not with a bare yes or no.
- I trade time, scope or quality explicitly, never evenings.
- I renegotiate the day the range changes, with the new information named.
:::
