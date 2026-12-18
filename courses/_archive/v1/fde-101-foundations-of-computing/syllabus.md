# FDE-101 · Foundations of Computing & the Web

| | |
|---|---|
| **Credits** | 1 (24 hours) |
| **Weeks** | 7–8 · 4–17 Jan 2027 (programme weeks) |
| **Prerequisites** | FDE-100 |
| **Assessment** | 100 points — see §5 |
| **Pass mark** | 70/100 |

---

## 1. Why this course exists

Most people who quit programming quit here: they start with syntax and never learn what the machine is actually doing. Four weeks of foundations means that every later course ("why is my container not reaching the database?") has somewhere to attach. You will finish able to explain, in plain words, the path from a keystroke to a rendered page — the exact explanation an FDE gives a customer's IT team in week one of a deployment.

## 2. Learning outcomes

By the end you can:

1. Explain in writing what a CPU, memory, disk, OS and process each do, and where a program spends its time.
2. Convert between binary, decimal and hexadecimal, and explain why bytes and encodings matter.
3. Describe the full request/response cycle: DNS → TCP/TLS → HTTP → server → database → response → render.
4. Use a browser's developer tools to inspect a real request, its headers, status code and payload.
5. Read and write JSON, and explain what an API is without using the word "API" to define itself.
6. Install and run a program from the command line, and explain what the shell did.

## 3. Weekly plan

| Week | Focus | Watch / read (all free) | Hours | Deliverable |
|---|---|---|---|---|
| **1** | What a computer does; binary; processes | CS50x **Lecture 0** (cs50.harvard.edu/x) · MIT *Missing Semester* **Lecture 1** (missing-semester.mit.edu) | 12 | `L1` lab, `A1` written, `Q1` |
| **2** | Files, directories, permissions, installing software | *Missing Semester* **Lecture 2** · MDN "What is a server?" | 12 | `L2` lab, `A2` written |
| **3** | The web: DNS, HTTP, TLS, JSON, APIs, devtools | MDN "How the web works", "What is a URL", "HTTP overview", "Fetching data from the server" · open devtools on any site | 12 | `Q2` |
| **4** | Data storage, security basics, review | MDN "Introduction to the server side" · OWASP Top 10 **A01–A03** (owasp.org) | 6 | `E1` exam, `P1` project |

> **Compressed delivery.** FDE-101 now runs in two programme weeks (7–8) instead of four. Weeks 1–2 above are taught in programme week 7, weeks 3–4 in week 8, at 12 hours per programme week. The four-week table is kept because the sequence is the teaching design; the calendar only compresses the pace. Everything marked `A`/`P` is submitted in the week the block is taught.

**Daily shape (§ weekly template):** Mon concept · Tue guided practice · Wed lab/problems · Thu assignment writing · Fri quiz + consolidation · Sat build · Sun review.

## 4. Study method for this course

- **Watch at 1.25× with a notebook open.** Pause at every question the lecturer asks and answer it out loud before continuing.
- **Type every command yourself.** Copy-paste teaches your eyes, not your hands.
- **Draw the request/response path three times** across the four weeks, from memory, on paper (week 1 rough, week 3 detailed, week 4 annotated with status codes). Photograph each and keep them; the third drawing is `P1`'s core diagram.

## 5. Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `L1` | Lab | 5 | W1 | W1 Sun | Timed 45-min command-line scavenger hunt |
| `A1` | Assignment | 20 | W1 | W1 Sun | 600-word explainer: "what happens when I type a URL" |
| `Q1` | Quiz | 10 | W1 | W1 Fri | 10 questions, 20 min, closed book |
| `L2` | Lab | 5 | W2 | W2 Sun | Timed 45-min filesystem/permissions exercise |
| `A2` | Assignment | 20 | W2 | W2 Sun | 800-word explainer: processes, memory, and why a program "hangs" |
| `Q2` | Quiz | 10 | W3 | W3 Fri | 12 questions, 20 min |
| `E1` | Exam | 15 | W4 | W4 Fri | 45 min, closed notes, mixed short answer + tracing |
| `P1` | Project | 15 | W1 | W4 Sun | Annotated "path of a page" diagram + 300-word legend |
| | | **100** | | | |

Full briefs and rubrics: [`assignments.md`](assignments.md) · questions: [`quiz.md`](quiz.md) · answers: [`quiz-key.md`](quiz-key.md)

## 6. Passing criteria

- ≥70/100 overall, **and**
- `E1` ≥ 9/15 (you cannot pass on written work alone while failing to trace a request), **and**
- `P1` submitted with a diagram you drew yourself (not a screenshot from a video).

## 7. Portfolio artefact

`P1` becomes portfolio piece **#0 — "I can explain systems"**. Not a hiring artefact on its own, but the diagram is reused in every later demo and in the FDE-495 "explain it to a customer" mock.

## 8. If you fall behind

Cut `A2`'s word count (800 → 500), never cut `E1` or `P1`. The exam is the gate; the diagrams are the skill.

## 9. Next

`FDE-110 Programming I: Python` — week 9.
