# Build index

**22/42 courses have a book.** 3,100 pages built across books, lab manuals, exam papers and answer books; 143 slides.

Every course in the map is listed, including the ones not yet written, so the gap is visible rather than guessed. Regenerate with `python tools/build.py --all`, `python tools/build_slides.py`, then `python tools/make_index.py`.

| Code | Course | Term | Weeks | Book | Labs | Exam | Answers | Deck | Status |
|---|---|---|---|---|---|---|---|---|---|
| `FDE-100` | Introduction to Forward Deployed Engineering | 1 | 1–3 | 70 | 21 | 6 | 14 | 19 | written |
| `FDE-105` | Tools of the Trade: Unix, Git, Editors | 1 | 4–6 | 92 | 24 | 6 | 11 | 20 | written |
| `FDE-110` | Computing Foundations: hardware, OS, networks, web | 1 | 4–8 | 110 | 27 | 6 | 10 | 20 | written |
| `FDE-120` | Programming I: Python | 1 | 6–14 | 122 | 44 | 7 | 10 | 20 | written |
| `FDE-130` | Programming II: Data Structures & Algorithms | 1 | 14–20 | 112 | 52 | 7 | 12 | 20 | written |
| `FDE-140` | Mathematics I: discrete maths and complexity | 1 | 8–20 | 103 | 30 | 6 | 11 | 22 | written |
| `FDE-200` | Web Fundamentals: HTML, CSS, JavaScript | 2 | 21–26 | 112 | 30 | 6 | 11 | 22 | written |
| `FDE-205` | TypeScript in Depth | 2 | 24–27 | 101 | 28 | 7 | 13 | — | written |
| `FDE-210` | Frontend Engineering: React | 2 | 27–33 | 123 | 17 | 6 | 10 | — | written |
| `FDE-215` | Backend Engineering: FastAPI | 2 | 30–37 | 120 | 26 | 7 | 15 | — | written |
| `FDE-220` | Databases & SQL | 2 | 33–38 | 110 | 24 | 7 | 13 | — | written |
| `FDE-225` | Testing & Quality Engineering | 2 | 36–42 | 100 | 25 | — | 11 | — | written |
| `FDE-230` | Engineering Practice: review, CI, docs | 2 | 38–42 | 81 | 21 | — | 11 | — | written |
| `FDE-240` | Mathematics II: probability and linear algebra | 2 | 28–42 | 90 | 21 | — | 14 | — | written |
| `FDE-300` | Technical Communication & Documentation | 3 | 43–45 | 81 | 18 | — | 13 | — | written |
| `FDE-305` | Integrations: auth, webhooks, queues, third parties | 3 | 44–49 | 129 | 18 | — | 13 | — | written |
| `FDE-310` | Accessibility & Performance | 3 | 47–50 | 81 | 14 | — | 13 | — | written |
| `FDE-315` | Mobile Delivery: React Native and Expo | 3 | 50–55 | 105 | 16 | — | 11 | — | written |
| `FDE-320` | System Design I | 3 | 53–57 | 129 | 16 | — | 10 | — | written |
| `FDE-325` | Product Discovery & Scoping | 3 | 56–60 | 90 | 14 | — | 10 | — | written |
| `FDE-330` | AI-Assisted Engineering | 3 | 58–62 | 74 | 12 | — | 10 | — | written |
| `FDE-400` | Linux, Networking & Cloud | 4 | 63–68 | 110 | 27 | — | 13 | — | written |
| `FDE-405` | Containers & CI/CD | 4 | 67–72 | — | — | — | — | — | planned |
| `FDE-410` | Infrastructure as Code & Observability | 4 | 71–76 | — | — | — | — | — | planned |
| `FDE-415` | Kubernetes Operations | 4 | 75–80 | — | — | — | — | — | planned |
| `FDE-420` | Support Engineering | 4 | 78–81 | — | — | — | — | — | planned |
| `FDE-425` | Security Engineering | 4 | 79–83 | — | — | — | — | — | planned |
| `FDE-430` | Deployment Lab I | 4 | 81–84 | — | — | — | — | — | planned |
| `FDE-500` | Data Engineering | 5 | 85–91 | — | — | — | — | — | planned |
| `FDE-505` | Analytics Engineering: dbt | 5 | 89–94 | — | — | — | — | — | planned |
| `FDE-510` | Applied ML & LLMs | 5 | 92–98 | — | — | — | — | — | planned |
| `FDE-515` | Retrieval, Evaluation & Agents | 5 | 96–101 | — | — | — | — | — | planned |
| `FDE-520` | Dashboards & Data Visualisation | 5 | 99–102 | — | — | — | — | — | planned |
| `FDE-525` | Data Quality & Governance | 5 | 100–104 | — | — | — | — | — | planned |
| `FDE-530` | AI Cost, Latency & Safety | 5 | 101–104 | — | — | — | — | — | planned |
| `FDE-600` | Deployment Lab II: incidents and on-call | 6 | 105–108 | — | — | — | — | — | planned |
| `FDE-605` | Client Security & Compliance | 6 | 106–110 | — | — | — | — | — | planned |
| `FDE-610` | Pricing, Proposals & Contracts | 6 | 108–112 | — | — | — | — | — | planned |
| `FDE-615` | Freelance Delivery Lab | 6 | 113–118 | — | — | — | — | — | planned |
| `FDE-620` | Capstone Engagement | 6 | 110–117 | — | — | — | — | — | planned |
| `FDE-630` | Interview Practicum | 6 | 115–119 | — | — | — | — | — | planned |
| `FDE-640` | Career Operations | 6 | 117–122 | — | — | — | — | — | planned |

## What each volume is

| File | Contents |
|---|---|
| `FDE-xxx-book.pdf` | Cover, colophon, contents, chapters, reference appendices |
| `FDE-xxx-labs.pdf` | Lab rules, lab specs, acceptance criteria, rubrics, hint ladders |
| `FDE-xxx-exam.pdf` | Timed closed-book paper, 100 marks, pass 70 |
| `FDE-xxx-answers.pdf` | Model answers, partial-credit rules, marking notes, oral-defence rubric |
| `FDE-xxx-slides.pptx` | 16:9 deck, one slide per session, speaker notes |

## Reading order, first term

1. `FDE-100-book.pdf` — the job, the machine, the network, one small program.
2. `FDE-100-labs.pdf` — lab 0 (environment), then labs 1–3.
3. `FDE-100-exam.pdf` at the end of week 3, then `FDE-100-answers.pdf`.

## Courses without a volume yet

The 41 courses after FDE-100 are scheduled in `PROGRAMME.md` and `CALENDAR.md` but not yet written. Each is written before the term it belongs to, in the order in §13 of the redesign spec. `tools/check_course.py --all` lists what is missing.
