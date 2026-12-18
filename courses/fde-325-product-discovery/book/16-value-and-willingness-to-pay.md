# Value, price, and willingness to pay

> Desirability says people want it. Value says it is worth more than it costs. Price says someone will actually sign. These are three different questions, tested three different ways, and confusing them is how a beloved product becomes an unprofitable engagement.

## Value is measured in the customer's units

Never in yours. The customer's units are: hours saved, errors avoided, revenue enabled, penalty avoided, inventory held, risk retired. Convert every benefit to one of those before it goes in a business case.

The arithmetic for most engagements is unglamorous:

```
hours saved per week × people × loaded hourly cost × 46 weeks = annual value
```

Worked example: three coordinators, six hours each per week, £28 loaded cost → 3 × 6 × 28 × 46 = **£23,184 per year**. Against a £34,000 build, payback is 18 months. That is a mediocre case, and saying so honestly is more useful than inflating the hours.

Then add the value that is real but not in the formula: complaints avoided (each costing staff time and churn), penalties avoided (contractual), and the option value of the data. Label them as secondary, not as the case.

## Separating hard from soft benefits

| Hard (goes in the business case) | Soft (mentioned, not counted) |
|---|---|
| Staff hours at a stated loaded cost | "Happier staff" |
| Penalties and contractual credits | "Better customer experience" |
| Errors with a known rework cost | "More insight" |
| Inventory or working capital freed | "Scalability" |
| Revenue from a named, contracted source | "Competitive advantage" |

A business case built entirely on soft benefits is a proposal to spend money on a feeling. A case with one hard benefit and three soft ones can be defensible, if the hard one is large enough and sourced.

## Willingness to pay, and how to actually test it

Opinion research is useless here: everyone says they would pay, nobody says how much, and the number you get is anchored to whatever you said first. Four tests that produce real signal:

**The commitment test.** Ask for a non-refundable deposit, a signed letter of intent with a budget line, or a purchase order draft. A commitment is evidence; enthusiasm is not.

**The displacement question.** "If we build this, what budget pays for it, and what is not being funded instead?" If nothing is displaced, the money does not exist.

**The manual-version price.** "We will run this by hand for two weeks at £X. Do you want it?" If the manual version at cost is not worth buying, the automated version at a higher price will not be either.

**The tier test.** Offer three configurations with different scope and price — a thin version, a middle version, a full version — and see which is chosen. Choice reveals value better than any question, and the choice also tells you what to build first.

What not to do: ask "what would you pay?", run a survey with price bands as the only dimension, or accept "we have budget" as a commitment. Budget exists; the question is whether it will be spent on this.

## Pricing models an FDE meets

- **Fixed price**: the client's risk is capped; yours is not. Requires a tight scope sheet, a change log, and a buffer.
- **Time and materials**: honest, but the client carries the risk and will watch the burn. Needs weekly visibility.
- **Milestone-based**: tied to demonstrable outcomes the client can verify. Works when milestones are outcomes, not activities.
- **Subscription**: recurring revenue, but you own operations forever, so the price must include support, monitoring, and the incident at 2 a.m.
- **Value-based**: a share of a measured saving. Attractive in theory; requires a baseline, an agreed measurement method, and a definition of attribution. Only use it where you control the measurement.

The first engagement with a client should usually be small and fixed-price: it buys trust and pays for discovery. Bigger scope comes after you have delivered something and measured it.

## The cost side nobody counts

Your estimate on the client's behalf must include what they will spend beyond your invoice:

- **Internal time**: the operator who answers questions, the IT person who grants access, the manager who signs off. Usually 0.2–0.4 FTE during build.
- **Licences and infrastructure**: the cloud bill, the third-party API, the SSO seat.
- **Change management**: training, updated procedure documents, the person who has to convince the depot.
- **Support**: someone must answer the ticket after you leave.

Projects fail on the client's hidden cost more often than on the build. If the client has not budgeted the internal time, the project will stall in week three and be blamed on the software.

## Payback, and the sentence that protects you

State payback in months, with the assumptions visible:

> At £23k of annualised saving against a £34k build plus £4k of first-year running cost, payback is 20 months. The saving assumes six hours per coordinator per week, which we measured over two weeks in one depot; if the other depots save half that, payback is 34 months.

That last clause is the professional move. It tells the client where the case is fragile, and it means that when the numbers turn out different, you were the one who warned them.

## When the value case fails

Say it: "the pain is real, but at the current volume the saving is £9k a year against a £30k build. Either the volume grows, or the scope shrinks to the £10k version, or this is the wrong problem to solve first."

Then offer the shrink: the £10k version is often just the reporting that the client's own team could bolt onto an existing system, and recommending that is an excellent use of a discovery week. It costs you one engagement and earns you the next three.

:::practice "Build a value case"
1. Take a pain from your notes and write the annual value arithmetic with sourced numbers.
2. List the hard and soft benefits separately.
3. Write the displacement question and answer it as the client would.
4. Design three price/scope tiers and predict which would be chosen and why.
5. Write the fragile assumption and the sentence that warns about it.
:::

:::resources
WATCH | Willingness to pay — pricing discovery and commitment-based validation (search: willingness to pay pricing discovery customer development) | https://www.youtube.com/results?search_query=willingness+to+pay+pricing+discovery+customer+development+commitment | write the displacement question for your own case
READ | the chapter once more after the video | — | find one soft benefit you were counting as hard
:::

:::checklist
- Value is expressed in the customer's units, with the arithmetic shown.
- Hard and soft benefits are separated, and only hard ones are counted.
- Willingness to pay was tested with a commitment, not an opinion.
- The cost model includes the client's internal time and running costs.
- Payback is stated in months, with the fragile assumption named.
