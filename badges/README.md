# Badges, certificates and the five projects

The programme has 42 courses. A course is not a badge, and a badge is not a certificate.
This folder defines the three levels and the evidence each one needs.

## The three levels

| Level | What it is | Evidence | Where it lives |
|---|---|---|---|
| **Course badge** | you finished one course | tests green, exam ≥ 70, the runbook or report exists | `badges/BADGES.md` |
| **Term certificate** | you finished a term | every course badge in the term, plus the term gate | `build/certificates/` |
| **Programme certificate** | you finished all six terms | 42 course badges, 5 project badges, capstone judged by three strangers | `build/certificates/` |
| **Project badge** | you shipped something a stranger can use | a live URL or a repository, a README a stranger followed, a demo | `projects/` |

## The rules

1. **A badge needs evidence, not attendance.** The evidence is named per badge in `BADGES.md`.
   If the evidence does not exist, the badge is not earned, however many hours were logged.
2. **The exam is a gate, not a formality.** 70 is a pass. A course badge needs the exam passed,
   or, for courses with no exam paper, the assessed lab set passed.
3. **Projects are judged by strangers.** Three people who did not build the thing must use it
   without help. If they need you in the room, it is not shipped.
4. **Badges are recorded, not claimed.** Add a row to `progress/labs.csv` or `progress/exams.csv`
   when a course badge is earned; `python tools/make_badges.py` reads those files.
5. **No badge for a course whose book is not built.** The book is the course.

## Generating the register

```bash
python tools/make_badges.py          # rewrites badges/BADGES.md
python tools/make_badges.py --check  # exit 1 if a claimed badge has no evidence
```

## The five projects

Five projects, one per term from Term 2 to Term 6, each harder than the last, each producing
something a stranger can use. They are in `projects/`:

| # | Project | Term | Proves |
|---|---|---|---|
| 1 | The support tool | 2 | you can build something small and finish it |
| 2 | The delivery app | 3 | you can ship a product with a real customer |
| 3 | The deployment | 4 | you can run it in someone else's environment |
| 4 | The data product | 5 | you can make data trustworthy |
| 5 | The engagement | 6 | you can price, run and hand over work |

Read `projects/README.md` for the standard every project is judged against.
