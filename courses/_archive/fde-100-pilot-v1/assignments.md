# FDE-100 · Assignments, labs and project

Every item below is worth the points listed in the syllabus and is submitted to
`work/FDE-100/<ID>/`. Each folder needs a `NOTES.md` — 150+ words answering the
course-specific question named in the brief. **`NOTES.md` is 15% of the item's
marks**; a perfect artefact with a one-line note does not score full marks.

---

## A1 · The job market, read properly — 15 points

**Due:** end of week 1 · **Time:** ~3 hours · **Submit:** `A1/postings.md`, `A1/NOTES.md`

### Brief

Find **three live job postings** for forward deployed, deployment, solutions or
implementation engineering roles. At least one must be remote-friendly for
someone in Nigeria.

For each posting:

1. The company, title, location policy and link.
2. The **requirements section copied verbatim** — do not paraphrase, do not tidy.
3. A table: requirement | do I meet it today? (yes / partly / no) | which course covers it.
4. The count of "no" requirements at the top of the file.

Close with a paragraph: which single requirement frightens you most, and why.

### Rubric (15)

| Criterion | Points |
|---|---|
| Three postings, all real, links resolve | 4 |
| Requirements copied verbatim, not summarised | 4 |
| Each requirement mapped to a course code, sensibly | 4 |
| Honest self-assessment (no optimistic "partly") | 2 |
| `NOTES.md` | 1 |

**`NOTES.md` must answer:** what did you learn about this job that you did not
expect before reading the postings? Name the specific line that surprised you.

**Anti-patterns:** LinkedIn "similar jobs" instead of the real posting; a
requirements section you rewrote from memory; mapping everything to "FDE-110".

---

## Q1 · Quiz 1 — 10 points

**Due:** Friday of week 3 · **Time:** 20 minutes · **Closed book**

Twelve questions on the role, the programme structure and the toolchain. Questions
in [`quiz.md`](quiz.md), marking in [`quiz-key.md`](quiz-key.md). Self-marked, then
recorded in the dashboard. Do not look anything up; the point is to find the gaps.

---

## A2 · `SETUP.md`: a runbook for your machine — 20 points

**Due:** end of week 3 · **Time:** ~5 hours · **Submit:** `A2/SETUP.md`, `A2/verify.sh` (or `.ps1`), `A2/NOTES.md`

### Brief

A document that would let **you, in six months, on a new laptop**, rebuild this
environment in under an hour without thinking. Structure:

1. **Inventory** — OS and version, RAM, free disk. One line each.
2. **Tools** — for every tool: what it is, why this programme needs it, the exact
   install command, and the exact version output you got.
3. **Verification** — a script that prints PASS/FAIL for each tool. It must exit
   non-zero if anything is missing.
4. **Configuration** — editor settings you changed, shell alias you added, and why.
5. **What broke** — every problem you hit, the error text, and the fix.
6. **Still wrong** — anything you know is broken and have not fixed.

### Rubric (20)

| Criterion | Points |
|---|---|
| All required tools present with real version output | 5 |
| `verify.sh` runs and fails correctly when a tool is removed | 5 |
| "What broke" section is specific (error text + fix) | 4 |
| Steps are reproducible by a stranger — no "install Python" without a command | 4 |
| Configuration section explains the *why* | 1 |
| `NOTES.md` | 1 |

**`NOTES.md` must answer:** what was the single most confusing error you hit, and
what did you think it meant before you understood it?

**Anti-patterns:** a list of downloads with no commands; screenshots instead of
text (unsearchable and unreadable in six months); no `verify` script.

---

## L1 · Command-line scavenger hunt — 5 points

**Due:** Wednesday of week 4 · **Time:** 45 minutes, timed · **Submit:** `L1/ANSWERS.md`

No file manager, no editor except where stated. Six tasks, each answered with the
command you used and one line of explanation:

1. Create `notes/2027/01/` in one command.
2. Write your name into `notes/2027/01/me.txt` without opening an editor.
3. Copy it to `me.bak`.
4. Make `me.txt` executable; paste the `ls -l` line and explain every character of the permission string.
5. Count the `.md` files under `courses/` in one pipeline.
6. Delete `me.bak` and prove it is gone.

