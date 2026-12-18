# Project 3 — The deployment

**Term 4 · medium · 4 weeks · an environment you do not own**

## The job

Take an application you did not write — the one from Project 2 is ideal — and run it properly
in an environment you do not control: a free-tier cloud account, a small VPS, or a customer's
sandbox.

"Properly" means: a network you can draw, an identity that cannot do more than it needs, a
backup you have restored, four alerts that are worth waking up for, and a runbook a stranger
followed.

## Deliverables

1. **A drawing** of the network: subnets, CIDRs, routes, what talks to what on which port, and
   the policy that permits each arrow.
2. **An identity model**: which identity runs the app, which deploys, which is human; no
   long-lived keys; secrets injected at runtime, not committed.
3. **A restore drill**: a real restore into a separate instance, timed, with a written report
   (RPO, RTO, what went wrong).
4. **Four alerts**, each with a consequence and a first action, plus one ticket-level alert
   (certificate expiry or disk growth).
5. **A runbook** for the most likely failure, followed by someone else without help.
6. **A cost page**: monthly cost by line, the largest line, and what would double it.
7. **A public write-up**: the drawing, the restore time, and the alert that fired first.

## Success test

A stranger, given the drawing, the runbook and the credentials, restarts the service after you
break it, and can explain where the logs are.

## The constraints that make it real

- **Break it on purpose** and fix it from the runbook only. No memory, no shell history.
- **Restore the database** and point the app at the restored copy. If the app cannot use it,
  you have found the real problem.
- **Keep the bill under a stated ceiling**, and say what the ceiling was.

## Rubric notes

- **Works (30).** The service survives a restart, a deploy, and one induced failure.
- **Usable (20).** The runbook is accurate for someone who was not there; the drawing matches
  reality (check it against the console, not your memory).
- **Durable (15).** Restore drill with a time; backups off-host; least privilege shown with a
  policy you can read as a sentence.
- **Legible (15).** The cost page has numbers; the decision record says what you rejected.
- **Honest (10).** Known issues include the single point of failure you did not remove.
- **Shared (10).** The write-up includes the command whose output surprised you.

## Anti-patterns

- A diagram drawn from the design instead of from the account.
- A backup that has never been restored, described as "backups are configured".
- Twelve alerts, none with a runbook.
- Root credentials in a `.env` file "temporarily".
- A runbook that says "ask me".

## The four weeks

| Week | Work |
|---|---|
| 1 | the drawing, the identity model, the deploy pipeline |
| 2 | backups, the restore drill, the four alerts |
| 3 | break it, fix it from the runbook, rewrite the runbook |
| 4 | cost page, known issues, handover, the write-up |
