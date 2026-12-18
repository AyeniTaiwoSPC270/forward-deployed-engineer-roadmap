# 📜 Academic Policy — FDE Programme

These rules exist because the person marking your work is you, and self-marking only works when
the rules are decided **in advance**, in daylight, before the work is due. Read this once fully,
then never renegotiate it at 1 a.m.

**Effective:** 23 November 2026 · **Version:** 2.0 · **Programme:** 122 weeks, six terms,
42 courses, 114 credits

---

## 1. Credit and points

- **1 credit = 16 focused study hours.** The programme is 114 credits, about 1,830 hours.
- Every course is worth **100 points**, regardless of credits.
- Points decide pass or fail. Credits only weight the GPA.
- An assessment's point value is fixed in the course pack. Unlisted work carries zero points;
  do it if it helps you learn, but do not expect marks.

## 2. The 70% pass rule

| Final points | Result |
|---|---|
| **70–100** | **Pass** — the course is completed, the artefact can go on the portfolio |
| 60–69 | **Conditional** — the gate is not cleared; resubmit the two weakest instruments within 14 days |
| **0–59** | **Fail** — retake the course |

A pass at 70 is a *real* pass. Do not scale your own grades "to be encouraging". A 68 written
down as 68 is worth more in March 2029 than a 74 invented in November 2026.

## 3. Grade conversion and GPA

| Points | Letter | Grade points |
|---|---|---|
| 93–100 | A | 4.0 |
| 90–92 | A− | 3.7 |
| 87–89 | B+ | 3.3 |
| 83–86 | B | 3.0 |
| 80–82 | B− | 2.7 |
| 77–79 | C+ | 2.3 |
| 73–76 | C | 2.0 |
| 70–72 | C− | 1.7 |
| below 70 | F | 0.0 |

**GPA** = Σ(grade points × course credits) ÷ Σ(credits attempted), counting a failed course at
0.0 every time it appears. Recalculate it in the dashboard, not in your head.

**Target:** GPA **3.0+** by the end of term 4. Below 2.7 at any term boundary, trigger the
recovery protocol in §9.

## 4. The five instruments

Every course is marked on the same five things, with the weights below. The weights are fixed
before the term starts, so a weak exam cannot be argued away by a strong lab.

| Instrument | Weight | What is marked |
|---|---|---|
| **Labs** | 40% | Hidden acceptance tests 50%, rubric behaviours 30%, code review 10%, commit history 10% |
| **Exam** | 25% | Timed, closed book, 100 marks, pass 70. Sat in one sitting |
| **Oral defence** | 15% | 15 minutes, no notes, on your own submission. Explanations that do not survive this do not count |
| **Code review** | 10% | Published checklist, no unaddressed critical findings |
| **Public artefact** | 10% | Deployed, and usable by a stranger without your help |

### Labs

- Done **inside** a study session, timed, guided. No grace period.
- Run the suite **before** you mark yourself. The suite's result is the truth. If it says 14/20,
  you have 14 points; do not "interpret" it.
- Modifying a test to make it pass is fraud against yourself. If a test is genuinely wrong, note
  it in `NOTES.md`, skip that test, mark the rest, and file an issue against the course pack.
- Commit the passing run to `work/FDE-XXX/lab-NN/test-output.txt` as evidence.

### Exams

- **Timed, closed notes, no AI, no search.** One sitting, at a desk, on paper first, then typed.
- The paper and the answer book are separate files. Do not open the answer book until the paper
  is finished and timestamped.
- The pass mark is 70. Partial credit exists and is written down in the answer book, so a blank
  answer is always worth less than a wrong one with reasoning.

### Oral defence

Fifteen minutes, recorded, answering the questions at the end of the lab manual. If you cannot
explain a line you submitted, it is not yours and the mark reflects that. This is the instrument
that catches copied work, including work copied from a model.

### Public artefact

Deployed and reachable. A stranger with the URL and one sentence of instruction must be able to
use it. "Works on my machine" scores zero on this row.

## 5. AI use policy

You will use AI heavily as an FDE. Banning it would be dishonest training. These rules make it
useful instead.

| Work type | AI allowed? | Conditions |
|---|---|---|
| Reading, note-making, explaining concepts | ✅ Yes | Always fine. Ask it to explain, not to summarise instead of you reading |
| Exams and oral defence | ❌ **No** | If AI was used, the instrument scores zero, no exceptions |
| Labs — first attempt | ❌ No | Write your own attempt first. This is where learning happens |
| Labs — after first attempt | ✅ Yes | Log the prompt, what it gave you, and what you changed. Unlogged use = zero on the review row |
| Debugging | ✅ Yes, as a last resort | 20-minute rule first: read the error, reproduce it, check the docs, add a print. Then ask |
| Projects and capstone | ✅ Yes | Same logging rule. You must be able to explain every line in the oral defence |

**The interview test.** Before accepting any AI output, ask: *"could I explain this to a customer
on a call, with no notes?"* If no, you have not learned it and it does not go in.

## 6. Resits

- Each **instrument** may be resat **twice**, no sooner than **7 days** after the fail.
- Resitting an instrument re-earns that instrument's points only; the other instruments stand.
- The transcript shows every attempt; the GPA uses the best attempt.
- **A resit is capped at C (2.0 grade points).** This keeps the transcript honest while still
  letting you move forward.
- A course failed after two resits of the failed instrument repeats in full at the next
  consolidation week, and the term's later courses shift by one week. The calendar already
  contains the slack for one such shift per term.

## 7. Attendance and logging

There is no attendance register, but there is a log, and the log is non-negotiable:

```
DATE | WEEK | COURSE | MINUTES | WHAT I DID | EVIDENCE (commit/test count/score) | ONE THING I LEARNED
```

- Log **within 24 hours** of a session. Unlogged hours do not count toward the 1,830.
- **Weekly minimum: 10 logged hours** against a 15-hour target. Two consecutive weeks below 10
  triggers red status, and the next Sunday becomes a catch-up Sunday with no new video.
- **Consolidation weeks:** the last week of each term has no new material — catch up, finish the
  capstone, sit the exam. Six of them, one per term, marked in `CALENDAR.md`.

## 8. Recovery protocol

Triggered by: GPA below 2.7 at a term boundary · a course failed twice · two consecutive red
weeks · more than 3 weeks behind schedule.

1. **Stop new material** for one week.
2. Write a one-page post-mortem: what slipped, when, and what specifically caused it (job, power,
   sleep, avoidance, unclear task).
3. Pick **one** structural change — not three. Examples: move study to 05:30, cut Saturday to
   90 minutes and add 30 minutes on four weekdays, drop the optional depth item in the current
   course.
4. Re-forecast the remaining weeks in `LEARNER-DASHBOARD.md`. If the schedule no longer fits, cut
   from term 5–6 *options*, never from the capstone.
5. Tell one person. Isolation is the main failure mode, not lack of ability.

## 9. Academic integrity (the short version)

You are the student, the marker and the employer's future reference. The only person a faked mark
fools is you, and it fools them at the worst possible moment — the technical screen. Mark
honestly, log honestly, and let the low score tell you where to spend next week.

---

## 10. Quick reference card

```
Pass mark ......... 70 / 100
Weights ........... labs 40 · exam 25 · oral 15 · review 10 · public 10
Exam .............. timed, closed notes, no AI, paper first
Lab suite ......... run it, believe it, commit the output
Resit ............. twice per instrument, after 7 days, capped at C
Weekly minimum .... 10 logged hours (target 15)
GPA target ........ 3.0+ by end of term 4
Never cut ......... FDE-620, FDE-625 (capstone)
```
