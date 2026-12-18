# The posting plan

610 weekday posts from 2026-11-23 to 2029-03-23, five a week for three years, one every weekday. The schedule is generated from the programme map, so each post belongs to the course you are actually studying that week.

Regenerate with `python tools/make_linkedin.py`. Tick progress in `progress/posts.csv`.

---

## What this is for, and what it is not

This is not personal branding. It is a forcing function with a public receipt.

Writing a post about a bug requires you to know what the bug was. Writing an explanation requires you to understand the thing. In a self-taught programme with no classmates and no deadlines, those two requirements are most of the discipline.

Three rules keep it honest:

1. **Only post what happened.** No invented projects, no hypothetical users, no borrowed metrics.
2. **Never post a secret or a private URL.** Screenshot your own terminal, not a client's system.
3. **A skipped day is fine; a faked day is not.** The schedule has slack built in for illness, exams, and the weeks when nothing worked.

The secondary effect, which you should not optimise for directly, is that after about eighteen months of this, hiring managers arrive already knowing what you can do.

---

## Set up the profile once

One sitting, then leave it alone except for the headline.

- **Photo.** Plain background, one colour shirt, shoulders visible, natural light. A phone photo against a wall is enough; do not use an avatar or a logo.
- **Headline.** The pattern that works: `Learning to build and ship software · Forward-deployed engineering, 2026–2029`. Change it once a term, not weekly.
- **About.** Four short paragraphs: what you are doing now, what you are learning, what you have built so far (link one thing), what you want next. No adjectives about passion.
- **Featured.** One link: your public repository or the deployed capstone. Update it when something better exists.
- **Experience.** Add the programme as an entry only if you can describe it as work: `Self-directed engineering programme, 15 h/week, 42 courses`. Honest, checkable.

---

## The weekly rhythm

Five posts, one per weekday, each tied to what that day's study actually produced. Twenty minutes to write, twenty minutes to reply.

| Day | Job of the post | Formats | What it looks like |
|---|---|---|---|
| Monday | Proof of work | 1, 2 or 11 | A win from last week, stated plainly. |
| Tuesday | Teach one thing | 5 or 6 | Explain the concept you studied on Monday. |
| Wednesday | Build in public | 3, 7 or 2 | Show the code or the screen, not the plan. |
| Thursday | Failure and repair | 4 or 9 | The bug, the wrong guess, the fix. |
| Friday | Receipt | 8, 11 or 12 | Hours, numbers, and what slipped. |

Fridays are the only posts that may be longer than 250 words. Everything else fits on one phone screen without scrolling twice.

---

## The twelve formats

Rotate formats rather than inventing new ones. A format you have used thirty times takes eight minutes; a new one takes forty.

### 1. One-line win

*Best on:* Monday

One sentence of what shipped or finally worked, one sentence of why it mattered, no hashtags.

> Spent 90 minutes on a date-format bug that turned out to be a two-digit year. Fixed it, wrote the test first this time.

### 2. Screenshot and three bullets

*Best on:* any

Image of real output (terminal, app, dashboard), then exactly three bullets: what it does, what broke, what is next.

> Terminal showing 41 pytest passes. Bullets: report totals by day; blank prices were silently dropped; next is a CLI flag for the input path.

### 3. Before and after

*Best on:* Wednesday

Two short blocks of your own code or two screenshots, and one sentence naming the principle that changed.

> Before: 40 lines of nested ifs. After: one dict lookup. The principle: data instead of branching.

### 4. Bug post-mortem

*Best on:* Thursday

Symptom, wrong hypothesis, actual cause, the check that would have caught it in one minute.

> Symptom: totals off by one row. Hypothesis: bad CSV. Cause: trailing blank line counted as a row. Check: `csv.reader` length before and after.

### 5. Explain it back

*Best on:* Tuesday

Explain one concept in 120 words to someone who has not studied it, then one line on what you still cannot explain.

> DNS is the phone book your browser calls before it can knock on any door. Still fuzzy: how caching TTL is decided.

### 6. Concept plus diagram

*Best on:* Tuesday

A hand-drawn or SVG diagram of a mechanism, three labels, one sentence of insight the diagram makes obvious.

> Request path: browser, resolver, TCP, TLS, app. The diagram makes plain that four failures happen before your code runs.

### 7. Annotated snippet

*Best on:* Wednesday

Under 15 lines of code, each comment explaining why, not what. One line on what you would change with more time.

> `def parse_row(...)` with comments on the validation order. With more time: a proper error type instead of strings.

### 8. Weekly receipt

*Best on:* Friday

Hours studied, what got finished, what slipped, one number that improved.

> 14 h. Finished lab 3 and the exam. Slipped: the reading for chapter 9. Test count went 12 to 41.

### 9. Question to the network

*Best on:* any

