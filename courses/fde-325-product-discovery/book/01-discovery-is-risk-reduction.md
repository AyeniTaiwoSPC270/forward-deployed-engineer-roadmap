# Discovery is risk reduction

> Discovery is not the phase before the building. It is the practice of buying down the risk of building the wrong thing in the cheapest possible order — and it never stops, because the customer's world keeps moving while you build.

## The thing you are actually being paid to avoid

A client engages you because something is broken, slow, expensive, or embarrassing. They usually arrive with a solution already chosen: an AI assistant, a mobile app, a dashboard, a migration. The solution is a hypothesis about the problem, formed by someone who does not write code, inside an organisation that has never had to describe its own workflow precisely.

The expensive failure in forward deployed work is not a bug. It is a well-built system that solves the wrong problem, or solves it for the wrong person, or solves it in a way the organisation cannot operate after you leave. Those failures cost three to six months and a relationship. Discovery is the only instrument that catches them early.

So the first reframe: **discovery is risk reduction, not information gathering.** A meeting where you learn interesting facts and change no decision is not discovery; it is a tour. Every discovery activity should be traceable to a decision that would change if the evidence came back the other way. If you cannot name that decision, skip the activity.

## The four risks, and the one everyone over-tests

Every product risk falls into one of four buckets:

- **Desirability** — does anyone want this badly enough to change what they do today?
- **Viability** — does it work for the business: cost, price, support load, compliance, contractual exposure?
- **Feasibility** — can this team build and operate it with the data, access, and time available?
- **Usability** — can the intended user finish the task without training or a phone call to you?

Teams over-test feasibility because it is comfortable. Engineers like asking "can we build it?" because the answer is often yes and the question flatters the plan. Desirability and viability are harder to ask, involve the customer saying uncomfortable things, and are where the money is lost.

Order the tests by cost to be wrong, not by comfort. A desirability test is an afternoon of interviews. A viability test is one conversation with the person who signs the invoice. A feasibility test can be two weeks of spike work. If a two-week spike is being scheduled before anyone has asked whether users care, the plan is upside down.

## Evidence has a strength, and you should label it

Not all discovery output is equal. Rank it:

1. **Observed behaviour** — you watched someone do the task, in their system, with their data. Strongest.
2. **A commitment** — a signature, a budget line, a named person who will pilot on a date. Strong.
3. **A number from their system** — 4,100 tickets last quarter, 38 minutes average handling time. Strong, if you know how it was produced.
4. **A described past behaviour** — "last month I exported it to Excel and fixed it by hand". Moderate: memory is lossy but behaviour is not invented as easily as intention.
5. **A stated preference or intention** — "we'd love a dashboard". Weak. People are polite, and politeness is not a requirement.
6. **Your own opinion** — a hypothesis. Useful only as a test candidate.

Write the strength next to the claim. A problem statement backed by three observed shifts and one number survives a steering meeting. The same statement backed by "the client said so" collapses the first time someone asks how you know.

## The double diamond, without the poster

The consultancy diagram — diverge, converge, diverge, converge — is correct and badly taught. Its real content is a single discipline: **do not converge on a solution before you have converged on a problem.**

A client who says "build us an AI chatbot for support" has skipped a step. Walk back to it without embarrassing them. The move is not "why do you want a chatbot?" (defensive, and it makes them defend the idea). The move is: "walk me through the last ten tickets — what actually happened?" Twenty minutes later the problem may be that the returns policy is ambiguous, and no chatbot will fix it.

The useful part of the diamond is the second diverge: once the problem is pinned, generate several solutions, including the boring one (a form, a spreadsheet, a process change, a person). The boring option is often the correct first release, and an FDE who never proposes it is a vendor, not an engineer.

## Timeboxing, with an exit criterion written first

Discovery without a deadline becomes a permanent, comfortable tour of the client's business. Two weeks is usually enough to decide between build, pivot, and stop on a single problem.

The discipline is the **exit criterion, written before you start**: "we will recommend building if at least six of ten dispatchers describe this pain unprompted, two will pilot, and the data to power it exists and is accessible." Without a criterion, evidence gets interpreted after the fact to support whatever the loudest person wanted. With one, the answer arrives on the last day and you can act on it.

Write the criterion down, show it to the client, and let them disagree with it then — while disagreeing is cheap.

## What discovery is not

- **Not a requirements document.** Requirements come after; discovery decides whether there is a problem worth specifying.
- **Not a demo.** A demo is a solution in search of a problem, and it anchors everyone to the features that were easy to show.
- **Not a survey.** Questionnaires produce stated preferences at scale, which is the weakest evidence in quantity. Useful for sizing, not for deciding.
- **Not a phase.** On a real engagement, the same questions recur every few weeks as the customer's process, data, and politics change.

:::practice "Write the risk register for your own project"
1. Name the project you would build next, in one sentence, as a solution.
2. Write the desirability, viability, feasibility, and usability assumption behind it, one line each.
3. For each, write the cheapest test that could come back "no" within a week.
4. Rank the four by cost-if-wrong and note which one you have been avoiding.
5. Write the exit criterion you would want agreed before starting, including the numbers.
:::

:::resources
WATCH | Discovery as risk reduction — the four risks and the cost of being wrong (search: product discovery Marty Cagan four risks) | https://www.youtube.com/results?search_query=product+discovery+four+risks+desirability+viability+feasibility+usability | take notes as a risk table, not as prose
READ | Teresa Torres, *Continuous Discovery Habits*, chapter 1 | — | note where her ordering of risks differs from this chapter and why
:::

:::checklist
- Every discovery activity you have planned maps to a decision it could change.
- The four risk types are written down, with the cheapest test for each named.
- Evidence is labelled by strength, and opinions are marked as hypotheses.
- An exit criterion with numbers was agreed before the first interview.
