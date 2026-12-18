# Anti-patterns, red flags, and the go/no-go

> Most failed engagements were visible in week one. The skill is recognising the shape of the failure while you can still decline, re-scope, or price it properly.

## The ten anti-patterns

**1. The single champion.** One enthusiastic person inside the client, no other stakeholder engaged. When they change role, take leave, or lose their budget, the project dies. *Test*: name three people in the client who would notice if the project stopped.

**2. No decision-maker in the room.** Workshops with people who can only relay your proposal upwards. Every question becomes a two-week round trip. *Test*: has anyone in the engagement ever said no to something?

**3. The solution fixed before the problem.** "We've already chosen the platform." Discovery is then theatre, and the honest move is to price the theatre or decline. *Test*: what would have to be true for the client to change the solution?

**4. Data that does not exist.** The value depends on a field that is 60% null, or a system whose API has no documentation and whose owner has left. *Test*: run the query in week one, on real data, not on a sample the client prepared.

**5. The process that is not the process.** The documented workflow is what management believes; the actual workflow is a spreadsheet in someone's OneDrive. *Test*: observe the work at the desk.

**6. No user within reach.** The client will not or cannot give you access to the people who do the work. You are building from description. *Test*: can you get three interviews in the first week?

**7. Scope defined by absence.** "Just like the old system, but better." No bounded list, no Won't column, and the old system is 14 years of accumulated exceptions. *Test*: write the Won't list and see if the client accepts it.

**8. The compliance surprise.** Someone mentions, in week six, that the data cannot leave the country or that the process needs an audit trail. *Test*: ask the eight compliance questions on day one, in writing.

**9. The unstaffed review.** The design needs human review of model output, and nobody has been assigned to do it. *Test*: name the reviewer, their hours, and their manager.

**10. Payment disconnected from delivery.** Invoicing on time-and-materials with no milestone discipline, or fixed price with no change control. Either way, the commercial structure stops matching the reality. *Test*: what happens, contractually, if the date slips by three weeks?

## Recognising them in the first conversation

Red flags in the language:

- "It's simple, it's basically just a…" — scope is being minimised to get a signature.
- "We need it by [date two weeks away]" with no discovery budget.
- "Money is not an issue" — usually means nobody has agreed a budget.
- "Our CTO has a strong opinion about the stack."
- "Can you just sign an NDA and start?"
- "The data is all in there, it's just not joined up."

None of these is a reason to walk away. Each is a reason to write a sentence in the proposal, define a scope, or name a risk in the first workshop.

## Declining, re-scoping, and the third option

Three responses to a bad engagement, in order of preference:

**Re-scope.** Convert the problem into two weeks of discovery with a decision at the end, priced separately. This is the move that turns a dangerous fixed-price build into a defensible first phase, and it is usually accepted because it looks like risk reduction — because it is.

**Restructure.** Change the commercial shape: milestones, a change log, a named decision-maker, an explicit assumption list. The client keeps the outcome; the risk is shared visibly.

**Decline.** Say what you would need to take it on: a decision-maker, data access, three interviews, a fixed scope, a date you believe. Some clients will provide it; the ones who cannot are telling you how the delivery will go.

Declining with a specific reason preserves the relationship. "We are not the right fit for a fixed-price build with no access to users; here is what we could do instead" is a professional email, not a rejection.

## The go/no-go review

At the end of discovery, before the proposal, run a review against six questions. Any "no" is either a fix or a reason not to proceed:

1. **Problem**: is there a sourced problem statement with a cost?
2. **Value**: does the value exceed the build cost with a payback under 24 months?
3. **Feasibility**: is the data accessible and adequate, proven by a query, not an assurance?
4. **Users**: have we spoken to the people who will use it, at their desks?
5. **Decision**: is there a named person who will decide, and a date?
6. **Operate**: who runs this after we leave, and is that person funded?

Six questions, thirty minutes, written answers, filed. This is the cheapest insurance in the engagement, and it is also the agenda for the readout.

## Saying no without losing the future

The commercial reality: a small engagement now often becomes a large one later. So the aim in declining is to leave a door:

- Say what you would need, specifically, and what you would do first.
- Offer the smallest useful thing you can deliver in a week — a two-day discovery, a review of their design, an afternoon with their team.
- Write down the risks you saw, without implying the client is foolish.
- Keep the evidence: your notes on their problem are valuable in eight months.

## When you are already in a bad engagement

The anti-patterns are also a diagnostic. Mid-project, when things feel wrong, check them in order. If it is the missing decision-maker, escalate in writing with two options and their costs. If it is the data, re-baseline the plan and re-scope. If it is the process that is not the process, stop building and observe for two days.

The worst response is to work harder inside a broken shape. Effort does not fix a missing decision, and it delays the moment when the client has to make one.

:::practice "Red-flag an inquiry"
1. Take a real project brief, client request, or freelance advert.
2. Score it against the ten anti-patterns; write the specific sentence that triggered each.
3. Write the three questions you would ask before quoting.
4. Write the re-scoped version of the offer: two weeks, a decision, a price.
5. Run the six-question go/no-go and record what you cannot answer.
:::

:::resources
WATCH | Consultant red flags and qualifying engagements — when to walk away (search: consulting red flags qualifying clients bad projects) | https://www.youtube.com/results?search_query=consulting+red+flags+qualifying+clients+bad+projects | write the three flags you would add to the list
READ | the chapter once more after the video | — | find the anti-pattern you would most likely accept out of politeness
:::

:::checklist
- Every anti-pattern has a written test you can run in week one.
- The proposal names the assumptions and the risks, rather than minimising them.
- Declining comes with a specific reason and a smaller alternative.
- The go/no-go is answered in writing before the proposal is sent.
- Mid-project warning signs trigger an escalation, not more hours.