A specific question you genuinely cannot answer, with what you already tried.

> Why does `pytest` collect my test twice when the file and the function share a prefix? Tried renaming, read the docs on collection.

### 10. Tool note

*Best on:* any

One tool, the exact command or setting, and the moment it saved you time.

> `git switch -c` instead of `checkout -b`, because checkout does five things and I only ever wanted one.

### 11. Numbers post

*Best on:* Friday

Three numbers from your own work with one sentence each on what they mean.

> 69 pages written, 21 of labs, 41 tests. The ratio is the point: more test code than prose this week.

### 12. Short essay

*Best on:* Friday

250–400 words on one idea you changed your mind about, with the moment it changed.

> I thought tests were for proving code works. They are for proving it still works after I touch it.

---

## The three-year arc

The same five slots, a different job each term. What changes is the material, not the discipline.

| Term | Weeks | Theme | What the posts become |
|---|---|---|---|
| Term 1 | Weeks 1–20 | Learning out loud | You have no artefacts yet, so the posts are the artefacts: a trace of a beginner reading errors properly. Expect 3–12 impressions per post. Post anyway. |
| Term 2 | Weeks 21–40 | First things that run | Small apps appear. Screenshots beat sentences. Start every post with an image and the three-bullet shape; people read those and skip the essays. |
| Term 3 | Weeks 41–60 | Product thinking | You begin writing for a user who is not you. Post the decisions: what you cut, what you measured, what the user said. This is the term that reads like an engineer. |
| Term 4 | Weeks 61–82 | Under the floorboards | Infrastructure work photographs badly, so narrate it: the failure, the fix, the number that moved. This is where posts start attracting working engineers. |
| Term 5 | Weeks 83–104 | Data and models | Results with error bars, evals with numbers, and one honest post about something that did not work. Resist the temptation to sound impressed by your own stack. |
| Term 6 | Weeks 105–122 | Delivery | The capstone, the on-call story, the handover. Write for the person who will inherit the system. This term's posts are the ones recruiters read twice. |

---

## How to use the 150 prompts

Each weekday draws from a category: Monday proof, Tuesday teaching, Wednesday building, Thursday failure, Friday numbers or essays or people. Prompts are consumed in order and wrap around, so the set lasts about five months and comes back around four times in three years — by then your answer should be completely different.

- Open `progress/posts.csv`, find today, read the prompt and the assigned format.
- Answer from this week's real work. Ten minutes of writing, not an hour of editing.
- Mark the row `done`, or `skipped` with one word why. Skipping is data.
- If a prompt cannot be answered honestly this week, swap it with another in the same category and say so in the row.

Do not batch-write a month of posts. The material comes from the week.

---

## The 150 prompts


### Proof of work

1. Post the first thing you got running this week and the exact error that came before it.
2. Show a terminal screenshot with a command you did not understand a month ago.
3. Paste the smallest commit you are proud of and say why it is small.
4. Show a test that used to fail and now passes, with the diff that fixed it.
5. Show the file tree of a project you finished and name the file you are least sure about.
6. Post the README of your latest lab and ask one person to follow it cold.
7. Show the output of `git log --oneline` for one course and pick the commit that taught you most.
8. Post a screenshot of a deployed page you built, with the URL and what is still broken.
9. Show one query you wrote that returns something a spreadsheet could not.
10. Post the before/after of your project folder after you learned to name things properly.
11. Show the one config file you now understand: open it and annotate three lines.
12. Post a diagram of your own system, then list the two boxes you cannot yet explain.
13. Show the error message that scared you most this month and how you read it now.
14. Post the lab rubric you scored yourself against, with your honest per-line score.
15. Show a commit that deletes more than it adds, and defend the deletion.
16. Post the first pull request you opened on your own repository, even if you merged it alone.
17. Show one piece of output you can now explain line by line that used to be magic.
18. Post the smallest working version of something you over-built first.
19. Show your notes for one chapter, photographed, and the one page you keep returning to.
20. Post the command you typed 20 times this week and the alias you made instead.
21. Show a chart you generated from your own data, with the axis label you forgot the first time.
22. Post the test suite summary and the one test you do not trust yet.
23. Show a UI you built at 320 px wide and say what broke.
24. Post a deployed endpoint and the exact curl command that calls it.
25. Show the one artefact from this term a stranger could use without your help.

### Learning log

