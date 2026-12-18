# 🚀 12-Hour Weekly FDE Roadmap & Daily Study Map

**Start:** Monday 23 November 2026
**Deadline:** hired as a Forward Deployed Engineer by **Tuesday 27 March 2029**
**Total:** 122 weeks × 12 h = **~1,464 focused hours**
**Profile:** complete beginner · broad FDE target · free resources only · remote from Nigeria · laptop + reliable internet · mixed learning style

---

## 0. How to use this file

1. Work **one phase at a time**. Each phase lists what to watch/read, what to build, and the exit gate you must pass before moving on.
2. **Every Sunday** open next week's section and queue the exact videos/articles you'll use. That 15-minute ritual removes daily decision fatigue.
3. **Log every session** (template at the end). The log is your proof of work and your interview story bank.
4. **Monthly checkpoints:** the last Sunday of every month you replace your normal review with a 90-minute self-assessment against the rubric in §16.
5. If you fall behind, **never cut Phase 5** (interview sprint). Cut optional depth in Phases 3–4 instead. The gate matters more than the syllabus.
6. Everything below is free. No paid course is required anywhere in this plan.

**Master progress tracker** (tick when the phase gate passes):

| Phase | Weeks | Dates | Hours | Theme | Gate passed |
|---|---|---|---|---|---|
| 0 | 1–4 | 23 Nov – 20 Dec 2026 | 48 | Setup & habit | ☐ |
| 1 | 5–28 | 21 Dec 2026 – 6 Jun 2027 | 288 | Programming foundations | ☐ |
| 2 | 29–54 | 7 Jun – 5 Dec 2027 | 312 | Full-stack delivery | ☐ |
| 3 | 55–78 | 6 Dec 2027 – 21 May 2028 | 288 | Deploy & operate | ☐ |
| 4 | 79–104 | 22 May – 19 Nov 2028 | 312 | Data & AI delivery | ☐ |
| 5 | 105–122 | 20 Nov 2028 – 25 Mar 2029 | 216 | Interview sprint | ☐ |

---

## 1. Destination: what "hired as an FDE" requires

By 27 March 2029 you should be able to do all of these **live, without notes**:

- Build a small full-stack feature end to end: database → API with auth and validation → UI → tests → deploy.
- Operate what you ship: logs, health checks, rollback plan, incident write-up.
- Build a data pipeline with validation and scheduling, and explain partitioning and idempotency.
- Build an LLM/RAG feature with a real evaluation set and guardrails, and explain why it fails when it does.
- Run a customer discovery conversation: map the workflow, constraints, stakeholders, success metrics; then scope an MVP and say what you will *not* build.
- Pass five interview formats: pair coding, take-home, system design, discovery/case study, behavioral.
- Tell 8–10 crisp stories about things you actually built for real users.

**Non-goals (explicitly out of scope):** hardware/field FDE roles (e.g. Anduril-style), roles needing security clearance, ML research, and deep distributed-systems theory. Broad software + AI + data FDE readiness is the target.

---

## 2. Assumptions baked into this plan

