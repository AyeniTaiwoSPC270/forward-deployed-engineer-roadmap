# FDE-101 · Quizzes & Exam

**Rules for every quiz:** 20 minutes, closed book, no AI, no search. Write answers in `work/FDE-101/<ID>/answers.md`. Answers and explanations are in `quiz-key.md` — do not open it until you have submitted.

---

## `Q1` · What a computer is · 10 pts · W1

20 min · 10 questions · 1 pt each.

1. What does a CPU actually do, in one sentence?
2. Put these in order of size: byte, bit, kilobyte, megabyte, gigabyte.
3. What is the difference between RAM and a disk?
4. What is a file, from the operating system's point of view?
5. What is a process?
6. Convert `1011` (binary) to decimal.
7. Why does a computer use binary rather than decimal?
8. What happens to unsaved data when the power is cut? Why?
9. Name two things an operating system does for a program.
10. What is the difference between a program and a process?

---

## `Q2` · How software is built · 10 pts · W3

20 min · 10 questions · 1 pt each.

1. What is the difference between a client and a server?
2. What does DNS do, and what does it return?
3. What does HTTPS add on top of HTTP?
4. What is the difference between a status code `200`, `301`, `404` and `500`?
5. What is an API, in your own words?
6. Why can the same web page look different on a phone and a laptop?
7. What is a database for, and what does it give you that a text file does not?
8. What does "the server is down" usually mean in practice? Give two distinct causes.
9. What is the difference between front end and back end?
10. Name the four layers in the request chain and what each is responsible for.

---

## `E1` · Exam · 15 pts · W4

45 minutes · closed book · short answers. Write in `work/FDE-101/E1/answers.md`.

**Part A — Trace (6 pts).**
Someone types `https://support.example.com/tickets` into a browser. Describe, in order, what happens from the URL to pixels on screen. Name the protocol at each step.

**Part B — Diagnose (5 pts).**
For each symptom, name the layer most likely at fault and one command or check that would confirm it:
1. The page never loads, and the browser says "server IP address could not be found".
2. The page loads but shows a certificate warning.
3. The page loads but returns `502`.
4. The page loads but the layout is broken on mobile only.
5. The page loads and the login form does nothing when submitted.

**Part C — Explain (4 pts).**
Explain to a non-technical office manager, in under 120 words, why their web app was slow yesterday and what you would check first. No jargon that isn't immediately defined.

---

## Marking

`Q1` and `Q2` are self-marked against `quiz-key.md` and logged in `LEARNER-DASHBOARD.md`. `E1` is marked by the rubric in `quiz-key.md` §Exam.