26. Name the concept from this week you could not explain to a friend, and what you tried.
27. List three things you believed on Monday that you no longer believe.
28. Post your study plan for the week and what actually happened to it.
29. Describe the moment a topic clicked, and what the explanation before it got wrong.
30. Post the question you were embarrassed to ask, and the answer you found.
31. List the five commands you use every day and the one you avoid.
32. Post your notes on one paper or chapter, compressed to five bullets.
33. Name a tutorial that wasted your time and what it skipped.
34. Post the syllabus for your current course and where you actually are in it.
35. Describe how you take notes, with a photo, and what you would change.
36. Post the hour count for last week and what the hours bought you.
37. Name one thing you learned twice because you did not write it down.
38. Post the resource that finally made a hard topic land: book, video, or docs page.
39. Describe a day that went badly and the smallest change for tomorrow.
40. Post the difference between what the course says you should know and what you can do.
41. List four terms you can now define without looking them up, and one you still cannot.
42. Describe how you debug when you are tired, honestly.
43. Post the thing you fixed by reading the error message instead of searching it.
44. Name a habit you dropped this month and whether it helped.
45. Post your weekly review template, filled in.
46. Describe the last time you were completely stuck and the exact step that unstuck you.
47. Post a photo of your desk and the two things on it that earn their space.
48. Name the course topic you would teach first if you ran the programme.
49. Describe what you do in the first ten minutes of a study session.
50. Post a list of the five things you now know you do not know.

### Teach one thing

51. Explain what happens between typing a URL and seeing a page, in seven sentences.
52. Explain the difference between a process and a thread using something in your kitchen.
53. Explain why `git commit` is local and `git push` is not, and why that matters.
54. Explain a Python list versus a set with a timing example you ran yourself.
55. Explain what a foreign key prevents, with a broken table as the example.
56. Explain HTTP status codes by grouping them into four stories.
57. Explain what a virtual environment isolates, using two projects that need different versions.
58. Explain TCP handshake in three lines and why the third line exists.
59. Explain what an index does to a query, and what it costs on writes.
60. Explain the difference between authentication and authorisation with one concrete bug each.
61. Explain why floating point money is a mistake, with the number that proves it.
62. Explain recursion with one function that terminates and one that does not.
63. Explain what a race condition is, using two people editing one document.
64. Explain caching in one sentence, then name the hardest part: invalidation.
65. Explain what an API actually is, without the word interface.
66. Explain idempotency using a retried payment.
67. Explain what a container shares with the host and what it does not.
68. Explain why tests should not touch the network, and what to do instead.
69. Explain the difference between a stack and a queue with two real queues.
70. Explain what a schema migration is and what happens when it runs twice.
71. Explain the difference between latency and throughput with a supermarket till.
72. Explain what a promise or async function actually waits for.
73. Explain the CAP theorem using a bank balance and a network partition.
74. Explain what a vector embedding is, to someone who knows spreadsheets.
75. Explain how a prompt becomes tokens and why the bill is not per word.

### Build in public

76. Post the folder structure of your current project and what each folder is for.
77. Show the one function you rewrote three times and the version you kept.
78. Post your data model as a diagram, with the relationship you are unsure about.
79. Show the API endpoint you just built and the request that breaks it.
80. Post a screenshot of your editor with the lint warning you are ignoring, and why.
81. Show how you seed your database for tests, in under ten lines.
82. Post the slowest page or query you have, with the number and the next thing to try.
83. Show a form you built and the three validation cases you handled.
84. Post the error page you designed, and the sentence on it that helps a user.
85. Show your deployment script or the five commands you run to ship.
86. Post the log line that saved you, verbatim.
87. Show a refactor as two diffs and name the smell that triggered it.
88. Post your environment file with every secret replaced by a placeholder, and say why.
89. Show the test that took longest to write and what it protects.
90. Post a component you built and the accessibility fix you made after testing with a keyboard.
91. Show your commit message style with three examples, and the rule behind it.
92. Post the one dependency you added this month and what it replaced.
93. Show a mock you built before the real integration, and where it lied to you.
94. Post the CLI tool you wrote to stop repeating a manual step.
95. Show a bug you found by reading your own code aloud.
96. Post the chart of your build times, and the change that moved it.
97. Show the smallest Dockerfile that works, annotated line by line.
98. Post the dashboard tile you built and the decision it is meant to support.
99. Show your rollback plan for a deployment, in five steps.
100. Post a feature you cut, and the reason it was the right cut.

### Failure and repair

