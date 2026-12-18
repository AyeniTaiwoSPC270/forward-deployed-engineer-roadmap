# Your first three weeks, day by day

> Fifteen hours a week, five video sessions, three labs, one exam, one public artefact. Here is the whole thing on one spread, so you never have to wonder what to do today.

## The shape

| Week | Theme | Video | Build | Checkpoint |
|---|---|---|---|---|
| 1 | The job and the machine | 5 h | Machine audit, engagement notes | Lab 1: trace a request |
| 2 | Networks and programs | 5 h | Error lab, reading code | Lab 2: the request report |
| 3 | First ship | 5 h | The orders report tool | Lab 3 + exam + first public post series |

The daily rhythm is fixed: **one hour of video, one hour of typing, every weekday.** Saturday
is the four-hour build block. Sunday is one hour of self-marking and planning. Twenty minutes
a day go to the log and the post. Total: about 15 hours.

If you miss a day, do not double up. Skip the video and do the build block from memory; the
video is replaceable, the practice is not.

## Week 1 — The job, and the machine you will do it on

**Monday.** Read chapters 1 and 2. Watch one "day in the life" video. Write five sentences
about a task you have watched someone do badly. No code today.

**Tuesday.** Read chapter 3. Search three job boards for "forward deployed engineer" and
"implementation engineer", remote and Lagos. Save five descriptions. Highlight every sentence
that describes a working condition rather than a skill.

**Wednesday.** Read chapter 4. Do the machine audit: memory, disk, processor, operating
system, and the absolute path of your home folder. Write it in `notes/week-01.md`.

**Thursday.** Install Python 3.12 or newer. Check it with `python --version`. Open a
terminal, run `python`, and type `2 + 2`, `"hello" * 3`, `len("FDE")`. Exit with `exit()`.
You are not learning the shell yet; you are proving the interpreter exists.

**Friday.** Read chapter 5. Open developer tools on any website, reload, and write down the
first request's status code, size and time. Run `curl -I https://example.com` and compare.

**Saturday (4 h).** Lab 1: trace a request end to end, in writing. Four hours is generous;
the point is to be thorough rather than fast.

**Sunday (1 h).** Self-mark lab 1 against the rubric. Then write your first log entry and
your first post: what you expected this week to be, and what it was.

**Videos for week 1 (5 h):**
- Crash Course Computer Science, episodes 1–4 (40 min)
- "How the internet works" (20 min)
- "What is a forward deployed engineer" — two different explanations (30 min)
- CS50P Lecture 0, first half (60 min)
- Your choice from the resources panels, to the hour mark (80 min)

## Week 2 — Networks, programs, and breaking things on purpose

**Monday.** Read chapter 5 again, this time with the network tab open. Follow one request
through DNS, TCP, TLS, HTTP and render, writing one sentence per stage about what you saw.

**Tuesday.** Read chapter 6. Do the error lab: five deliberate errors, exact messages
recorded. This is the most useful hour of the course.

**Wednesday.** Read chapter 8. Pick one small GitHub project. Answer the five questions from
the practice panel. Do not fix anything.

**Thursday.** Install an editor you will keep (VS Code or Neovim). Learn exactly four
shortcuts: open file, find in file, go to line, run in terminal. That is enough for now.

**Friday.** Redo Tuesday's error lab from memory, without looking. Compare.

**Saturday (4 h).** Lab 2: the request report. Capture headers for three URLs, one of them
broken on purpose, and explain each failure in the language of the five moves.

**Sunday (1 h).** Self-mark. Log. Post: the bug you made on purpose and what the message
taught you.

**Videos for week 2 (5 h):**
- HTTP crash course (20 min)
- DNS explained (10 min)
- "How to read a Python traceback" (10 min)
- CS50P Lecture 0, second half and Lecture 1, first half (100 min)
- A Python CSV tutorial (20 min)
- Your choice to the hour mark (60 min)

## Week 3 — Build something a person could use

**Monday.** Read chapter 7. Type the program exactly as written, including the sample CSV.
Run it. Fix the indentation errors you will make.

**Tuesday.** Make the program yours: change the report to group by item. Then break the data
in three ways and confirm the rejection messages are accurate.

**Wednesday.** Add the large-order rule (reject over 100 units). Then restructure: move the
reading into a function that takes a path, so it can be tested.

**Thursday.** Write the first test with `pytest`. One test, one assertion, on `summarise`.
Run `python -m pytest -q`. Green means you can now prove your code works.

**Friday.** Write the README: what it does, how to run it, what the sample output looks like,
what it deliberately does not handle. Three short sections.

**Saturday (4 h).** Lab 3: finish the tool, run the hidden tests, fix what fails, then post
it publicly (GitHub repository, public, with the README). This is your first public artefact.

**Sunday (1 h).** Sit the exam under time. Mark it with the answer book. Log the score
honestly. Post the result, including the question you got wrong.

**Videos for week 3 (5 h):**
- Python functions and scope (30 min)
- Python file reading and writing (30 min)
- pytest in 20 minutes (20 min)
- Git and GitHub: create a repository and push (30 min) — enough to publish Lab 3
- Two "code review" videos, to learn what a reviewer looks for (60 min)
- Your choice to the hour mark (70 min)

## If you fall behind

You will. The plan absorbs it in three ways:

1. **Skip the video, keep the lab.** Videos are the replaceable part.
2. **Use the Saturday block as buffer,** not as new content.
3. **Take the consolidation week at the end of the term** — no new video, finish what is
   open, sit the exam.

If you lose two weeks, do not restart the course. Read this chapter's week table, pick up at
the next lab, and note the gap in your log. Restarting from zero is the most common way
people lose a year.

## What "good" looks like at the end of week 3

You can:

- explain the FDE loop and where you are in it, without notes;
- describe what happens between typing a URL and seeing a page, in five stages;
- read a Python traceback and name the kind of error;
- write a fifty-line program that reads a file, validates it, and reports something true;
- publish it with a README and one passing test;
- show a stranger your GitHub and your last fifteen posts, and have them understand what you
  did.

If you cannot do one of those, that is the thing to fix before FDE-105 starts. Nothing later
in the programme will work if the fifth one is missing, because every course after this
assumes you can publish.

:::checklist
- Python 3.12 installed and `python --version` works
- An editor installed, four shortcuts learned
- A GitHub account, and one public repository with a README
- `notes/` folder with a file per week
- `progress/weeks.csv` filled in for weeks 1–3
- Three labs submitted, with scores recorded
- The exam sat under time, and marked
- Fifteen posts published, one per weekday
:::

:::resources
WATCH | How to learn to code without tutorial hell | https://www.youtube.com/results?search_query=how+to+avoid+tutorial+hell | 15 min; watch it when you feel like watching another tutorial instead of building
READ | CS50P problem sets 0 and 1 | https://cs50.harvard.edu/python/ | Do them after Lab 3; they are harder than this course and that is the point
READ | The Missing Semester, lecture 1 (course overview and the shell) | https://missing.csail.mit.edu/ | Watch before FDE-105 starts next week
:::
