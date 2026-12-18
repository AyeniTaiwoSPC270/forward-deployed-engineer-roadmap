# FDE-101 · Assignment Briefs

**100 points total.** Every submission goes in `work/FDE-101/<ID>/` and includes a `NOTES.md`.

> **`NOTES.md` is 15% of every assignment mark.** It is five short sections: what you built, what you got stuck on, how you got unstuck, what you would do differently, and how long it actually took. If a brief says "20 points", 3 of them are `NOTES.md`.

---

## `L1` · Lab — Terminal first contact · 5 pts · set W1 · due W1

**Goal:** prove you can move around a machine without a mouse.

**Do this:** in a fresh terminal, create `work/FDE-101/L1/`, make three nested folders, create a text file in the deepest one, copy it up two levels, rename it, list with sizes, then delete the middle folder.

**Submit:** `L1/commands.txt` — every command you typed, in order, one per line.

**Rubric:** 5 = all commands correct and in a sensible order; 3 = works but with detours you can't explain; 0 = copy-pasted from a tutorial without understanding.

**Self-check:** can you redo the whole thing from memory in under two minutes? If not, redo it once more before submitting.

---

## `A1` · Assignment — How a web request works · 20 pts · set W1 · due W1 Sun

**Goal:** the mental model everything else stands on.

**Do this:** pick any website. Trace one page load end to end and write it up: DNS lookup → TCP connection → TLS handshake → HTTP request/response → HTML parsed → assets fetched → rendered. For each step, name the protocol, what is sent, and what could fail.

**Submit:**
- `A1/trace.md` — 700–1000 words, one section per step, each with a "what could fail here" line.
- `A1/diagram.png` (or `.svg`) — the same flow as a diagram you drew yourself.

**Requirements checklist:**
- [ ] Every step names its protocol
- [ ] At least one real example value (an actual IP, an actual status code, an actual header)
- [ ] Four failure modes named, each tied to a step
- [ ] Diagram is yours (no screenshot of someone else's)

**Rubric (20):** 8 accuracy · 5 completeness of the chain · 4 quality of the failure analysis · 3 `NOTES.md`.

---

## `Q1` · Quiz — 10 pts · due W1

In `quiz.md`. 10 questions, 20 minutes, closed book. Covers: what a computer is, binary, files and processes, client vs server, the request chain.

---

## `L2` · Lab — Read and edit code · 5 pts · set W2 · due W2

**Goal:** get comfortable in an editor and a file, not a browser.

**Do this:** download the provided `broken.py` (in the course folder). Fix the four syntax/runtime errors so it prints the expected output shown at the top of the file. Then add a comment above each fix explaining what was wrong.

**Submit:** `L2/broken.py` (fixed), plus `L2/output.txt` with the program's output.

**Rubric:** 5 = runs and prints exactly the expected output, four commented fixes; 3 = runs, comments missing or vague; 0 = doesn't run.

---

## `A2` · Assignment — Anatomy of a computer (and a server) · 20 pts · set W2 · due W2 Sun

**Goal:** know what is actually happening when your code is slow or the disk is full.

**Do this:** two parts.
1. **Your machine:** CPU, RAM, disk, OS. For each, one sentence on what it does and one on what "running out" looks like.
2. **A server:** the same four, plus what is different about a machine nobody sits in front of (no display, remote access, shared tenancy, cost per hour).

**Submit:** `A2/anatomy.md`, 600–900 words, with a table comparing laptop vs server, and a short paragraph on which resource runs out first in a typical small web app and why.

**Rubric (20):** 7 accuracy · 5 laptop/server comparison · 5 reasoning about the bottleneck · 3 `NOTES.md`.

---

## `Q2` · Quiz — 10 pts · due W3

10 questions: memory vs storage, processes and threads, why servers differ, what an OS does, reading a `top`-style output.

---

## `E1` · Exam — 15 pts · due W4

45 minutes, closed book, in `quiz.md` §Exam. Short answers: trace a request, identify a bottleneck from a described symptom, explain a failure to a non-technical person.

---

## `P1` · Project — "I can explain systems" · 15 pts · set W2 · due W4 Sun

**Goal:** the first portfolio artefact. One diagram that shows you understand how software is put together.

**Do this:** produce a diagram of a small web application (a to-do app is fine) covering: browser, DNS, TLS, server, application code, database, files. Then write a one-page explainer aimed at someone who has never programmed.

**Submit:**
- `P1/architecture.png|svg` — your diagram, with a legend
- `P1/explainer.md` — 500–700 words, no jargon that isn't defined
- `P1/NOTES.md`

**Rubric (15):** 6 diagram accuracy and readability · 4 explainer is genuinely understandable by a beginner · 2 legend and labels are consistent · 3 `NOTES.md`.

**Note:** this diagram is reused in `FDE-140` and again in `FDE-495` as your "explain it to a customer" example. Do it properly once.