**Marking:** 0.5 per task for a working command, 0.35 for the explanation; 1 point
if all six explanations are correct and none of them is "it just does".

---

## L2 · Git drill — 5 points

**Due:** Wednesday of week 5 · **Time:** 30 minutes, timed · **Submit:** `L2/ANSWERS.md` + the repo

In an empty folder, without looking anything up:

1. `git init`, set your name and email, create `README.md`, commit it.
2. Make three edits, committing each with a message that completes "If applied, this commit will…".
3. Show `git log --oneline` output.
4. Stage a change, then unstage it — show both `status` outputs.
5. Explain, in two sentences, the difference between `git add` and `git commit`.

**Marking:** 1 point per task; the last one needs both boxes named correctly.

---

## A3 · Your calendar, with real dates — 15 points

**Due:** end of week 5 · **Time:** ~3 hours · **Submit:** `A3/CALENDAR.md`, `A3/NOTES.md`

### Brief

The programme's calendar assumes a start of 23 Nov 2026. Yours may not. Produce
**your** version:

1. A table: week number | start date | end date | course | assessment due that week.
   All 122 rows, or a script that generates them (submit the script too).
2. Your actual weekly slots — which days, which hours, and what you will sacrifice
   to protect them.
3. Three named risks (power, travel, work) with the specific cut you will make for each.
4. The recovery rule you will follow if you lose a month: which item goes, which never goes.

### Rubric (15)

| Criterion | Points |
|---|---|
| 122 weeks with correct dates (or a script that produces them) | 6 |
| Every assessment from the dashboard appears on its due week | 4 |
| Slots are realistic — they fit your life, not an ideal week | 2 |
| Risks have specific cuts, not "try harder" | 2 |
| `NOTES.md` | 1 |

**`NOTES.md` must answer:** which week of the 122 do you expect to be hardest, and
what will you do in the two weeks before it?

**Anti-patterns:** copying the catalogue's dates unchanged; a calendar with no
assessment deadlines; slots you already know you cannot keep.

---

## P1 · The public page — 20 points

**Due:** end of week 6 · **Time:** ~6 hours · **Submit:** `P1/index.html`, `P1/style.css`, `P1/URL.txt`, `P1/NOTES.md`

### Brief

A static page, live on the public internet, containing:

- What an FDE is, in **your own words** — three paragraphs.
- The FDE loop diagram, drawn by you (hand-drawn photo or SVG, not a screenshot).
- Your `SETUP.md` content, as readable HTML.
- Your three job postings from `A1`, with unmet requirements marked.
- One line stating the plan and the end date.

Hand-written HTML and CSS. No framework, no JavaScript required, no build step.
`URL.txt` holds the live URL on one line.

### Rubric (20)

| Criterion | Points |
|---|---|
| Live URL, loads on a phone | 8 |
| Content is yours, accurate, and readable by a non-technical person | 5 |
| Diagram is original and legible at phone size | 4 |
| HTML is valid and readable (headings in order, no inline styling soup) | 2 |
| `NOTES.md` | 1 |

**`NOTES.md` must answer:** what broke during deployment, how you found it, and
what you would do differently. A page that "worked first time" almost always means
the notes are invented — say so honestly if it did, and describe what you checked.

**Anti-patterns:** a template from a generator with your name swapped in; a
screenshot of someone else's diagram; `localhost` in `URL.txt`.

---

## E1 · Exam — 10 points

**Due:** Friday of week 6 · **Time:** 40 minutes · **Closed notes, no AI**

Mixed format: definitions in one sentence, a path/command tracing question, a git
state question, and one short diagnosis of a failed deployment. Questions in
[`quiz.md`](quiz.md), marking in [`quiz-key.md`](quiz-key.md).

**Pass gate:** you must score ≥ 6/10. Below that, the course is failed even if the
other 90 points are perfect — the exam is where the course checks that the habits
are yours and not the page's.
