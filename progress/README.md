# progress/ — the evidence files

Six CSV files and one generated page. Edit the CSVs; never edit the page.

| File | One row per | Columns that matter |
|---|---|---|
| `weeks.csv` | week of the programme | `week`, `actual_h`, `video_h`, `build_h`, `type` |
| `labs.csv` | lab attempt | `lab_id`, `course`, `submitted`, `score`, `passed` |
| `exams.csv` | exam attempt | `exam_id`, `course`, `date`, `score`, `passed` |
| `certs.csv` | certification | `credential`, `provider`, `date`, `cost_usd` |
| `posts.csv` | public post | `date`, `course`, `prompt`, `status` |
| `interviews.csv` | interview stage | `company`, `role`, `stage`, `date`, `outcome` |

`passed` is `yes` or `no`. `score` is a number out of 100. `status` on a post is `posted`
once it exists. Dates are `YYYY-MM-DD`.

## The weekly loop

On Sunday, in this order, and it takes fifteen minutes:

1. Add the week's row to `weeks.csv`: hours actually worked, split into video and build.
2. Add any lab or exam result to `labs.csv` or `exams.csv`, with the score.
3. Mark the week's posts `posted` in `posts.csv`.
4. Run `python tools/progress.py`.
5. Read `progress/STATUS.md`, then write the week's paragraph in `LEARNER-DASHBOARD.md` §7.

The five minutes of typing is the point. A number you had to look up is a number you can trust.

## Why two files

`STATUS.md` is generated: numbers, tables, the next three weeks. It is overwritten every run,
so it can never drift.

`LEARNER-DASHBOARD.md` is written by hand: the weekly log, the notes, the honest paragraph
about what slipped. A generator cannot write that, and should not try.

## Rules that keep it useful

- **Log real hours.** Ten honest hours beat eighteen invented ones: the invented number hides
  a slipping week until it is a lost term.
- **One row per attempt.** A resit is a new row with a new date, not an edit of the old one.
- **No score without evidence.** A lab is `passed` when the tests are green and the write-up
  exists, not when it "felt done".
- **Never delete a bad week.** The bad weeks are the data.
