# The handover pack

> The last deliverable of an engagement is not code. It is the set of documents that lets the client's team run, change, and explain the system without you — assembled deliberately, not discovered by accident.

## What the handover is for

Every engagement ends, usually on a date chosen by a contract rather than by readiness. The handover pack exists to make the difference between a client who is self-sufficient and a client who calls you in three weeks and pays for it.

The test: **the client's team runs a normal week without contacting you.** Not an audit-grade compliance exercise — a week with a deployment, an incident, a question from a new developer, and a decision. If they can do those four things from the pack, the handover worked.

## The five artefacts

**1. The operations pack.** Runbooks for the alerts that matter, the escalation path with names and times, the dashboard links, the backup and restore procedure with a tested restore, and the three things most likely to break first.

**2. The reference pack.** API reference, configuration reference with failure modes, data dictionary, and the integration points with what the client's other systems expect.

**3. The decision pack.** The ADRs, the design docs, and a one-page "what we would refuse to change, and why" — the document that prevents the next team from undoing your good decisions for the wrong reasons.

**4. The knowledge pack.** README, onboarding path, access instructions, and the answers to the ten questions the client's team asked most often during the engagement. That last item is the one people forget, and it is often the most read.

**5. The handover session.** A recorded walkthrough with the client's team, following the packs, with their questions answered live. The recording is kept.

## The index page

Assemble the pack with a single front page that answers four questions in one screen:

```
What this system does          three sentences
How to run it                  quick start link, test command
What breaks, and what to do    top three failure modes, runbook links
Who to contact                 names, roles, hours, escalation order
```

Everything else is a link. The index is what the client's manager opens when something is wrong, and it must not require knowing the structure of the folder to use.

## Handover as a staged transfer, not an event

A pack delivered on the last day is a pack nobody has read. Transfer in stages:

| Stage | When | What transfers |
|---|---|---|
| Shadowing | two weeks before | client observes you operating; they take notes and ask |
| Reversal | one week before | they operate, you observe silently and fix documentation afterwards |
| Independence | handover week | they operate alone; you are available but do not intervene |
| Exit | last day | access transferred, your accounts removed, pack finalised |

The reversal stage is where the real defects surface: the access the runbook assumed, the step that only worked because of a shell alias, the dashboard that needs a personal bookmark. Every interruption during reversal is a documentation bug, and the fix is always to the pack.

## Access, credentials, and the awkward part

Handover includes removing your access, which engineers habitually defer. Write the list:

- accounts and roles you hold, and who takes them over;
- service accounts and keys, and where their ownership transfers;
- personal tokens embedded in scripts (these are the ones that break silently when you leave);
- repositories, registries, and deployment rights;
- notification channels you own.

Then transfer, verify, and record the verification. A system that stops deploying because a CI token belonged to a departed engineer is an avoidable and embarrassing failure, and it is extremely common.

## The client's own capability

Three questions to ask, in writing, before exit:

1. Can you deploy without us? (Do it once, observed.)
2. Can you restore from backup? (Do it once, observed, timed.)
3. Can you onboard a new developer? (Have them follow the README, observed.)

If any answer is no, the engagement is not complete regardless of the contract date, and the gap belongs in writing as a risk with an owner — the client's, or yours with a date.

## What goes in the final report

One to two pages, for the sponsor, not the engineers:

- **What was delivered**, in outcomes rather than features: "orders now export in one click; finance saves about six hours a month".
- **What it cost**, against the original estimate, explained in one line if it moved.
- **What is at risk**, with owners: the three things that will cause trouble in the next six months.
- **What we would do next**, in priority order, with rough sizes. This is the most-read section after the outcomes and it is the natural start of the next engagement.
- **Where the documents are**, one link.

Write it before the last week. The last week is for the transfer, not for composition.

## The pack as a portfolio piece

For your own career, the handover pack is evidence. Two or three of them, redacted, demonstrate more capability than any certificate: a runbook that a client's team used, a decision record that prevented a re-litigation, an index page a manager actually opened.

Describe them by outcome in interviews: "their on-call engineer restored the service in six minutes from a runbook we wrote and tested together" is a complete answer to "tell me about your documentation work".

## The failure modes to design against

Four, all observed:

- **The abandoned wiki.** A pack written into a tool the client does not use. Fix: write it where they already work, or migrate it with them.
- **The single owner.** One client engineer knows where everything is. Fix: two named people per area, both trained during reversal.
- **The stale pack.** Written once, never reviewed. Fix: a review date, an owner, and a link from the alert.
- **The pack nobody can find.** Delivered as a zip in an email. Fix: the index page, linked from the ticket system and the client's own landing page.

Each is cheap to prevent at handover and expensive to repair afterwards, which is the argument for treating the pack as an engineering deliverable with acceptance criteria rather than as a closing formality.

:::practice "Assemble a handover pack"
1. For a project you have finished, list the five artefacts and mark what exists.
2. Write the index page: purpose, quick start, three failure modes, contacts.
3. Draft the "what we would refuse to change" page — three decisions and their reasons.
4. Write the access transfer list, including tokens hidden in scripts.
5. Write the three capability questions and the evidence for each answer. Note the gaps as risks with owners.
:::

:::resources
WATCH | Project handover and knowledge transfer that sticks (search: project handover documentation knowledge transfer) | https://www.youtube.com/results?search_query=project+handover+documentation+knowledge+transfer+checklist | list the five artefacts
READ | the chapter once more after the video | — | name the client who would still call you today
:::

:::checklist
- The five artefacts exist, and an index page links them in one screen.
- Transfer was staged: shadowing, reversal, independence, exit.
- Access and credentials are transferred and the transfer is verified.
- The three capability questions were answered with observed evidence.
- The final report states outcomes, cost, risks, next steps, and one link.
