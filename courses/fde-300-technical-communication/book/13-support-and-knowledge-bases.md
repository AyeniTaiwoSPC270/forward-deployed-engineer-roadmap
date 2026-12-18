# Support writing and knowledge bases

> Support documentation is read by someone whose day is going badly. Every sentence either shortens that or lengthens it.

## The support reply as a document

A support reply is the most-read writing most engineers produce, and it is usually written in a hurry. The shape that works:

```
Answer      first line: what to do, or what is true
Why         one or two lines of cause, only if it changes the action
Steps       numbered, if action is needed
Next        what happens now, and when they will hear
```

Example:

> This is a known issue with the 2.4.1 release: orders with a comma in the customer name fail to export. We have fixed it and will deploy on Thursday 12 March between 08:00 and 09:00. No action is needed from you; the export will work after the deploy. If you need the data before Thursday, reply and we will run it manually for you.

Four sentences, and the reader knows: what happened, whether it is their fault (it is not), what will happen, and what to do if it is urgent. That is the whole craft — including the escape hatch, which converts a frustrated ticket into a manageable one.

## Never lead with the apology

"I am so sorry for the delay in responding" as an opener pushes the answer below the fold, and the reader who is already frustrated now has to scroll. Lead with the answer; apologise in the second line if an apology is due, briefly, once.

The exception is a serious failure with real business impact, where the acknowledgement must come first. Then it is one sentence, then the facts.

## Support macros, written properly

Every support team converges on the same twenty questions. Macros exist so the answer is consistent and fast. Most are written badly:

**Bad macro:** "Hi! Thanks for reaching out. Unfortunately we are unable to process your request at this time. Please try again later. Kind regards, the team."

**Good macro:** "Your export is queued behind a backlog that clears in about 20 minutes; no action needed. If it has not appeared by 15:30, reply here and we will check it manually."

Rules for macros:

- **Answer first, no greeting paragraph.** The greeting costs the reader time and adds nothing.
- **One macro per situation**, not one macro with variable slots for five situations.
- **Include the escalation line**, always, with a concrete trigger.
- **Date every macro** in a comment. A macro that says "known issue in 2.4.1" is dangerous two releases later.

## The knowledge base entry

An entry is written for someone with a problem, arriving from a search. Its structure mirrors the runbook but for a non-engineer:

```
Title        the problem in the customer's words
Symptom      what they see, exactly
Cause        one paragraph, plain language
Fix          numbered steps, with expected results
If that fails what to do next, and how to reach a human
Related      links to adjacent issues
```

The title is the highest-leverage decision. Customers search for their symptom, not your terminology: "export shows blank page" beats "Export module: known limitations". Write titles from three real search phrasings you have seen in tickets.

## Self-service that actually deflects

Self-service fails for four reasons, all fixable:

1. **Findability.** The entry exists but search returns the marketing page. Fix by using the words customers use, in the title and the first sentence.
2. **Completeness.** The entry explains the cause and stops before the fix. Always finish with steps.
3. **Staleness.** The fix refers to a button that was renamed two releases ago. Date every entry and review the top twenty each quarter.
4. **Trust.** One wrong answer teaches customers to skip the knowledge base and open a ticket. Correcting an entry within a day of discovering it is worth more than adding ten new ones.

Measure deflection honestly: the fraction of tickets whose resolution was a link to an article, and the repeat-contact rate for those tickets. If people open a second ticket after reading the article, the article did not work.

## Writing to an angry customer

The structure, in order:

1. **Acknowledge the specific impact**, not the feeling: "your Monday exports have failed three weeks running, which means your finance team has been re-keying data — that is not acceptable."
2. **State the cause** without blaming them or a colleague.
3. **State the fix and the date.**
4. **State the prevention**: what stops it recurring.
5. **Offer the immediate workaround.**

What to leave out: "we take this very seriously", "your feedback is important", and any sentence whose function is to manage the reader's emotions rather than their problem. Angry customers are usually reading for evidence that you understand the impact; specificity is the evidence.

## Internal support: the same discipline

The engineering team's own support requests — "how do I get a staging database", "why did my deploy fail" — deserve the same treatment, because the volume is higher and the interruptions cost more.

Two mechanisms: a searchable internal knowledge base with the same title discipline, and a rule that a question asked twice becomes a document. The second rule is the one that keeps the base growing, and it costs one line in a team agreement.

## Automation and the human escape hatch

Chatbots and auto-responses are acceptable when they either solve the problem or route it quickly. They are corrosive when they loop. The rule: **two failed attempts, then a human**, stated in the response so the customer knows the loop has an exit.

Any automated answer must be honest about being automated. A bot impersonating a person, discovered, costs more trust than the wait it saved.

## The feedback loop into the product

Support writing is a research instrument. The top ten ticket titles, grouped, are a prioritisation list written by customers. Feed them into the discovery process: the ticket that says "I cannot find where to change my billing address" is a usability finding with a date and a name attached.

The habit that makes this work: monthly, read the raw tickets rather than the summaries, and count the recurring phrases. Two hours a month, and it outperforms most surveys.

:::practice "Write the support set"
1. Take the three most common questions about a system you know.
2. Write a knowledge base entry for each: symptom title, cause, numbered fix, escalation line.
3. Write two macros in the answer-first format, with an escalation trigger.
4. Write a reply to an angry customer whose export failed three weeks running.
5. Check every entry against a real reader's vocabulary, and delete every sentence that manages feelings instead of problems.
:::

:::resources
WATCH | Writing support content and knowledge base articles that deflect tickets (search: knowledge base article writing support documentation) | https://www.youtube.com/results?search_query=knowledge+base+article+writing+support+documentation+best+practices | rewrite one article while watching
READ | the chapter once more after the video | — | list the three questions your users ask most
:::

:::checklist
- Support replies answer in the first line and offer an escape hatch.
- Macros are answer-first, single-situation, dated, and include escalation.
- Knowledge base titles use the customer's words, not internal names.
- Every entry ends with steps and a route to a human.
- Ticket titles are read monthly as a prioritisation input.