- Complete beginner: no prior coding. **You will feel slow for the first ~8 weeks. That is normal, not failure.**
- 12 hours/week, 48–52 h/month. You will miss some weeks; the plan has slack built in.
- Free resources only. Videos + docs + GitHub + free tiers.
- Remote roles from Nigeria (WAT, UTC+1). Comp and job strategy in §14.
- You skipped the math question, so this plan assumes **"rusty but willing."** Algorithms are taught as patterns with light theory — enough to pass practical screens, no competitive programming.
- **Every project should have a "customer"** — a real person or small business you build for (a friend's shop, a campus office, a nonprofit). Discovery notes + user feedback are what separate an FDE portfolio from a tutorial portfolio.

---

## 3. The weekly 12-hour template

| Day | Block | Minutes | Type | Output |
|---|---|---|---|---|
| Mon | 1.5 h | 90 | **Concept day** — new topic via video/reading | Notes + 5 flashcards |
| Tue | 1.5 h | 90 | **Guided practice** — follow along, then re-build unaided | Working exercise |
| Wed | 1.5 h | 90 | **Problem day** — DSA / SQL / debugging katas | Solved problems + pattern note |
| Thu | 1.5 h | 90 | **Project day** — one small feature or ticket | Commit |
| Fri | 1.5 h | 90 | **Consolidation** — weak spots, refactor, read code | Cleanup + weekly notes |
| Sat | 2.5 h | 150 | **Deep build** — the week's milestone | Tested feature + commit |
| Sun | 2 h | 120 | **Review & plan** — quiz, log, plan next week | Weekly log + queued resources |
| **Total** | | **720** | | |

> Anchor the weekday block to a fixed cue (right after breakfast / right after work). "Varies day to day" is fine for *when*, never for *whether*.

### 3.1 Daily maps (minute by minute)

**Monday — Concept day (90 min)**

| Minutes | Activity |
|---|---|
| 0–10 | Anki review (previous decks) |
| 10–15 | Open today's topic. Write down the one question you're answering today. |
| 15–65 | Watch/read the material. Pause and predict before each reveal. 1.25× speed max. |
| 65–80 | Close the tab. Recreate the key example/diagram from memory on paper. |
| 80–90 | Add 5–10 flashcards. Log the session. |

**Tuesday — Guided practice (90 min)**

| Minutes | Activity |
|---|---|
| 0–10 | Anki review |
| 10–15 | Open the exercise / tutorial chapter |
| 15–60 | Follow along, typing everything yourself (never copy-paste) |
| 60–85 | Close the video. Re-implement the same thing from scratch, then **modify** it (new input, extra feature) |
| 85–90 | Commit + log |

**Wednesday — Problem day (90 min)**

| Minutes | Activity |
|---|---|
| 0–10 | Anki review |
| 10–15 | Pick 1–2 problems from the current list (NeetCode / SQL / debugging kata) |
| 15–45 | Problem 1 — 20 min alone, then hints; write down *why* you were stuck |
| 45–75 | Problem 2 — same rules |
| 75–90 | Read the best solution. Write the **pattern** in one sentence (e.g. "two pointers on sorted array shrinks search space"). |

**Thursday — Project day (90 min)**

| Minutes | Activity |
|---|---|
| 0–10 | Anki review |
| 10–15 | Pick the next ticket from the project board (written last Sunday) |
| 15–80 | Build it. Timebox: if blocked >25 min, apply the debug protocol (§5). |
| 80–90 | Commit + update board + log |

**Friday — Consolidation (90 min)**

| Minutes | Activity |
|---|---|
| 0–10 | Anki review |
| 10–45 | Drill the weakest thing from this week (re-do an exercise without notes) |
| 45–75 | Read/refactor your own code, write docs, or review someone else's PR |
| 75–90 | Write weekly notes: what clicked, what didn't, what's next |

**Saturday — Deep build (150 min)**

| Minutes | Activity |
|---|---|
| 0–15 | Write the milestone's 3 acceptance criteria before touching code |
| 15–135 | Build |
| 135–150 | Test, commit, update README/changelog |

**Sunday — Review & plan (120 min)**

| Minutes | Activity |
|---|---|
| 0–30 | Self-quiz the week with no notes (concepts, commands, patterns) |
| 30–60 | Write the weekly log (§18 template) |
| 60–90 | Open next week's section, queue videos/articles, pick 2 problems, write Thu/Sat tickets |
| 90–120 | Community/reading: answer one question somewhere, read one article, 15 min build-in-public post |

*Last Sunday of each month:* replace minutes 0–90 with the rubric self-assessment (§16).

### 3.2 Phase adjustments to the template

| Phase | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| 0–1 | Course lecture | Course lab | Course exercises | Tiny scripts | Review | Course pset / mini project | Same + 15 min typing (first 8 weeks) |
| 2 | Backend/frontend concept | Tutorial chapter | SQL + DSA | Project feature | Refactor/tests | Project milestone | Same |
| 3 | Docker/cloud/IaC concept | Lab | DSA + system design reading | Ops task | Incident-drill notes | Deploy/infra milestone | Same |
| 4 | Data/AI concept | Notebook or lab | DSA + system design | Pipeline/AI feature | Evaluation review | Pipeline/RAG milestone | Same |
| 5 | See §11 interview sprint map | | | | | | |

**Minimum viable day:** if you only get 45 minutes, do Anki (10) + one problem or one small commit (35). Never zero.

### 3.3 Non-negotiables

- **Daily commit** (even a README typo). Green squares are accountability.
- **5 minutes of Anki** every study day.
- **Weekly log** every Sunday. No exceptions.
- **One public artifact every two weeks** (repo update, post, demo GIF).
- **Monthly rubric** on the last Sunday.

---

## 4. How to study (so the hours actually stick)

**Active recall over re-watching.** Watching a video twice feels productive and teaches almost nothing. After each video, close it and rebuild the example from memory.

**Feynman check.** At the end of Monday, explain the topic out loud in plain English to an imaginary junior. If you stumble, that's the gap to review Friday.

**Spaced repetition.** One Anki deck per phase: `Python`, `SQL`, `HTTP/API`, `Docker/Cloud`, `DSA patterns`, `LLM/RAG`. 5–10 new cards per session, never more.

**Debug protocol** (use for every error, forever):
1. Read the error **bottom-up**, out loud.
2. Reproduce it minimally.
3. Print/inspect the actual values, don't guess.
4. Bisect: comment out half, test, repeat.
5. Search the exact error text (no paraphrase) on the docs/Stack Overflow.
6. Rubber-duck it.
7. Only then ask an AI — with the code, the error, and what you already tried.

**AI rules for a beginner:**
- No copy-paste before a genuine attempt.
- Ask for a *hint* or an *explanation*, not the answer.
- Always run and explain the code you accept, line by line.
- Log anything you learned from AI in your notes — otherwise it evaporates.

**Stuck >30 minutes?** Switch to a different task for the rest of the block. Return next session with fresh eyes. Do not burn a whole Saturday on one bug in Phase 1.

**Note template (per topic):**
```
Topic:
One-sentence definition:
Why it exists / what problem it solves:
Smallest working example:
Gotcha I hit:
How I'd explain it to a customer:
```

---

## 5. Phase 0 — Setup & habit (Weeks 1–4 · Nov 23 – Dec 20, 2026)

Goal: tooling works, the 12-hour rhythm exists, and you've written your first code.

### Week 1 — Install and commit
- Install: VS Code, Python 3.12+, Git, a terminal you're comfortable with.
- Create a GitHub account. Repo `hello-world` with a README that states your goal and deadline.
- 10 min/day typing practice on [keybr.com](https://keybr.com).
- Watch: **CS50 Lecture 0 (Scratch)** in two sittings — [cs50.harvard.edu/x](https://cs50.harvard.edu/x/) (free on edX audit) or the [CS50 YouTube channel](https://www.youtube.com/@cs50).
- Build: 3 Scratch programs (a game, a story, a calculator).
- **Deliverable:** profile README, `hello-world` repo, environment check script that prints your Python/Git versions.

### Week 2 — First Python
- Watch: freeCodeCamp's **Python for Beginners** (Mosh, ~6 h) split across Mon/Tue/Thu — [youtube.com/@freecodecamp](https://www.youtube.com/@freecodecamp).
- Build: 5 tiny scripts (temperature converter, tip calculator, number guessing game, password generator, dice roller).
- **Deliverable:** `python-basics` repo with all 5 scripts and a README.

### Week 3 — Python properly
- Watch: **CS50P Weeks 0–2** (functions, conditionals, loops) — [cs50.harvard.edu/python](https://cs50.harvard.edu/python/).
- Build: 5 more scripts; start your Python Anki deck.
- **Deliverable:** 10 scripts total, each runnable from the command line.

### Week 4 — CLI + Git
- Watch: **MIT Missing Semester Lectures 1–2** (shell, scripting) — [missing.csail.mit.edu](https://missing.csail.mit.edu/).
- Watch: freeCodeCamp **Git and GitHub for Beginners** (~1 h).
- Practise: branch, commit, merge, open a PR against your own repo.
- **Deliverable:** 10-script repo with a proper README; first 4-week retrospective in the log.

**Gate 0:** tools installed, 10 scripts committed, you can create a branch and open a PR without looking it up.

---

## 6. Phase 1 — Programming foundations (Weeks 5–28 · Dec 21, 2026 – Jun 6, 2027)

Goal: you can write, test, and debug small programs in Python, understand the web basics, and have started algorithmic thinking.

### Month-by-month

| Month | Weeks | Focus | Watch / read | Build |
|---|---|---|---|---|
| 1 | 5–8 | C & memory | CS50x Lectures 1–2 (C, arrays) + shorts + labs | 2 C programs + notes |
| 2 | 9–12 | Algorithms & data structures | CS50x Lectures 3–5 (algorithms, memory, data structures) | CS50 psets; complexity notes |
| 3 | 13–16 | Python fluency | CS50P Weeks 0–3 (functions, conditionals, loops, exceptions) | 10 test-driven exercises |
| 4 | 17–20 | Tests, files, libraries | CS50P Weeks 4–6 (libraries, unit tests, file I/O) | CLI tool (expense tracker with SQLite) + pytest |
| 5 | 21–24 | OOP, regex + the web | CS50P Weeks 7–9 + final project; freeCodeCamp Responsive Web Design (HTML/CSS) | Static personal site |
| 6 | 25–28 | JavaScript + DSA start | freeCodeCamp JS course / [javascript.info](https://javascript.info/); [MDN](https://developer.mozilla.org/en-US/docs/Learn); NeetCode roadmap (arrays & hashing, two pointers) | Interactive app using a public API, deployed on GitHub Pages; 15 easy problems |

**DSA cadence:** starts Week 25 on Wednesdays — 1 problem/week, rising to 2/week. Use the [NeetCode roadmap](https://neetcode.io/roadmap) order. Always write the pattern down, not just the code.

**What to actually watch (Phase 1, in order):**
1. [CS50x](https://cs50.harvard.edu/x/) — Lectures 0–5 (skip the later weeks; CS50P covers Python/web better for this path).
2. [CS50P](https://cs50.harvard.edu/python/) — all 10 weeks + final project.
3. freeCodeCamp **Responsive Web Design** certification — [freecodecamp.org/learn](https://www.freecodecamp.org/learn/).
4. freeCodeCamp **JavaScript Algorithms and Data Structures** (first half) or javascript.info chapters 1–11.
5. [NeetCode](https://neetcode.io/) videos for each problem you miss.

**Recommended reference (free online book):** *Automate the Boring Stuff with Python* — use it when a script feels fiddly.

**Weekly rhythm:** Mon lecture → Tue lab → Wed exercises → Thu script → Fri cleanup → Sat pset/project → Sun review.

**Gate 1 (Week 28):** from a blank file, build a 100-line Python CLI with input validation and 5 passing tests; explain Git branch/merge; a deployed static site; 15 DSA easies solved and documented.

**Common trap:** tutorial hell. From Week 17 onward, **every week must end with code you wrote without a tutorial open.**

---

## 7. Phase 2 — Full-stack delivery (Weeks 29–54 · Jun 7 – Dec 5, 2027)

Goal: one real full-stack application with database, API, auth, tests, and a UI — the backbone of your portfolio.

### Month-by-month

| Month | Weeks | Focus | Watch / read | Build (OpsBoard — a customer support ticket tracker) |
|---|---|---|---|---|
| 7 | 29–32 | SQL & data modelling | [CS50 SQL](https://cs50.harvard.edu/sql/) Weeks 0–2 or [SQLBolt](https://sqlbolt.com/) + [pgexercises](https://pgexercises.com/) | Postgres in Docker; 6-table schema; 30 queries in a repo |
| 8 | 33–36 | HTTP & APIs | [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP); [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) | API v0: CRUD endpoints, Pydantic validation, OpenAPI docs |
| 9 | 37–40 | Auth & hardening | FastAPI security tutorial; [pytest docs](https://docs.pytest.org/) | JWT auth, roles, error handling, structured logging, 80% test coverage |
| 10 | 41–44 | React | [react.dev/learn](https://react.dev/learn); [TypeScript handbook](https://www.typescriptlang.org/docs/handbook/intro.html) | Ticket list/detail/create screens; typed API client |
| 11 | 45–48 | Integration | React forms + fetch patterns; loading/error states | End-to-end flow: log in → create ticket → update status → comment |
| 12 | 49–52 | Quality & CI | [GitHub Actions docs](https://docs.github.com/en/actions) | Lint + test + typecheck CI; architecture diagram; ADR; runbook v1 |
| — | 53–54 | Buffer | — | Portfolio polish, demo GIF, README, catch-up |

**DSA:** Wednesdays continue — 1–2 problems/week. Target ~50 total by Week 54 (the NeetCode 75 subset).
**Customer element:** find one real person/team with a messy support process (a small business, a student org). Run a 30-minute discovery conversation in Week 31, write the problem brief, and show them the demo in Week 52.

**Key free resources:**
- [Full Stack Open](https://fullstackopen.com/en/) — use it selectively for React/Node patterns when the docs aren't enough.
- [The Odin Project](https://www.theodinproject.com/) — reference for Git/JS gaps.
- [Hoppscotch](https://hoppscotch.io/) or Postman free tier for API testing.

**Gate 2 (Week 54):** OpsBoard runs with one command; CI is green; 80%+ coverage on core flows; a 15-minute demo you can give without slides; one page of discovery notes from a real user.

---

## 8. Phase 3 — Deploy & operate (Weeks 55–78 · Dec 6, 2027 – May 21, 2028)

Goal: you can put software in front of users and keep it alive. This is the phase most self-taught developers skip — and it's exactly what FDE interviews probe.

| Month | Weeks | Focus | Watch / read | Build |
|---|---|---|---|---|
| 13 | 55–58 | Containers | [Docker Get Started](https://docs.docker.com/get-started/); TechWorld with Nana's Docker course on [YouTube](https://www.youtube.com/@TechWorldwithNana) | Multi-stage Dockerfile; compose for API + Postgres |
| 14 | 59–62 | CI/CD & first deploy | GitHub Actions docs; [Render free tier](https://render.com/docs/free) + [Neon](https://neon.tech/docs) | Public staging URL; secrets in env vars; health check endpoint |
| 15 | 63–66 | Cloud fundamentals | AWS Cloud Practitioner Essentials (free on [AWS Skill Builder](https://aws.amazon.com/training/digital/)); AWS Well-Architected pillars | One-page architecture + cost notes; map your app to the 6 pillars |
| 16 | 67–70 | Infrastructure as code | [Terraform tutorials](https://developer.hashicorp.com/terraform/tutorials) | Reproducible deploy from scratch (Cloudflare or Render provider) |
| 17 | 71–74 | Observability & incidents | Structured logging; [UptimeRobot](https://uptimerobot.com/) free tier | JSON logs with request IDs; dashboard; runbook; **incident drill + RCA doc** |
| 18 | 75–78 | Security | [OWASP Top 10](https://owasp.org/www-project-top-ten/) | Threat model; rate limiting; secrets handling; Dependabot on; fixes merged |

**System design reading starts Week 71:** one hour per week from the [System Design Primer](https://github.com/donnemartin/system-design-primer) — load balancing, caching, queues, databases.
**Applications start Week 75 (June 2028):** 3 per week to *adjacent* roles — junior backend, support engineer, implementation/solutions engineer, technical support with code. Interviewing is a skill; start practising it while you're still building.

**Gate 3:** app live at a public URL; rebuildable from Terraform in under 60 minutes; runbook + one incident RCA written; threat model with mitigations merged.

---

## 9. Phase 4 — Data & AI delivery (Weeks 79–104 · May 22 – Nov 19, 2028)

Goal: the data-pipeline and LLM-deployment skills that distinguish modern FDE roles.

| Month | Weeks | Focus | Watch / read | Build |
|---|---|---|---|---|
| 19 | 79–82 | Data pipelines | [pandas docs](https://pandas.pydata.org/docs/); [Pydantic](https://docs.pydantic.dev/); [DuckDB](https://duckdb.org/docs/) | CSV → Postgres ingestion with validation; data quality report |
| 20 | 83–86 | Orchestration | [Airflow tutorial](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/) (run locally via Docker); Astronomer's free Airflow Fundamentals course | DAG for the pipeline; idempotency + backfill plan |
| 21 | 87–90 | Distributed basics | [Spark quick start](https://spark.apache.org/docs/latest/quick-start.html); [Delta Lake docs](https://docs.delta.io/latest/index.html) | One local Spark job on a real dataset; partitioning/caching notes |
| 22 | 91–94 | LLM foundations | [Hugging Face LLM course](https://huggingface.co/learn/llm-course) units 1–4; [DeepLearning.AI short courses](https://www.deeplearning.ai/short-courses/) (free); prompt engineering | Summarizer/classifier running locally via [Ollama](https://ollama.com/) |
| 23 | 95–98 | RAG | [sentence-transformers](https://www.sbert.net/) docs; [pgvector](https://github.com/pgvector/pgvector); chunking/retrieval patterns | RAG assistant over your own docs; **50-question eval set** with a scored baseline |
| 24 | 99–102 | Agents, evals, guardrails | [LangChain docs](https://python.langchain.com/docs/introduction/); [OpenAI cookbook](https://github.com/openai/openai-cookbook) | Tool-calling workflow; refusal rules; failure taxonomy; monitoring plan |
| — | 103–104 | Capstone integration | — | Merge OpsBoard + pipeline + RAG into **Customer Operations Copilot** (§12) |

**DSA:** maintenance only — 1 problem/week, plus system design reading on Wednesdays.
**Main FDE applications open Week 91 (Sept 2028):** 5/week, targeted (§14). Offers rarely arrive in under 6–10 weeks, so this timing is what makes the March 2029 deadline believable. Keep the adjacent-role pipeline running too.

**Gate 4:** pipeline with validation + scheduling; RAG feature with an eval score you can explain; capstone demo runs end to end; 2 mock interviews completed.

---

## 10. Phase 5 — Interview sprint & applications (Weeks 105–122 · Nov 20, 2028 – Mar 25, 2029)

Goal: convert skill into offers. This phase is scheduled like a job: 12 h/week of interview reps and pipeline.

### Week-by-week

| Week | Dates | Focus | Deliverable |
|---|---|---|---|
| 105 | Nov 20–26 | Resume v1, LinkedIn, story bank | 1-page resume; 8 STAR stories written |
| 106 | Nov 27–Dec 3 | DSA sprint + system design #1 | 10 timed problems; design doc: URL shortener with customer constraints |
| 107 | Dec 4–10 | Discovery/case mock + system design #2 | Case notes; design: multi-tenant SaaS with audit logs |
| 108 | Dec 11–17 | Take-home simulation weekend | Ship a 6-hour take-home with tests + README |
| 109 | Dec 18–24 | Capstone case study + demo video | 1-page case study; 5-min demo video |
| 110 | Dec 25–31 | Behavioral mocks + referral outreach | 10 referral messages; mock #3 |
| 111 | Jan 1–7 | Full mock loop | 2 mocks + written feedback fixes |
| 112 | Jan 8–14 | Weak-area remediation + applications | 5 applications; weakest topic drilled |
| 113–120 | Jan 15 – Mar 11 | **Real interviews** + continuous pipeline | 10 applications/week; daily 60-min prep |
| 121–122 | Mar 12–25 | Negotiation, offers, decision | Offer or signed contract by 27 Mar |

### Interview-sprint daily map (replaces the normal template)

| Day | Minutes | Activity |
|---|---|---|
| Mon | 90 | 30 min DSA review + 60 min timed problem set |
| Tue | 90 | 30 min system design reading + 60 min design out loud on paper |
| Wed | 90 | 2 timed DSA problems (25 min each) + review |
| Thu | 90 | Behavioral stories rehearsal + 1 mock with a friend/community |
| Fri | 90 | Applications, follow-ups, referral messages |
| Sat | 150 | Full mock loop (2 h) + written review (30 min) |
| Sun | 120 | Metrics review + plan; update story bank and weak-area list |

### Weekly pipeline metrics (track in a spreadsheet)

| Week | Applications | Responses | Interviews | Mocks | Offers |
|---|---|---|---|---|---|
| 105 | | | | | |
| … | | | | | |

**Realistic rule:** 5 applications/week from Sept 2028 + 10/week from Jan 2029 ≈ 100+ applications. That volume, not luck, is what produces the March offer.

**Contingency if no FDE offer by Feb 2029:** accept a strong adjacent role (solutions/implementation/deployment engineer) and keep the FDE search running. "Hired by March 2029" is the goal; the title can be one step away.

---

## 11. Interview playbook

### Formats you will face (and what they test)

| Format | What it tests | How this plan prepares you |
|---|---|---|
| Pair coding + tests | Correctness, code quality, debugging, test habits | Thu/Sat build habit; tests written from Phase 1 |
| Take-home | Scope judgment, structure, README, tests | Every project has a README + tests; Week 108 simulation |
| System design | Tradeoffs under customer constraints | Phase 3 deploy work + Phase 4–5 design reps |
| Discovery / case study | Clarifying questions, scoping, metrics, risk | Real "customer" conversations in Phases 2–4 |
| Behavioral | Ownership, ambiguity, communication, conflict | Weekly log + story bank |
| AI deployment case | RAG, evals, failure modes, guardrails | Phase 4 eval harness + failure taxonomy |

### Mock cadence
- Phase 3: 1 mock/month (any format).
- Phase 4: 2 mocks/month.
- Phase 5: 2 mocks/week minimum.

Mocks can be free: r/leetcode, Discord communities, freeCodeCamp Discord, peers, or Pramp-style free peer mocks. Record yourself; watch it back.

### Story bank template (8 stories)
For each: **Situation → Task → Action → Result (with a number) → What I'd do differently.**
1. Hardest bug you fixed.
2. A scope you cut and why.
3. A stakeholder who disagreed with you.
4. A deadline you almost missed.
5. A production incident (or near miss).
6. Something you learned fast under pressure.
7. A time you said no to a customer.
8. A measurable outcome you drove.

### Take-home rules
Timebox to the stated hours. Ship: working code, tests, README with run instructions, a short "tradeoffs and what I'd do with more time" section. Do **not** gold-plate.

### Live-coding checklist
Clarify input/output first → state the brute force → optimise → write tests → code → run → explain complexity. Talk the whole time; silence reads as uncertainty.

---

## 12. Portfolio & capstone

**Portfolio rule:** 4 artefacts, not 20 toy apps. Each must have: problem brief, design doc, working code + tests, deployment notes, and a short case study.

| # | Artefact | Phase | Proves |
|---|---|---|---|
| 1 | 10-script Python repo + static site | 0–1 | Fundamentals, Git habit |
| 2 | **OpsBoard** full-stack app | 2–3 | API, DB, UI, auth, tests, CI, deploy, ops |
| 3 | **Data pipeline** with validation + DAG | 4 | Data engineering, orchestration |
| 4 | **RAG assistant** with eval harness | 4 | LLM deployment, evaluation, safety |

### Capstone: "Customer Operations Copilot"
One system that ingests operational data, runs quality checks, exposes a ticket workflow, and answers questions with citations and audit logs.

**Acceptance criteria:**
- Discovery brief with stakeholders, constraints, success metrics, and explicit non-goals.
- Postgres schema + migrations; seeds; data-quality checks.
- FastAPI backend with auth, RBAC, validation, tests, CI.
- React + TypeScript UI for the core workflow.
- Docker + Terraform + one-command deploy; health checks; logs.
- RAG module with a 50-question eval set, a baseline score, guardrails, and a monitoring plan.
- Runbook + one incident RCA.
- 5-minute demo video + 1-page case study.

**Definition of done:** a stranger can clone the repo, follow the README, and have it running in under 30 minutes.

---

## 13. Portfolio → interview mapping

Rehearse the connection between what you built and what they ask:

| They ask | You show |
|---|---|
| "Tell me about a complex delivery" | Capstone: scope → design → build → deploy → adoption |
| "How do you handle ambiguity?" | Discovery notes where requirements were vague and you scoped an MVP |
| "Debug production issue" | Incident RCA from Phase 3 |
| "AI reliability" | Eval set, failure taxonomy, guardrails, refusal rules |
| "Work with a customer" | Discovery conversation + demo + feedback loop |

---

## 14. Remote-from-Nigeria job strategy

**Reality check:** Palantir/OpenAI/Anthropic FDE roles are mostly US/London-based with heavy travel; direct remote hiring from Nigeria is rare. Your highest-probability path is (a) remote-first startups and (b) FDE-adjacent titles, then lateral moves.

**Where to apply (free):**
- [Wellfound](https://wellfound.com/), [RemoteOK](https://remoteok.com/), [Himalayas](https://himalayas.app/), [We Work Remotely](https://weworkremotely.com/), [Remotive](https://remotive.com/)
- Companies hiring via Deel/Remote.com — search their employer directories
- AI data/expert-work platforms as paid stepping stones: [Mercor](https://www.mercor.com/), [Outlier](https://outlier.ai/), Turing, Scale AI
- Local/regional: Paystack, Flutterwave, Moniepoint, Kuda — look for *solutions engineer*, *implementation engineer*, *technical account engineer*, *integration engineer*
- [Andela](https://www.andela.com/) talent network

**Titles to search:** Forward Deployed Engineer, Forward Deployed Software Engineer, Deployment Engineer, Solutions Engineer (coding-heavy), Implementation Engineer, Technical Solutions Engineer, Customer Engineer.

**Positioning:**
- Headline: "Customer-facing engineer — full-stack delivery, production deployments, AI integration."
- Pin the capstone repo and demo video.
- 2 posts/week on LinkedIn/X about what you built and the tradeoff you made. Build in public from Phase 2.
- 5 cold DMs/week from Sept 2028, each with a link to one artefact and one specific question.

**Timezone:** WAT (UTC+1) overlaps all of Europe and US East mornings — say this explicitly in applications.

**Payments:** Deel, Wise, Payoneer. Ask about contractor vs employee structure early.

**Comp ladder (approximate, remote):** junior/adjacent 2028–29: $1.5–4k/month; mid-level FDE: $4–8k/month; US-based FDE: $120–200k+ base (per the salary table in the repo README). Local Nigerian roles pay in naira and are best used as experience, not the destination.

**Communities:** freeCodeCamp Discord, Python Nigeria, ForLoop Africa, DevCareer, local hackathons (free, portfolio fuel).

---

## 15. Free resource index

| Skill | Resource | Link | Phase | Approx hours |
|---|---|---|---|---|
| CS fundamentals | Harvard CS50x | [cs50.harvard.edu/x](https://cs50.harvard.edu/x/) | 0–1 | 60–80 |
| Python | Harvard CS50P | [cs50.harvard.edu/python](https://cs50.harvard.edu/python/) | 1 | 60–70 |
| Python (video) | freeCodeCamp / Mosh | [youtube.com/@freecodecamp](https://www.youtube.com/@freecodecamp) | 0–1 | 6 |
| Shell & tools | MIT Missing Semester | [missing.csail.mit.edu](https://missing.csail.mit.edu/) | 0 | 6 |
| Git | freeCodeCamp Git course | YouTube (search "Git and GitHub for Beginners") | 0 | 2 |
| HTML/CSS | freeCodeCamp Responsive Web Design | [freecodecamp.org/learn](https://www.freecodecamp.org/learn/) | 1 | 25 |
| JavaScript | javascript.info | [javascript.info](https://javascript.info/) | 1 | 30 |
| Web platform | MDN Learn | [developer.mozilla.org](https://developer.mozilla.org/en-US/docs/Learn) | 1–2 | reference |
| SQL | CS50 SQL / SQLBolt / pgexercises | [cs50.harvard.edu/sql](https://cs50.harvard.edu/sql/) | 2 | 30 |
| Backend | FastAPI tutorial | [fastapi.tiangolo.com](https://fastapi.tiangolo.com/tutorial/) | 2 | 20 |
| Testing | pytest docs | [docs.pytest.org](https://docs.pytest.org/) | 2 | 8 |
| Frontend | React Learn | [react.dev/learn](https://react.dev/learn) | 2 | 20 |
| TypeScript | TS Handbook | [typescriptlang.org](https://www.typescriptlang.org/docs/handbook/intro.html) | 2 | 12 |
| Full-stack patterns | Full Stack Open | [fullstackopen.com](https://fullstackopen.com/en/) | 2 | selective |
| Containers | Docker Get Started + TechWorld with Nana | [docs.docker.com](https://docs.docker.com/get-started/) | 3 | 12 |
| CI/CD | GitHub Actions docs | [docs.github.com/actions](https://docs.github.com/en/actions) | 2–3 | 8 |
| Cloud | AWS Skill Builder (free digital) | [aws.amazon.com/training/digital](https://aws.amazon.com/training/digital/) | 3 | 12 |
| IaC | HashiCorp Terraform tutorials | [developer.hashicorp.com/terraform/tutorials](https://developer.hashicorp.com/terraform/tutorials) | 3 | 12 |
| Security | OWASP Top 10 | [owasp.org](https://owasp.org/www-project-top-ten/) | 3 | 6 |
| System design | System Design Primer | [GitHub](https://github.com/donnemartin/system-design-primer) | 3–5 | 25 |
| Data | pandas + DuckDB docs | [pandas.pydata.org](https://pandas.pydata.org/docs/) | 4 | 15 |
| Orchestration | Airflow tutorial | [airflow.apache.org](https://airflow.apache.org/docs/apache-airflow/stable/tutorial/) | 4 | 12 |
| Distributed | Spark quick start | [spark.apache.org](https://spark.apache.org/docs/latest/quick-start.html) | 4 | 10 |
| Lakehouse | Delta Lake docs | [docs.delta.io](https://docs.delta.io/latest/index.html) | 4 | 4 |
| LLM basics | Hugging Face LLM course | [huggingface.co/learn](https://huggingface.co/learn/llm-course) | 4 | 20 |
| AI short courses | DeepLearning.AI | [deeplearning.ai/short-courses](https://www.deeplearning.ai/short-courses/) | 4 | 10 |
| RAG | LangChain docs + pgvector | [python.langchain.com](https://python.langchain.com/docs/introduction/) | 4 | 15 |
| Local LLMs | Ollama | [ollama.com](https://ollama.com/) | 4 | 3 |
| DSA | NeetCode roadmap | [neetcode.io/roadmap](https://neetcode.io/roadmap) | 1–5 | 120 |
| Interview prep | Tech Interview Handbook | [GitHub](https://github.com/yangshun/tech-interview-handbook) | 5 | 15 |
| Flashcards | Anki | [apps.ankiweb.net](https://apps.ankiweb.net/) | all | 5 min/day |
| Notes | Obsidian | [obsidian.md](https://obsidian.md/) | all | — |
| Typing | keybr | [keybr.com](https://keybr.com) | 0 | 10 min/day |
| Free hosting | Render / Neon / Cloudflare Pages | [render.com/docs/free](https://render.com/docs/free) | 3 | — |

**Free-tier caution (Nigeria):** avoid anything that requires a credit card unless you're sure. Render + Neon + Cloudflare Pages + GitHub Actions cover Phase 3 without one. [GitHub Codespaces](https://github.com/features/codespaces) has a free monthly quota and can rescue you if your laptop dies.

---

## 16. Monthly rubric (score 1 / 3 / 5)

| Dimension | 1 (early) | 3 (job-ready) | 5 (strong) | Evidence |
|---|---|---|---|---|
| End-to-end delivery | Small scripts | Ships an MVP with docs | Ships and iterates under constraints | Deployed URL + README |
| Code quality | Works sometimes | Tests, lint, clear structure | Strong abstractions, reviewed code | CI + coverage |
| Systems thinking | Knows components | Explains tradeoffs | Designs phased rollout + ops | Design doc |
| Data & AI | Basic SQL | Pipeline with checks | Distributed or LLM system with evals | Eval report |
| Security | Knows risks | Applies OWASP fixes | Threat models, least privilege | Threat model |
| Customer communication | Writes notes | Runs discovery, clarifies scope | Drives stakeholders and adoption | Discovery notes + demo |

**Target trajectory:** score 1 on most dimensions through Phase 1, 2–3 by Phase 2, 3–4 by Phase 3, 4–5 in Phase 4–5.

**Checkpoint dates (last Sunday of the month):** 27 Dec 2026, 31 Jan 2027, 28 Feb 2027, 28 Mar 2027, 25 Apr 2027, 30 May 2027, 27 Jun 2027, 25 Jul 2027, 29 Aug 2027, 26 Sep 2027, 31 Oct 2027, 28 Nov 2027, 26 Dec 2027, 30 Jan 2028, 27 Feb 2028, 26 Mar 2028, 30 Apr 2028, 28 May 2028, 25 Jun 2028, 30 Jul 2028, 27 Aug 2028, 24 Sep 2028, 29 Oct 2028, 26 Nov 2028, 31 Dec 2028, 28 Jan 2029, 25 Feb 2029, 25 Mar 2029.

If a dimension scores 1 for two checkpoints in a row, spend the next month's Friday blocks on it.

---

## 17. Failure modes & recovery

| Failure | Warning sign | Fix |
|---|---|---|
| Missed week | 0 sessions for 7 days | Restart Monday; do the Week's *gate* task only; don't "make up" all 12 hours |
| Tutorial hell | You can't build without a video | Next 2 weeks: project-first only, docs as reference |
| Burnout | Dread before sessions, declining commits | Take one deliberate 12-hour off-week (plan already has buffer weeks); sleep first |
| Plateau | Same topics, no new output | Ship something small to a real user this month |
| Endless perfectionism | Refactoring instead of shipping | Timebox features; demo ugly-but-working |
| Power/internet outage | Lost sessions | Download videos in advance; docs offline; Anki + reading on phone; Codespaces when the laptop is the problem |
| Interview rejection | 5+ rejections, no feedback | Ask for feedback; audit recordings; fix one weakness per cycle |
| Comparison | Watching others' progress | Track only your own weekly metrics and gate checklist |

**Deload policy:** every 8th week, drop Saturday to 90 minutes and use the extra hour for rest. The plan's buffer weeks (53–54, 103–104) absorb slippage.

---

## 18. Templates

### Weekly log
```
Week #:            Dates:
Hours actual:      Gate task done? Y/N
Built:
Learned:
Stuck on:
Fixed:
Public artifact:
Next week's 3 priorities:
```

### Repo structure (reuse for every project)
```
project/
  README.md          # what, why, how to run, tradeoffs
  docs/design.md     # architecture + decisions
  docs/discovery.md  # customer notes, constraints, metrics
  tests/
  .github/workflows/ # CI
  Dockerfile
  infra/             # terraform
```

### Commit convention
`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:` — one sentence, present tense.

---

## 19. This week (23–29 November 2026)

- [ ] Install VS Code, Python 3.12, Git; verify versions in the terminal.
- [ ] Create GitHub account + profile README stating the goal and 27 Mar 2029 deadline.
- [ ] Create `hello-world` repo; make the first commit.
- [ ] Start keybr typing practice (10 min/day).
- [ ] Watch CS50 Lecture 0 (in two sittings) and build 1 Scratch program.
- [ ] Create the weekly log doc and Anki deck.
- [ ] Book the 7 study blocks in your calendar (Mon–Fri 90 min, Sat 150, Sun 120).
- [ ] Write your "why" in one sentence and pin it above your desk.

---

*Built from the FDE role research in [README.md](README.md). Adjust dates if life happens — protect the gates, not the calendar.*
