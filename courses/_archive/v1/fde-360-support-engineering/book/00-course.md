# Support Engineering & Incident Response

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 1.5 (36 hours) |
| **Weeks** | 76–78 · 24 Apr – 14 May 2028 |
| **Prerequisites** | FDE-350 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

The forward-deployed role is, in large part, the job of being the person the customer calls. Every engagement eventually has a bad Tuesday: data stopped flowing, the dashboard is wrong, a deploy took the service down. What separates a trusted engineer from a liability is not avoiding incidents — it is what happens in the first fifteen minutes.

## Learning outcomes

1. Run an incident: declare, assign roles, communicate, mitigate, resolve.
2. Triage a vague complaint ("it's not working") into a falsifiable hypothesis in under ten minutes.
3. Write a status update a non-technical stakeholder can act on, at 15-minute intervals.
4. Lead a blameless postmortem and produce action items that actually get done.
5. Build a support workflow: intake → classification → severity → response → follow-up.
6. Say "I don't know yet, here is when I will" without losing confidence.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **76** | Triage method, severity levels, ticket intake, reproduction | Google SRE Book ch. 14 (Managing Incidents) · PagerDuty **Incident Response** docs (free) | `A1` |
| **77** | Communication under pressure, status updates, customer language | Google SRE ch. 15 (Postmortem Culture) · "Blameless PostMortems" (Etsy, free) | `A2`, `Q1` |
| **78** | Postmortems, action items, simulation day, exam | Atlassian incident handbook (free) · your FDE-330 alerts | `P1`, `E1` |

## Method

- **Mitigate before you diagnose.** Restore service, then find the cause. Customers remember downtime, not elegance.
- **Write the update before you feel ready.** "We know X, we don't know Y, next update at HH:MM" is a complete update.
- **Reproduce it or you don't understand it.** A bug you cannot trigger is a bug you cannot fix.
- **Blameless means specific.** "The deploy lacked a migration check" is blameless and useful; "human error" is neither.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W76 | W76 Sun | Triage pack: 8 realistic complaints against OpsBoard → severity, first 3 diagnostic steps, expected evidence, likely cause |
| `A2` | Assignment | 20 | W77 | W77 Sun | Communication pack: 3 written status updates for a simulated outage (T+15, T+45, resolution) + one customer-facing summary |
| `Q1` | Quiz | 15 | W77 | W77 Fri | 10 questions: severity, escalation, incident roles, postmortem quality |
| `P1` | Project | 30 | W76 | W78 Sun | **`incident-sim`** — take a deliberately broken OpsBoard, respond as on-call: timeline, comms log, postmortem, 3 action items, fix |
| `E1` | Exam | 15 | W78 | W78 Sun | 45 min live: given a live broken service and a "customer" (a script), triage and communicate |
| | | **100** | | | |

## Passing criteria

- ≥70/100, **and**
- every status update in `A2` contains: what is affected, what you know, what you're doing, when the next update is.
- postmortem action items are specific, owned and dated (no "improve monitoring").

## Portfolio artefact

**`incident-sim`** — an incident pack with a real timeline and a real postmortem. Interviewers ask "tell me about an incident"; this is a truthful answer with a document behind it.

## Semester 3 exit gate

- [ ] OpsBoard deployed to a real host, behind TLS, containerised, in CI
- [ ] IaC for the environment + dashboard + at least one alert with a runbook
- [ ] Security review written with remediation log
- [ ] One constrained-environment deployment with a handover pack
- [ ] One incident pack with postmortem
- [ ] You can deploy, observe, secure and support your own application without help

Any box empty → two repair weeks before `FDE-410`.

## Next

`FDE-410 Data Engineering Essentials` — week 79.
