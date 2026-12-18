# Vendor selection, contracts, and cost

> The vendor is part of your architecture. Choosing one is a technical decision with a commercial wrapper, and the wrapper usually outlives the code.

## What to compare

Beyond the feature list:

- **API quality**: versioning, idempotency support, webhooks with signatures, pagination, error model, rate limits, sandbox.
- **Reliability**: published uptime, incident history, status page honesty, maintenance windows.
- **Data**: residency, retention, export, deletion, sub-processors.
- **Contract**: term, price escalation, exit clause, data portability, SLA remedy.
- **Support**: channels, response times, named contact, escalation.
- **Maturity**: age, funding, customer base, open-source alternative.
- **Integration cost**: SDK quality, documentation, certification requirements.

The two that predict pain are the error model and the exit clause, and neither appears on a sales page.

## The questions that reveal the truth

- What happens when I send the same request twice with the same key?
- What is the exact retry and webhook delivery policy, with timings?
- What is the rate limit per key, per tenant, and what happens when I exceed it?
- How do you announce a breaking change, and how long do I have?
- Can I export everything, in what format, and at what cost?
- What happens to my data if we cancel, and when is it deleted?
- Who is the named support contact, and what is the escalation path?

Ask for answers in writing, and put them in the contract. A salesperson's promise is not an SLA.

## The cost model, honestly

Vendor pricing is rarely a simple per-call fee. Model the total:

- **Per transaction** fees, with tiers.
- **Platform or seat** fees.
- **Data egress** and storage.
- **Overage** charges.
- **Support** tiers and certification fees.
- **Engineering time** to integrate, maintain, and handle incidents.

Then project at 1×, 10×, and 100× the client's current volume. The 100× number is where per-transaction pricing becomes a business problem, and it is better to know before signing than at year three.

## Total cost including your time

A cheap API with a bad error model costs more than an expensive one with a good one:

- Hours per incident, times incidents per year.
- Hours per release, for maintenance and SDK upgrades.
- Hours per new engineer, for onboarding.

Put a number on it. "This vendor saves £4,000 a year and costs us two days a quarter in maintenance" is a decision; "it is cheaper" is not.

## Contract terms that matter technically

- **SLA**: the actual remedy (credits rarely help), the measurement window, the exclusions.
- **Change notice**: how many days for a breaking change.
- **Deprecation**: minimum support period for an old version.
- **Data return**: export format and timeframe on exit.
- **Deletion**: certification of deletion, and the period.
- **Liability**: especially for data breaches and financial errors.
- **Assignment**: what happens if the vendor is acquired.

Review these with the client's legal team, and get the technical claims written into the schedule.

## Multi-vendor and portability

For anything critical:

- Keep the vendor behind your own interface (Chapter 1), so a switch is a module, not a rewrite.
- Keep a canonical data model, so migration is a mapping exercise.
- Test the export path once, before you need it.
- Avoid vendor-specific features that cannot be replaced, unless the value is decisive.

Portability is insurance. It costs a little design effort and it changes the negotiation position.

## Build versus buy

Build when the capability is your differentiation, the volume makes per-call pricing absurd, or the vendor cannot meet a hard requirement (residency, latency, offline).

Buy when the capability is commodity, the compliance burden is real, and the vendor's reliability exceeds what you would build.

The mistake in both directions is the same: deciding on price alone.

## Evaluating with evidence

- Build a small proof: authenticate, fetch, receive one webhook, handle one failure.
- Time it. If a day's proof takes a week, the rest will take months.
- Test the sandbox's gaps and the support response to one real question.
- Talk to a reference customer, ideally one of a similar size.

A two-day proof removes most vendor regret, and it is cheap compared with a two-year commitment.

## The recommendation memo

When you choose, write half a page:

- The need, in one paragraph.
- The three options considered, with the deciding factors.
- The choice, and what it costs at 1× and 10×.
- The risks, and the mitigations.
- The exit plan.

The memo is the artefact that survives staff changes, and it is what the client's finance team reads.

:::practice "Evaluate one vendor"
1. Score three options on the seven criteria, with evidence.
2. Ask the seven questions and record the written answers.
3. Model the cost at 1×, 10×, and 100× volume.
4. Build a two-day proof with one failure handled.
5. Write the half-page recommendation memo.
:::

:::resources
WATCH | Vendor selection — API quality, contracts, and total cost (search: third party api vendor evaluation checklist integration cost) | https://www.youtube.com/results?search_query=third+party+api+vendor+evaluation+checklist+integration+cost | list the seven questions
READ | one vendor contract's termination clause | — | note the data return terms
:::

:::checklist
- Vendors are compared on API quality, reliability, data, contract, support, maturity, and integration cost.
- The seven hard questions are answered in writing and in the contract.
- Cost is modelled at 1×, 10×, and 100× volume, including engineering time.
- The vendor sits behind your own interface, and the export path is tested.
- A half-page recommendation memo records the decision and the exit plan.
