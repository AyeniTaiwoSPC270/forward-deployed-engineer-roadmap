# Many parties: hubs, marketplaces, and shared data

> Once three organisations share one record, the two-party patterns stop being enough. Ownership, consent, and error attribution all become ambiguous, and ambiguity is where data leaks.

## The four shapes

- **Point to point**: A calls B. Simple, and the count of connections grows as the square of the systems.
- **Hub and spoke**: every system talks to one integration service, which owns the mapping and the routing. The common answer for a client with several systems.
- **Marketplace**: many sellers, many buyers, one platform that holds the contract with both sides.
- **Federated**: each party keeps its data, and they exchange references or queries. The most complex, and sometimes the only legally acceptable shape.

Choosing the shape early prevents the slow accretion of point-to-point calls that nobody can map.

## The hub's job

A hub owns:

- Identity mapping between parties.
- Canonical data and the mapping into each party's format.
- Routing rules and per-party credentials.
- Retries, queues, and dead letters, once, rather than per pair.
- The audit trail: who sent what to whom.

The cost is a single point of failure and a team to run it. The benefit is that N×M integrations become N plus M, and every one of them is observable in the same way.

## Ownership in a marketplace

When several parties touch one order, define who owns each field and each action:

| Field or action | Owner |
|---|---|
| Listing price | seller |
| Order total and tax | platform |
| Shipment tracking | seller or carrier |
| Refund decision | platform, after the seller's agreement |
| Customer contact details | platform, shared with the seller under contract |

Write the table, publish it, and enforce it in the code. Without it, two parties overwrite each other and the customer sees the result.

## Consent between parties

Sharing data between organisations needs a lawful basis and a technical control:

- Record which party granted consent, when, for what scope.
- Scope the token to the sharing, not to the party's whole account (Chapter 3).
- Provide a revocation path that takes effect quickly.
- Log every access with the consent reference.

A shared endpoint that returns everything because "they are a partner" fails the first audit and the first incident.

## Attribution when something breaks

With three parties, "the order did not arrive" has four possible owners. Make attribution possible:

- A correlation id that crosses every party, generated at the originator.
- Per-hop timestamps, recorded on the message or in a shared trace.
- Each party's status page and support contact, in the runbook.
- A shared incident channel with a named owner per party.

Without this, the first hour of every incident is spent deciding whose fault it is.

## Contract boundaries between parties

Each pair needs a written interface, even inside a hub:

- The canonical event and its version.
- Delivery guarantees and retry windows.
- The maximum data retained and the deletion obligation.
- The notification window for a breach.
- Who pays for the volume.

A hub does not remove the need for these; it centralises them.

## Rate, fairness, and capacity between parties

- Each party gets its own quota, so one cannot starve the others.
- Bulk work from a party goes to a lower-priority queue.
- A marketplace's largest seller must not slow the smallest.

Fairness between organisations is a contractual expectation, not just a technical nicety.

## Disputes and reconciliation across parties

Three-way reconciliation (platform, seller, carrier) needs a common key and a definition of truth:

- One canonical order id, shared by all parties.
- A daily report per party, with counts and totals.
- A dispute process with evidence and a deadline.
- An escalation path that does not depend on one engineer's relationships.

The report is the mechanism; the relationships are the lubricant. Both are needed, and only one can be written down.

## When a party leaves

- Data return: what they get, in what format, by when.
- Data deletion: what you delete, and the certificate.
- Credential revocation: immediate, verified.
- Historical records: what remains for legal or audit reasons, and for how long.

A party leaving is an integration project of its own, planned in advance.

## The anti-patterns

- **A shared database between organisations.** It looks efficient and it destroys every boundary: no audit, no consent, no versioning, and one party's migration breaks another.
- **A shared superuser credential.** Removes attribution entirely.
- **Point-to-point calls added "just this once".** Six months later, nobody knows which path is live.
- **A hub with no owner.** Becomes a legacy system within a year.
- **Unilateral schema changes.** Break partners silently; always version and announce.

## Testing across parties

- An end-to-end order through every hop, in staging, with all parties.
- A party unavailable, with the others continuing.
- A duplicate event across the hub, with one effect.
- A consent revocation taking effect on the next request.
- A reconciliation report that matches for a day with a known exception.

Cross-party tests are slow to arrange, so schedule them and keep them small.

:::practice "Draw the many-party map"
1. Draw every party and every data flow for one order.
2. Choose the shape, and state why.
3. Fill the ownership table for five fields and actions.
4. Add a correlation id that crosses every hop.
5. Write the party-leaving plan: data, deletion, credentials, records.
:::

:::resources
WATCH | Many-party integrations — hubs, ownership, and attribution (search: hub and spoke integration marketplace data ownership design) | https://www.youtube.com/results?search_query=hub+and+spoke+integration+marketplace+data+ownership+design | list the four shapes
READ | the chapter's ownership table after the video | — | fill it for your system
:::

:::checklist
- The integration shape is chosen deliberately and drawn.
- Field and action ownership is written down and enforced.
- Consent is scoped, recorded, and revocable.
- A correlation id crosses every party, and attribution is possible.
- The party-leaving plan covers data, deletion, credentials, and records.
