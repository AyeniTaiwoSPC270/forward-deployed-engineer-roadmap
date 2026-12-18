# Technical Communication & Support Writing

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 1 (24 hours) |
| **Weeks** | 25–26 · 10–23 May 2027 |
| **Prerequisites** | None (pairs well with FDE-100 and FDE-101) |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

Forward deployed engineers are judged on writing more than on code. You will write discovery notes, runbooks, incident updates, ticket replies, and the one-paragraph summary a VP reads before a renewal call. Every FDE job description says "communicate with technical and non-technical stakeholders"; this is where that claim becomes evidence.

Three weeks, three artefacts, written the way real support and deployment work is written.

## Learning outcomes

1. Write a runbook someone else can follow at 2 a.m. without asking you a question.
2. Reply to a technical support ticket that is rude, vague, or both — in under 150 words, with a next step and a time commitment.
3. Write an incident update for three audiences (engineer, manager, customer) from the same facts.
4. Give a 5-minute demo with a beginning, a demonstration, and a decision.
5. Cut a 600-word draft to 300 without losing a fact.

## Weekly plan

| Week | Focus | Read (free) | Deliverable |
|---|---|---|---|
| **24** | Clear sentences, structure, audience | Google **Technical Writing One** (developers.google.com/tech-writing) | `A1` |
| **25** | Runbooks, ticket replies, error messages | Google **Technical Writing Two** · Stripe/Atlassian public status pages | `A2`, `Q1` |
| **26** | Incident comms, demos, the portfolio write-up | Google SRE Book ch. "Postmortem Culture" (sre.google) | `P1` |

## Method

- **Write before you research.** Draft the runbook from what you know, then look up the gaps. Looking up first produces documentation that reads like a manual; drafting first produces documentation that reads like help.
- **Read your work aloud.** Every sentence you stumble on, a customer will re-read twice.
- **One idea per sentence. One job per paragraph.** Non-negotiable for the whole programme.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 25 | W24 | W24 Sun | Rewrite a 400-word bloated doc to 200 words + one-page style rules for yourself |
| `A2` | Assignment | 25 | W25 | W25 Sun | 8 support ticket replies: 3 technical, 3 frustrated users, 2 "we can't do that" |
| `Q1` | Quiz | 20 | W25 | W25 Fri | 10 questions: identify the audience, fix the sentence, choose the next step |
| `P1` | Project | 30 | W24 | W26 Sun | **Documentation pack** for `datapeek` or `linkcheck`: README, runbook, troubleshooting guide, and a 90-second demo script |
| | | **100** | | | |

## Passing criteria

- ≥70/100, **and**
- `P1` passes the **stranger test**: someone who has never seen the project follows the README and runs it without asking you anything. (Ask a friend, a study group, or an online community — record their questions as evidence.)
- No reply in `A2` exceeds 150 words.

## Portfolio artefact

**Documentation pack** — the thing hiring managers actually read. A working repo with excellent docs outperforms a better repo with poor ones, every time.

## Semester 1 exit gate

After `FDE-140`, semester 1 is complete. You must be able to:

- [ ] Write and test Python programs of ~200 lines
- [ ] Solve medium pattern problems in 25 minutes
- [ ] Recover a broken Git repo without panic
- [ ] Explain the request/response cycle, and write a runbook for it
- [ ] Point to four repos on GitHub with READMEs that work

If any box is empty, take week 27 as a repair week and push semester 2 back by one week (the practicum has slack; the semesters do not).

## Next

`FDE-210 Web Fundamentals` — week 27.
