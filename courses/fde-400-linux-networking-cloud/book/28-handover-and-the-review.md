# 28 · Handover and the review

> The last technical act of any engagement is to make yourself unnecessary. The handover is where you prove that the system is understood by more than one person.

## What a handover contains

Six artefacts, no more.

1. **The map.** Topology, accounts, addresses, what talks to what on which port, with the drawing from chapter 18.
2. **Access.** Who has what, how to get it, how it is removed. Never a password in the document — a pointer to the secret store.
3. **Runbooks.** One per service, tested by someone who did not write them.
4. **The dependency inventory.** Each managed service, its limits, its owner, its failure mode.
5. **Known issues.** The things that are wrong and were accepted, with the reason and the risk. This list protects the customer and you.
6. **The next three tasks.** What you would do next, in priority order, with estimates.

If a document is longer than 20 pages, nobody will read it. The detail belongs in the runbooks; the handover is the index.

## The walkthrough session

Run it once, live, with the people who will own the system. Ninety minutes, recorded.

- Fifteen minutes: the map, from the outside in.
- Twenty minutes: deploy, rollback, and a rollback executed in staging in front of them.
- Twenty minutes: the three most likely incidents, with the first commands typed live.
- Fifteen minutes: monitoring, alerts, and what each page means.
- Twenty minutes: questions, and the ones you cannot answer go on a list with an owner.

The recording matters. The person who needs it will be the one who joined three weeks later.

## Reverse handover

You are also receiving a system. Ask the same six questions and record the answers. The difference is that you are allowed to say "this is not documented" out loud, in writing, and make documentation a task in the plan.

A useful trick: for the first two weeks, keep a "questions I had to ask" log. At the end, that log is the documentation gap, and fixing it is a deliverable rather than a favour.

## The review

A technical review of anything you built should be able to answer these questions from the artefacts alone:

| Question | Evidence |
|---|---|
| What does this do and for whom? | one paragraph, agreed with the customer |
| Where does it run, and who owns each part? | the map, with names |
| How is it deployed, and how is it rolled back? | pipeline, runbook, a measured rollback |
| How do we know it is working? | dashboards, alerts, SLO |
| What happens when each dependency fails? | the inventory's fail-mode column |
| Where is the data, and how is it protected? | storage, encryption, backup drill date |
| What is the security posture? | least privilege, no long-lived keys, audit logging |
| What does it cost per month, and what would double it? | the bill, and the scaling story |
| What is still wrong? | known issues, with risk accepted by a named person |

If you cannot answer one of these, the work is not finished, whatever the demo shows.

## Your own review of this course

You should now be able to do these eight things. Be honest about each.

1. Map a Linux host in ten minutes with evidence, not guesses.
2. Read and write a shell script that fails loudly and cleans up.
3. Fix a permission problem with groups and ACLs instead of `777`.
4. Explain why a service died, using the journal and the kernel log.
5. Prove where a network failure is, with four boxes and two commands.
6. Identify an identity, read its policy as a sentence, and say what it cannot do.
7. Draw a cloud network from its resources and find the missing route.
8. Take an incident from symptom to cause with a written timeline.

## The examination

The exam for this course (in the exam volume) has four sections.

- **A — Concepts (25%).** Terms, mechanisms, and the reason behind a practice.
- **B — Applied (35%).** Given command output and symptoms, say what is wrong and what you would run next.
- **C — Diagnosis (20%).** Four incident stories; produce the timeline, the cause, and the first three commands for each.
- **D — Design (20%).** A new environment to design: network, identity, compute, storage, backups, monitoring, cost.

Section D is the one that separates people who completed the labs from people who can be deployed. It asks for a page with decisions and reasons, and it will be marked on whether each decision names its alternative and its cost.

## The last thing

Infrastructure skill is not the ability to remember flags. It is the habit of proving things: that the process is running, that the packet arrived, that the restore works, that the customer's team can do it without you.

Every chapter in this book has been an instance of the same instruction: **make the claim, then get the evidence**. That habit transfers to every system you will ever be asked to fix, in any cloud, under any contract.

:::resources
WATCH | How to Hand Over a Project | https://www.youtube.com/results?search_query=project+handover+technical+documentation | 20 min; what a recipient actually needs
WATCH | Infrastructure as Code Overview | https://www.youtube.com/results?search_query=infrastructure+as+code+overview | 30 min; the next course, previewed
READ | The Twelve-Factor App | https://12factor.net/ | still the shortest useful checklist for a deployable service
:::

:::practice "Hand over something real"
1. Write the six-artefact handover for a project you have finished, even a small one.
2. Run a 90-minute walkthrough for one person and record it. Note every question you could not answer.
3. Answer the nine review questions for that project in one page.
:::

:::checklist
- I can hand over a system in six artefacts.
- I have run a walkthrough where someone else did the typing.
- I can answer the nine review questions for my own work.
- I make claims and then get evidence.
:::
