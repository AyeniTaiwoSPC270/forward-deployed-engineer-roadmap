# Handover of an integration

> An integration is handed over when someone else can run it, debug it, rotate its keys, and explain it to the client — without you.

## What is being handed over

More than code:

- The contract and its history.
- The credentials and their owners.
- The dashboards and the alerts.
- The runbook and the decision tree.
- The reconciliation report and its owner.
- The vendor relationship and the support contact.
- The known limits and the accepted risks.

Write the list, tick each item, and have the client's engineer confirm it.

## The access sheet

The single most important document. For each system:

- What it is, and its role in the integration.
- The account owner, with two named administrators on the client side.
- Where the recovery email goes, and who controls it.
- How to get access, and what role.
- The date access was transferred.

If an account is owned by your agency, transfer it before handover, not after. A vendor account under a personal email is a permanent dependency.

## Credentials and rotation

- Rotate every secret you know, at handover, so only the client's team holds current values.
- Show them the rotation procedure by doing it together, once.
- Hand over the inventory with owners and dates.
- Delete your local copies, including `.env` files and saved credentials.
- Remove your access and confirm the client can still operate.

The last step is a test, not a courtesy: ask them to perform one operation after your access is gone.

## The documentation set

Six documents, each short:

1. **Contract summary**: endpoints, auth, delivery guarantees, limits, versioning.
2. **Architecture**: the boundary module, the queue, the database tables, the data flow.
3. **Runbook**: the nine sections from Chapter 23.
4. **Testing note**: sandboxes, gaps, fixtures, last end-to-end run.
5. **Reconciliation**: the report, the definitions, the owner, the schedule.
6. **Known risks**: what is not covered, what will break first, what is accepted.

Then test the docs: have the client's engineer add one field end to end, using only the documentation. The time they take is the quality of the handover.

## The drills

Three, each an hour, with the client driving:

- **Rotate a key**: create, switch, verify, retire, update the inventory.
- **Handle a stall**: pause the consumer, observe the alert, follow the runbook, resume, verify the backlog clears.
- **Handle a vendor outage**: open the breaker, confirm the fallback, send the client message, recover and reconcile.

Record who did what, what blocked, and what was fixed in the docs. A drill that finds nothing is a drill that was too easy.

## The vendor relationship

The client should own it:

- Introduce them to the vendor's account manager and support contact.
- Transfer the sandbox and production accounts, or add them as owners.
- Make sure billing is on the client's card.
- Share the escalation path and the account id.

An integration where the vendor only talks to you is not handed over.

## The transition tail

- Two weeks of availability, then one week of written questions answered once a day.
- The client leads changes; you review pull requests.
- One joint release, run by them, watched by you.
- A final session on the dashboards and the last quarter's incidents.

Set the end date at the start, and keep it.

## What "done" looks like

Without you:

- They can rotate a key.
- They can clear a backlog.
- They can reconcile a month and explain the differences.
- They can read the dashboards and recognise a regression.
- They can answer the vendor's support questions.
- They know what is not covered, and have accepted it.

That list is the acceptance criteria for the handover, and it belongs in the contract.

## The honest handover

Two statements make a handover trustworthy:

- "Here is what works, and here is the evidence."
- "Here is what does not, and here is the plan or the acceptance."

Engineers who only say the first are believed until the first incident. Engineers who say both are trusted for years.

:::practice "Hand over one integration"
1. Write the access sheet with two administrators per account.
2. Rotate one secret together, with the client driving.
3. Run the stall drill and record the gaps.
4. Have the client's engineer add one field using the docs alone.
5. Remove your access and confirm they can operate.
:::

:::resources
WATCH | Handing over an integration — accounts, drills, and evidence (search: integration handover checklist documentation runbook) | https://www.youtube.com/results?search_query=integration+handover+checklist+documentation+runbook | list the six documents
READ | your access sheet after the video | — | add the second administrator
:::

:::checklist
- The access sheet is complete, with two administrators per account.
- Every secret is rotated at handover and your access is removed.
- Six short documents exist, and one has been tested by a new engineer.
- Three drills are run with the client driving.
- The vendor relationship, billing, and support contact belong to the client.
