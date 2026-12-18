# How to mark this paper

## Before you start

Mark question by question, not paper by paper: it keeps the standard consistent and stops a good
Section A from lifting a weak Section B. Cover the name.

Have the model answers and this note side by side. When a candidate's answer is not in the notes
but is correct, award the marks and add it to the notes for next time — the answer book is a
living document.

## Bands

| Score | Band | What it means |
|---|---|---|
| 90–100 | Distinction | Arithmetic is right and units are named; diagnosis names a stage and a command every time; judgement names the trade-off. |
| 80–89 | Merit | One arithmetic slip or one vague diagnosis step, but the method is visible everywhere. |
| 70–79 | Pass | Section A and B solid; Section C partly command-driven, partly intuition; Section E argues but does not name the cost. |
| 60–69 | Near miss | Can compute with a prompt; cannot choose a diagnostic order without one. Oral defence decides whether to re-sit Section C only. |
| below 60 | Fail | Numbers without working, or working that cannot be reproduced on a whiteboard. |

## Partial credit rules

- **Arithmetic:** correct method with one arithmetic slip = 1 mark less than the question is
  worth, not zero. Correct method with the wrong unit (`64` for usable hosts) = half marks.
- **Configuration answers:** a subnet or zone answer that is defensible under a stated assumption
  (e.g. reserving the first address for a gateway) earns full marks if the assumption is stated.
- **Diagnosis:** naming the right command with the wrong stage earns the command mark only.
  Naming the right stage with no command earns the stage mark only.
- **Judgement:** no answer loses all marks for choosing a different order; it loses marks for not
  justifying the order or not naming what the choice costs.

## What the sections are really measuring

- **A** — whether the vocabulary is load-bearing. A candidate who says "the kernel manages memory"
  without the phrase "system call" or "virtual" has read the chapter, not learned it.
- **B** — whether the arithmetic is a tool or a memory. The `/22` network at `172.16.44.0` and the
  zone with four defects are chosen because they punish pattern-matching.
- **C** — the core FDE skill: a vague report becomes a stage, a command, and a sentence. C3 is
  marked partly on tone; a candidate who blames the customer loses a mark.
- **D** — reading a system you did not build. D2 is the most important question on the paper: a
  health check that checks the wrong thing is how a load balancer DDoSes your own app.
- **E** — whether the candidate can act under time pressure with incomplete information. The
  ranking matters less than the reasoning.

## After marking

1. Record the score per section, not just the total; the pattern is what the oral defence probes.
2. Anything below 70 goes to a 20-minute oral defence within seven days. The examiner asks the
   candidate to reproduce one Section B calculation from memory and to walk through one Section C
   diagnosis out loud. A candidate who can do both but scored 65 on paper usually lost marks to
   exam technique, not to understanding — record that, and pass them.
3. A candidate below 60 re-sits the paper after two weeks of targeted work on the weakest section.
   Do not simply re-run the same paper; change the numbers.
4. File the marked paper with the lab submissions. The programme's external review samples three
   courses per term; this course's arithmetic section is sampled every term, because it is the
   easiest to mark inconsistently.

## Common wrong answers, and what they reveal

| Answer | Diagnosis |
|---|---|
| `/22` network `172.16.44.0` rejected as "not aligned" | the candidate is pattern-matching `/24`s; reteach bit boundaries |
| `/25` for 250 hosts | counting addresses, not usable hosts; reteach the −2 |
| "restart the server" as the first diagnostic step | no ladder; reteach chapter 14's order |
| "add more RAM" for the dashboard | no arithmetic; send them back to chapter 16 |
| "301 and 302 are the same" | never debugged a cached redirect; acceptable to reteach briefly |
| blames the customer's import without evidence | tone problem; the C3 rubric exists for this |