101. Post a bug you caused in your own project and the test you added afterwards.
102. Describe a wrong hypothesis you held for an hour, and the evidence that killed it.
103. Post the command that deleted something you needed, and how you recovered.
104. Show a merge conflict you resolved badly, and how you would resolve it now.
105. Describe a time the tests passed and the program was still wrong.
106. Post an error message you misread for a day, and the line that actually mattered.
107. Show a performance fix that made something else slower.
108. Describe a deployment that failed and what the logs said first.
109. Post a security mistake you made in a toy project: hardcoded key, open bucket, no auth.
110. Show a schema change that would have lost data, caught before it shipped.
111. Describe a time you copied code you did not understand, and what it cost.
112. Post the test you deleted because it tested the mock, not the code.
113. Show the moment you realised your data was wrong, not your code.
114. Describe a deadline you missed and what you would cut earlier next time.
115. Post a review comment you received that stung and was correct.
116. Show a config value you changed in production by accident, and the guard you added.
117. Describe a time you argued for the wrong design and changed your mind.
118. Post the smallest bug that took the longest to find, with the time split.
119. Show a broken build caused by a version pin, and the lock file that fixed it.
120. Describe a time you ignored a warning that later became an outage.
121. Post an estimate you gave and the real number, with the reason for the gap.
122. Show a UI bug only one browser had, and how you found it.
123. Describe a data migration you rehearsed on a copy first, and what the rehearsal caught.
124. Post the thing you would tell yourself at the start of this course.
125. Show a bug report you wrote badly, and the version a maintainer could act on.

### Numbers

126. Post your study hours by category for the month: video, building, reading, exams.
127. Show your test count over four weeks as a single line of numbers.
128. Post the number of commits per course and what the distribution says.
129. Show the size of your largest file and the plan to split it.
130. Post how many hours you spent stuck versus building, honestly estimated.
131. Show the percentage of your course work that is deployed versus local.
132. Post your lab scores against the rubric, all of them, including the low one.
133. Show the one metric you track that is not hours or lines of code.

### Essays

134. Argue that tutorials are useful, then name the exact point where they stop being useful.
135. Describe what 'forward deployed' means to you now, versus when you started.
136. Argue against your own favourite tool, in 200 words.
137. Explain why you are learning in public, and what you will not post.
138. Describe the difference between finishing a course and being able to do the job.
139. Argue that the hardest part of engineering is writing, not maths.
140. Describe a time you chose the boring solution and were right.
141. Explain what you would tell a beginner who has eight hours a week, not fifteen.

### People

142. Tag one person whose work helped you this month, and say specifically what they did.
143. Ask for a code review of one file, with the link and what you want looked at.
144. Summarise a conversation you had with a working engineer: one thing you kept.
145. Post the question you would ask a hiring manager if you had one minute.
146. Describe a mentor-shaped gap in your learning and how you are filling it.
147. Share someone else's post with your own added context, not just a reshare.
148. Post a thank-you to the maintainer of a tool you use daily, with the issue you filed.
149. Ask for one piece of feedback on your portfolio, and name the part you are unsure about.
150. Introduce yourself again, six months in: what you can do now that you could not then.

---

## Recycling, and what not to do

After eight weeks you may reuse a format, never a post. If you want to revisit a topic, write the version your current self would write and say what changed.

What not to do:

- No 'excited to announce' without the thing announced.
- No engagement-bait questions you do not need answered.
- No AI-generated posts about learning; the writing is the learning.
- No hashtag walls. Three at most, only if they are real communities.
- No screenshots of other people's dashboards with your caption on top.
- No daily streak announcements. The work is the announcement.

---

## Reply routine

Twenty minutes, same slot each day:

1. Reply to every comment on your last two posts, with substance, not thanks.
2. Comment on three posts by people one step ahead of you. Ask a real question.
3. Follow five people per week who do the job you want, and read what they argue about.

Posting without replying is a diary. Replying is how a stranger becomes a contact.

---

## First five posts, scripted

Week 1, so you are not staring at a blank box:

**Monday (format 1).** `Day one of a three-year plan to become a forward-deployed engineer. 42 courses, 15 hours a week, starting with how a request reaches a server. I will post what I actually do, including the weeks it goes badly.`

**Tuesday (format 5).** Explain what DNS does in five sentences, ending with the one thing you still cannot explain.

**Wednesday (format 2).** Screenshot of your terminal after Lab 0. Three bullets: environment works, three things broke, next is the trace lab.

**Thursday (format 4).** The first error message you did not understand, and how you read it the second time.

**Friday (format 8).** Hours studied, what got finished, what slipped. Numbers only you can check.

---

## The only metrics worth watching

| Metric | Check | Healthy |
|---|---|---|
| Posts written from real work | `progress/posts.csv` | 8 in any 10 weekdays |
| Replies received per post | LinkedIn notifications | Rising across a term |
| Profile views | Analytics | 3–5× baseline by week 40 |
| Inbound conversations | DMs, comments | One a month by term 3 |
| Artefacts a stranger can use | Your own audit | One per course, minimum |

Impressions are noise for the first year. Write for the person who will read your posts in 2029, because that is the person who will hire you.

---

## Files

| File | What it is |
|---|---|
| `LINKEDIN-PLAYBOOK.md` | This document, regenerated by `tools/make_linkedin.py` |
| `progress/posts.csv` | Every scheduled post with date, course, format, prompt, status |
| `tools/linkedin_data.py` | The 12 formats and the 150 prompts, editable |

Total: 610 scheduled posts across 122 weeks.
