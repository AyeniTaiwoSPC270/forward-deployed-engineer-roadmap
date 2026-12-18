# How to mark this paper

## Before you start

Mark one section at a time, all papers for that section together. Marking question by
question rather than paper by paper keeps you consistent, and consistency is the only
thing that makes a self-marked exam useful.

Write the score for each question in the margin. Total at the end, not as you go.

## Partial credit

- **Whole marks only.** Do not award 2.5 for a nearly-correct answer. Decide and move on.
- **A correct answer in different words earns full marks.** The model answers are one
  defensible version, not the only one.
- **A correct answer with a wrong reason earns at most half.** Guessers must not pass.
- **Padding costs nothing but earns nothing.** Do not deduct for length; do not reward it.
- **A blank is zero.** An honest "I don't know" is also zero, and is better for you than a
  fabricated answer, because it tells you what to revise.

## Common answers that look right and are not

| Student answer | Why it fails |
|---|---|
| "401 means forbidden" | That is 403. The distinction is the whole question. |
| "DNS finds the website" | It resolves a name to an address; "finds" hides the mechanism |
| "The certificate is expired so the site is hacked" | Expiry is not compromise; it is validity |
| "A logic error throws an exception" | It does not. That is the point. |
| "Use `verify=False` to fix the SSL error" | It disables the check. Name the trust-store fix. |
| "A program is a running process" | Reversed. A process is the running program. |

## After marking

1. Record the score in `progress/exams.csv`.
2. List every question you lost marks on, next to the chapter that covers it.
3. Reread those chapters before FDE-105 starts, not during it.
4. If you scored below 70, book the resit for the end of week 4 and write the date down.

## Resit rules

- One resit per sitting, after at least three days of revision.
- The resit uses the same paper. That is deliberate: the point is to learn the material,
  and re-sitting a paper you have seen tests whether you learned it or memorised it.
- Best score counts, but record both. A 58 then an 82 is a better story than an 82 alone.

## Oral defence (separate, 15% of the course mark)

Five minutes, recorded, answering two questions drawn from Section C. The rubric:

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| Correct stage named | Wrong | Plausible | Correct, with the check that proves it |
| Uses the vocabulary | Avoids it | Some terms | Precise: DNS, TLS, 4xx, stdout |
| Handles a follow-up | Freezes | Answers partially | Answers and states what they don't know |

Record it even when it is bad. The recording is the evidence that you can explain your own
work, and in three years it will be the most persuasive thing in your portfolio.
