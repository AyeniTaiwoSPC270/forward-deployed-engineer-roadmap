# The conversation is the technical skill

> You will be judged on what you build, but what you build is decided in conversation. Most engineering failures that reach a customer were decided wrongly in a meeting nobody recorded.

This chapter is the one most programming courses skip, and it is the reason the FDE role pays
what it does. It is also the cheapest skill to practise: you do not need a computer.

## The five questions

Ask these in order, and write the answers in the customer's words rather than yours.

**1. "Walk me through yesterday, from when you started work."**
Not "what do you need?" — that invites a feature list. A walkthrough gives you the workflow,
including the workarounds. The workarounds are where the pain is: the copy-paste, the second
spreadsheet, the WhatsApp message to check a number.

**2. "Which part of that takes the longest?"**
People are bad at estimating software value and good at estimating their own time. If the
answer is "the export takes forty minutes", you have a number, and numbers become a business
case.

**3. "What happens if that number is wrong?"**
This question calibrates risk. Wrong marketing copy is embarrassing; wrong dosage is a
lawsuit; wrong stock count is money walking out of a door. The answer determines how much
testing, logging and approval the thing needs — which is the difference between a week and a
quarter.

**4. "Who else touches this, and what do they need to see?"**
Workflows cross people. The dispatch manager needs the totals; the accountant needs the
reconciliation; the driver needs the address. Systems that serve one persona break at the
first handover.

**5. "How will we know this worked?"**
Ask for a number and a date. "Faster" is not a measure. "Nineteen minutes a day becomes two,
by the end of the month" is. If the customer cannot name a measure, propose one and get it
agreed in writing.

:::box plain "What to do with the answers"
Write them into a one-page brief, in this shape:

- **The situation** in three sentences, in their words
- **The measure** we are trying to move, with the current number
- **What we will do first**, and what we are deliberately not doing
- **What could go wrong**, and what we do about the top two
- **Who decides**, and by when

Send it the same day and ask one question: "what did I get wrong?" The corrections are worth
more than the original document, because they are where the customer tells you what they
actually care about.
:::

## Listening techniques that work over a screen share

**Ask them to drive.** "Share your screen and do it while narrating." People's hands reveal
what their descriptions hide: the tab they always open first, the column they always sort, the
spreadsheet they keep on the desktop because the system is slow.

**Stay quiet for five seconds.** After they finish an answer, count to five silently. The
sentence that follows the pause is usually the real one — the constraint, the fear, the
politics.

**Repeat back the number.** "So that's about forty minutes, twice a week, for three people."
Saying it back lets them correct you, and it makes the number real for both of you.

**Ask about the last time it went wrong.** "When did this last cause a problem?" produces a
concrete story with names and consequences. Hypotheticals produce politeness.

**Write down the exact words.** If they say "the system eats my orders", use that phrase in the
brief. It sounds like their problem, which is how you get adoption.

## What not to do

| Temptation | Why it fails |
|---|---|
| Explaining your architecture in the first meeting | They cannot evaluate it and will nod politely |
| Promising a date before knowing the data | Data is always worse than described; the date is the first thing you break |
| Building on the call | You will build the wrong thing faster |
| Asking "do you want a dashboard?" | You will get an answer about dashboards, not about the problem |
| Letting them describe the solution | A customer-specified solution removes your ability to choose a better one |
| Not writing anything down | Memory rewrites the meeting in your favour, which is not helpful |

## The difficult conversations

Three conversations you will have in your first year, and the sentence that helps.

**"Can you also just..."** — the scope creep request, always small, always mid-project.
*"We can. It's about two days. Do you want it instead of the reconciliation report, or after
it?"* Never say no without giving them the trade. Never say yes without naming the cost.

**"It's not working."** — usually true, often not the thing they say it is.
*"Show me what you did just before it happened."* Reproduce before you explain.

**"We need it by Friday."** — sometimes true, usually a proxy for anxiety.
*"What happens Friday if it isn't there?"* The answer tells you whether Friday is a real
deadline or a feeling. If it is real, cut scope, never quality.

## Practice, this week, without a customer

You do not need permission to practise this.

1. Pick a small business you can reach: a relative's shop, a friend's studio, the barber, the
   church's admin office.
2. Ask questions 1 to 5. Take notes. Do not offer to build anything.
3. Write the one-page brief and send it. Ask "what did I get wrong?"
4. Bring it to FDE-325, where you will turn it into a scoped proposal.

This is a fifteen-minute conversation that will teach you more about the job than a week of
tutorials, and it is the first entry in the story bank you will use in interviews.

:::pullquote The customer is not the enemy of good engineering. The customer is the only source of the problem worth solving.
:::

:::resources
WATCH | The Mom Test, in 20 minutes (Rob Fitzpatrick) | https://www.youtube.com/results?search_query=the+mom+test+rob+fitzpatrick+talk | 20 min; the three rules are the whole chapter
WATCH | How to run a discovery call | https://www.youtube.com/results?search_query=discovery+call+software+consulting | 15 min; watch for the questions, not the sales technique
READ | Basecamp, "Shape Up" — the shaping chapter | https://basecamp.com/shapeup | How to scope before you build
READ | Patrick McKenzie, "Don't call yourself a programmer" | https://www.kalzumeus.com/2011/10/28/dont-call-yourself-a-programmer/ | Old and still correct about what businesses pay for
:::
