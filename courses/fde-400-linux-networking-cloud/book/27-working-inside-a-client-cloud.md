# 27 · Working inside a client's cloud

> The technical work is half of the job. The other half is doing it in an account you do not own, with a change process, a security team, and a bill somebody else pays.

## Day one checklist

1. **Identity.** Which account? Which role? What can it do? (`aws sts get-caller-identity`)
2. **Access path.** VPN, bastion, or private link. What can you reach, and what is blocked?
3. **Change process.** Who approves, in which system, with what lead time?
4. **Owners.** Names and contacts for network, database, security, and the application team.
5. **Environments.** Which is production, which is a copy, and how do they differ.
6. **Audit.** Where is the audit log, and can you read it?
7. **Guardrails.** Is there an organisation policy that denies whole classes of action (regions, public buckets, instance types)?

Point 7 is the one that wastes days. If the organisation denies all public S3 buckets, no error message will explain why your policy attachment "did not take". Ask for the guardrails in writing on day one.

## The change process, and how to be fast inside it

Most customer change processes are slower than the work. You cannot remove the process; you can make your changes easy to approve:

- **Small, single-purpose changes.** One change, one intent, one rollback. A change that does four things gets four reviews.
- **A written rollback.** One line per step. Reviewers approve changes they can reverse.
- **A test plan with exact commands and expected output.** "Run `curl -s localhost:8000/readyz` and expect `{"ok":true}`."
- **A window.** Say when, not "as soon as approved".
- **An evidence bundle afterwards.** The command output, the timestamps, the verification.

Batching ten changes into one ticket to save time is the most common mistake: it gets rejected, or it gets approved and one of the ten causes an incident that now has no clean rollback.

## Being a guest, well

- **Read before you write.** The first day is read-only by default (chapter 1).
- **Never widen access to make your life easier.** Need a permission? Ask for the narrow one, with the reason.
- **Never touch production data to test.** Copy it, or generate a fixture.
- **Say what you are doing, in the channel, before you do it.** One line: "restarting inventory-api in staging now".
- **Leave no temporary artefact.** No debug endpoint, no open security group, no `chmod 777` "for now".

The last one is the reputation risk. A customer's security review after your engagement reads the diff, not the intention.

## The customer's constraints are the requirement

There is a class of FDE failure where the technology is elegant and the customer's environment cannot run it: a managed service in a region they do not use, a dependency their security team will not approve, a version their platform team does not support.

Ask four questions about every design decision:

1. Does the platform team support this?
2. Is it available in the regions they use?
3. Will their security review approve it?
4. Who operates it when I am gone?

If any answer is no, the design is not finished. That is not a compromise of engineering quality; it is the definition of it in this role.

## Handling a request you should refuse

Customers ask for things that are technically possible and organisationally wrong: a shared admin account, a public database "just for testing", a password in a config file, an unlogged direct connection to production.

Refuse in a way that keeps the relationship:

- **Name the risk in their terms.** "A public database would be found by scanners within hours; that is a breach the security team reports to your regulator."
- **Offer the alternative that solves their real problem.** "If the goal is quick access for the analyst, I can give a read-only replica with a named user in 20 minutes."
- **Put it in writing.** A short message that records the request and the alternative protects both of you.
- **Escalate if pressed.** "I will implement it if your security owner approves in writing" is a complete answer.

## Reporting

Weekly, one page, three sections:

- **Done:** what changed, with evidence (a link, a number, a screenshot).
- **Next:** what is planned, with the change IDs.
- **Blocked:** what you cannot proceed with, and who must act.

The blocked section is the one that saves the engagement. An unresolved access request that nobody escalates becomes a missed milestone with your name on it. Name the blocker, name the person, name the date.

## When you leave

The measure of an engagement is not what works while you are there. It is what still works a month after you have gone.

- Documentation a stranger can follow (chapter 24).
- Access removed for your account, on a date, done by them.
- Credentials you created rotated or deleted.
- A handover session, recorded, with questions answered.
- Known issues written down, honestly.

:::resources
WATCH | Working with Client Stakeholders | https://www.youtube.com/results?search_query=technical+consultant+working+with+client+stakeholders | 30 min; communication in a delivery role
WATCH | Change Management for Engineers | https://www.youtube.com/results?search_query=change+management+for+engineers | 25 min; approvals without losing speed
READ | Google SRE — Being On-Call | https://sre.google/workbook/on-call/ | what a support relationship expects of you
:::

:::practice "Prepare for day one"
1. Write your day-one checklist for a fictional customer cloud, with the seven items filled in.
2. Take one change you would normally make and write the ticket: intent, steps, rollback, test plan, window.
3. Write a refusal message for a request to open a database to the internet, with an alternative.
:::

:::checklist
- I know the seven day-one facts before I change anything.
- My changes are small, reversible, and easy to approve.
- I ask the four platform questions before I design.
- I can refuse a request and keep the relationship.
- I leave access tidy and documentation a stranger can use.
:::
