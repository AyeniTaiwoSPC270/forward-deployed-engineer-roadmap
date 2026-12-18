# Capstone: Forward Deployed Engagement

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 5 (120 hours) |
| **Weeks** | 105–114 · 20 Nov 2028 – 28 Jan 2029 |
| **Prerequisites** | All Semesters 1–4 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |

## Why this course exists

This is the artefact you will actually talk about in interviews. Not a course project — an engagement: a real user with a real problem, a discovery, a scoped build, a live deployment, a measured outcome, a handover, and a written account of the decisions you made. The capstone exists to prove, in one piece of work, that you can do the job you are applying for.

## The project

**"Customer Operations Copilot"** — an AI-assisted support operations product for one real or realistic customer, built on everything you have made so far:

| Layer | Comes from | What it provides |
|---|---|---|
| Pipeline | FDE-410 `ticket-pipeline` | Tickets, history, quality-tested data |
| API | FDE-230 `opsboard-api` | Auth, roles, tickets, endpoints |
| UI | FDE-220 `opsboard-web` | The screen the agent uses |
| AI | FDE-420 `ticket-ai` | Classification, extraction, summaries |
| Retrieval | FDE-430 `support-copilot-retrieval` | Answers grounded in support docs, with citations |
| Ops | FDE-320/330/340/360 | Deploy, observe, secure, support |

You are not building six new things; you are making six things into one product and proving it works for a person.

## Learning outcomes

1. Run an engagement end to end with a real user in the loop.
2. Make and document architectural decisions with trade-offs, not preferences.
3. Integrate independently-built components into one coherent system.
4. Measure the outcome against a baseline you established at the start.
5. Write the engagement narrative: problem, approach, decisions, results, limits.
6. Present it to a technical and a non-technical audience without changing the story.

## Weekly plan

| Week | Focus | Deliverable |
|---|---|---|
| **105** | User selection, discovery, baseline measurement | — |
| **106** | Engagement charter: problem, user, scope, metric, risks | `A1` |
| **107–108** | Integration: unify pipeline → API → UI; single deploy | `A2` |
| **109–110** | AI layer integrated; eval suite runs in CI | `A3` |
| **111** | Hardening + observability + security review | `Q1` |
| **112–113** | Real usage period: get 5+ real sessions with the user, log everything | — |
| **114** | Writeup, demo, handover, defence | `P1` |

**Minimum requirement:** at least **5 real usage sessions** with an actual person (a peer, a friend, a colleague, a community member — anyone who is not you). Without real use, the capstone is a demo, and it does not pass.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 10 | W105 | W106 Sun | Engagement charter: user, problem, current workflow, baseline numbers, success metric, scope, non-goals, risks |
| `A2` | Assignment | 10 | W107 | W108 Sun | Integration report: architecture diagram, decisions with trade-offs, what broke when joining the pieces |
| `A3` | Assignment | 10 | W109 | W110 Sun | AI layer report: eval results, failure taxonomy, cost, fallback behaviour, what you chose not to build |
| `Q1` | Quiz | 10 | W111 | W111 Fri | 10 questions drawn from the capstone: architecture, trade-offs, evaluation, handover |
| `P1` | Project | 60 | W105 | W114 Sun | **The engagement** — live product, real usage, value report, handover pack, writeup, 20-min defence |
| | | **100** | | | |

### `P1` rubric (60 points)

| Criterion | Pts |
|---|---|
| Real user, real problem, evidenced discovery | 10 |
| Live, deployed, working product on real data | 12 |
| AI feature grounded, evaluated, cited, degrades gracefully | 10 |
| Measured outcome vs. the baseline you set in week 106 | 10 |
| Handover pack: runbook, docs, known issues, next slice | 8 |
| Writeup + defence: honest, specific, survives hard questions | 10 |

## Passing criteria

- ≥70/100, **and**
- the product is live and the URL/instructions in the README work, **and**
- ≥5 documented real usage sessions with quotes or observations, **and**
- the value report states the metric before and after, including if it did not move, **and**
- you can name three things that are still wrong with it, unprompted.

## Portfolio artefact

**The capstone** — the headline of the portfolio and the centre of every interview conversation. Everything else exists to make this credible.

## Integrity

- Customer data used with permission only; anonymise anything public.
- AI use is allowed and expected — but every AI-assisted component is something you can explain line by line.
- Do not fabricate usage sessions, quotes or metrics. This is the one way to fail the course outright.

## Next

`FDE-495 Interview Practicum` — week 115.
