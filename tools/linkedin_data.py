"""LinkedIn system data: twelve formats, a weekday rhythm, and 150 prompts.

Prompts are written to be answerable from that week's actual work, with no invented
experience. A prompt that cannot be answered honestly should be skipped, not faked.
"""

FORMATS = [
    {
        "id": 1, "name": "One-line win",
        "when": "Monday",
        "shape": "One sentence of what shipped or finally worked, one sentence of why it "
                 "mattered, no hashtags.",
        "example": "Spent 90 minutes on a date-format bug that turned out to be a two-digit "
                   "year. Fixed it, wrote the test first this time.",
    },
    {
        "id": 2, "name": "Screenshot and three bullets",
        "when": "any",
        "shape": "Image of real output (terminal, app, dashboard), then exactly three bullets: "
                 "what it does, what broke, what is next.",
        "example": "Terminal showing 41 pytest passes. Bullets: report totals by day; blank "
                   "prices were silently dropped; next is a CLI flag for the input path.",
    },
    {
        "id": 3, "name": "Before and after",
        "when": "Wednesday",
        "shape": "Two short blocks of your own code or two screenshots, and one sentence naming "
                 "the principle that changed.",
        "example": "Before: 40 lines of nested ifs. After: one dict lookup. The principle: data "
                   "instead of branching.",
    },
    {
        "id": 4, "name": "Bug post-mortem",
        "when": "Thursday",
        "shape": "Symptom, wrong hypothesis, actual cause, the check that would have caught it "
                 "in one minute.",
        "example": "Symptom: totals off by one row. Hypothesis: bad CSV. Cause: trailing blank "
                   "line counted as a row. Check: `csv.reader` length before and after.",
    },
    {
        "id": 5, "name": "Explain it back",
        "when": "Tuesday",
        "shape": "Explain one concept in 120 words to someone who has not studied it, then one "
                 "line on what you still cannot explain.",
        "example": "DNS is the phone book your browser calls before it can knock on any door. "
                   "Still fuzzy: how caching TTL is decided.",
    },
    {
        "id": 6, "name": "Concept plus diagram",
        "when": "Tuesday",
        "shape": "A hand-drawn or SVG diagram of a mechanism, three labels, one sentence of "
                 "insight the diagram makes obvious.",
        "example": "Request path: browser, resolver, TCP, TLS, app. The diagram makes plain that "
                   "four failures happen before your code runs.",
    },
    {
        "id": 7, "name": "Annotated snippet",
        "when": "Wednesday",
        "shape": "Under 15 lines of code, each comment explaining why, not what. One line on "
                 "what you would change with more time.",
        "example": "`def parse_row(...)` with comments on the validation order. With more time: a "
                   "proper error type instead of strings.",
    },
    {
        "id": 8, "name": "Weekly receipt",
        "when": "Friday",
        "shape": "Hours studied, what got finished, what slipped, one number that improved.",
        "example": "14 h. Finished lab 3 and the exam. Slipped: the reading for chapter 9. "
                   "Test count went 12 to 41.",
    },
    {
        "id": 9, "name": "Question to the network",
        "when": "any",
        "shape": "A specific question you genuinely cannot answer, with what you already tried.",
        "example": "Why does `pytest` collect my test twice when the file and the function share "
                   "a prefix? Tried renaming, read the docs on collection.",
    },
    {
        "id": 10, "name": "Tool note",
        "when": "any",
        "shape": "One tool, the exact command or setting, and the moment it saved you time.",
        "example": "`git switch -c` instead of `checkout -b`, because checkout does five things "
                   "and I only ever wanted one.",
    },
    {
        "id": 11, "name": "Numbers post",
        "when": "Friday",
        "shape": "Three numbers from your own work with one sentence each on what they mean.",
        "example": "69 pages written, 21 of labs, 41 tests. The ratio is the point: more test "
                   "code than prose this week.",
    },
    {
        "id": 12, "name": "Short essay",
        "when": "Friday",
        "shape": "250–400 words on one idea you changed your mind about, with the moment it "
                 "changed.",
        "example": "I thought tests were for proving code works. They are for proving it still "
                   "works after I touch it.",
    },
]

RHYTHM = [
    ("Monday", "Proof of work", "1, 2 or 11", "A win from last week, stated plainly."),
    ("Tuesday", "Teach one thing", "5 or 6", "Explain the concept you studied on Monday."),
    ("Wednesday", "Build in public", "3, 7 or 2", "Show the code or the screen, not the plan."),
    ("Thursday", "Failure and repair", "4 or 9", "The bug, the wrong guess, the fix."),
    ("Friday", "Receipt", "8, 11 or 12", "Hours, numbers, and what slipped."),
]

PROMPTS: list[tuple[str, str]] = [
    # --- proof of work (1–25) -------------------------------------------------
    ("proof", "Post the first thing you got running this week and the exact error that came before it."),
    ("proof", "Show a terminal screenshot with a command you did not understand a month ago."),
    ("proof", "Paste the smallest commit you are proud of and say why it is small."),
    ("proof", "Show a test that used to fail and now passes, with the diff that fixed it."),
    ("proof", "Show the file tree of a project you finished and name the file you are least sure about."),
    ("proof", "Post the README of your latest lab and ask one person to follow it cold."),
    ("proof", "Show the output of `git log --oneline` for one course and pick the commit that taught you most."),
    ("proof", "Post a screenshot of a deployed page you built, with the URL and what is still broken."),
    ("proof", "Show one query you wrote that returns something a spreadsheet could not."),
    ("proof", "Post the before/after of your project folder after you learned to name things properly."),
    ("proof", "Show the one config file you now understand: open it and annotate three lines."),
    ("proof", "Post a diagram of your own system, then list the two boxes you cannot yet explain."),
    ("proof", "Show the error message that scared you most this month and how you read it now."),
    ("proof", "Post the lab rubric you scored yourself against, with your honest per-line score."),
    ("proof", "Show a commit that deletes more than it adds, and defend the deletion."),
    ("proof", "Post the first pull request you opened on your own repository, even if you merged it alone."),
    ("proof", "Show one piece of output you can now explain line by line that used to be magic."),
    ("proof", "Post the smallest working version of something you over-built first."),
    ("proof", "Show your notes for one chapter, photographed, and the one page you keep returning to."),
    ("proof", "Post the command you typed 20 times this week and the alias you made instead."),
    ("proof", "Show a chart you generated from your own data, with the axis label you forgot the first time."),
    ("proof", "Post the test suite summary and the one test you do not trust yet."),
    ("proof", "Show a UI you built at 320 px wide and say what broke."),
    ("proof", "Post a deployed endpoint and the exact curl command that calls it."),
    ("proof", "Show the one artefact from this term a stranger could use without your help."),

    # --- learning log (26–50) -------------------------------------------------
    ("log", "Name the concept from this week you could not explain to a friend, and what you tried."),
    ("log", "List three things you believed on Monday that you no longer believe."),
    ("log", "Post your study plan for the week and what actually happened to it."),
    ("log", "Describe the moment a topic clicked, and what the explanation before it got wrong."),
    ("log", "Post the question you were embarrassed to ask, and the answer you found."),
    ("log", "List the five commands you use every day and the one you avoid."),
    ("log", "Post your notes on one paper or chapter, compressed to five bullets."),
    ("log", "Name a tutorial that wasted your time and what it skipped."),
    ("log", "Post the syllabus for your current course and where you actually are in it."),
    ("log", "Describe how you take notes, with a photo, and what you would change."),
    ("log", "Post the hour count for last week and what the hours bought you."),
    ("log", "Name one thing you learned twice because you did not write it down."),
    ("log", "Post the resource that finally made a hard topic land: book, video, or docs page."),
    ("log", "Describe a day that went badly and the smallest change for tomorrow."),
    ("log", "Post the difference between what the course says you should know and what you can do."),
    ("log", "List four terms you can now define without looking them up, and one you still cannot."),
    ("log", "Describe how you debug when you are tired, honestly."),
    ("log", "Post the thing you fixed by reading the error message instead of searching it."),
    ("log", "Name a habit you dropped this month and whether it helped."),
    ("log", "Post your weekly review template, filled in."),
    ("log", "Describe the last time you were completely stuck and the exact step that unstuck you."),
    ("log", "Post a photo of your desk and the two things on it that earn their space."),
    ("log", "Name the course topic you would teach first if you ran the programme."),
    ("log", "Describe what you do in the first ten minutes of a study session."),
    ("log", "Post a list of the five things you now know you do not know."),

    # --- teach one thing (51–75) ---------------------------------------------
    ("teach", "Explain what happens between typing a URL and seeing a page, in seven sentences."),
    ("teach", "Explain the difference between a process and a thread using something in your kitchen."),
    ("teach", "Explain why `git commit` is local and `git push` is not, and why that matters."),
    ("teach", "Explain a Python list versus a set with a timing example you ran yourself."),
    ("teach", "Explain what a foreign key prevents, with a broken table as the example."),
    ("teach", "Explain HTTP status codes by grouping them into four stories."),
    ("teach", "Explain what a virtual environment isolates, using two projects that need different versions."),
    ("teach", "Explain TCP handshake in three lines and why the third line exists."),
    ("teach", "Explain what an index does to a query, and what it costs on writes."),
    ("teach", "Explain the difference between authentication and authorisation with one concrete bug each."),
    ("teach", "Explain why floating point money is a mistake, with the number that proves it."),
    ("teach", "Explain recursion with one function that terminates and one that does not."),
    ("teach", "Explain what a race condition is, using two people editing one document."),
    ("teach", "Explain caching in one sentence, then name the hardest part: invalidation."),
    ("teach", "Explain what an API actually is, without the word interface."),
    ("teach", "Explain idempotency using a retried payment."),
    ("teach", "Explain what a container shares with the host and what it does not."),
    ("teach", "Explain why tests should not touch the network, and what to do instead."),
    ("teach", "Explain the difference between a stack and a queue with two real queues."),
    ("teach", "Explain what a schema migration is and what happens when it runs twice."),
    ("teach", "Explain the difference between latency and throughput with a supermarket till."),
    ("teach", "Explain what a promise or async function actually waits for."),
    ("teach", "Explain the CAP theorem using a bank balance and a network partition."),
    ("teach", "Explain what a vector embedding is, to someone who knows spreadsheets."),
    ("teach", "Explain how a prompt becomes tokens and why the bill is not per word."),

    # --- build in public (76–100) --------------------------------------------
    ("build", "Post the folder structure of your current project and what each folder is for."),
    ("build", "Show the one function you rewrote three times and the version you kept."),
    ("build", "Post your data model as a diagram, with the relationship you are unsure about."),
    ("build", "Show the API endpoint you just built and the request that breaks it."),
    ("build", "Post a screenshot of your editor with the lint warning you are ignoring, and why."),
    ("build", "Show how you seed your database for tests, in under ten lines."),
    ("build", "Post the slowest page or query you have, with the number and the next thing to try."),
    ("build", "Show a form you built and the three validation cases you handled."),
    ("build", "Post the error page you designed, and the sentence on it that helps a user."),
    ("build", "Show your deployment script or the five commands you run to ship."),
    ("build", "Post the log line that saved you, verbatim."),
    ("build", "Show a refactor as two diffs and name the smell that triggered it."),
    ("build", "Post your environment file with every secret replaced by a placeholder, and say why."),
    ("build", "Show the test that took longest to write and what it protects."),
    ("build", "Post a component you built and the accessibility fix you made after testing with a keyboard."),
    ("build", "Show your commit message style with three examples, and the rule behind it."),
    ("build", "Post the one dependency you added this month and what it replaced."),
    ("build", "Show a mock you built before the real integration, and where it lied to you."),
    ("build", "Post the CLI tool you wrote to stop repeating a manual step."),
    ("build", "Show a bug you found by reading your own code aloud."),
    ("build", "Post the chart of your build times, and the change that moved it."),
    ("build", "Show the smallest Dockerfile that works, annotated line by line."),
    ("build", "Post the dashboard tile you built and the decision it is meant to support."),
    ("build", "Show your rollback plan for a deployment, in five steps."),
    ("build", "Post a feature you cut, and the reason it was the right cut."),

    # --- failure and repair (101–125) ---------------------------------------
    ("fail", "Post a bug you caused in your own project and the test you added afterwards."),
    ("fail", "Describe a wrong hypothesis you held for an hour, and the evidence that killed it."),
    ("fail", "Post the command that deleted something you needed, and how you recovered."),
    ("fail", "Show a merge conflict you resolved badly, and how you would resolve it now."),
    ("fail", "Describe a time the tests passed and the program was still wrong."),
    ("fail", "Post an error message you misread for a day, and the line that actually mattered."),
    ("fail", "Show a performance fix that made something else slower."),
    ("fail", "Describe a deployment that failed and what the logs said first."),
    ("fail", "Post a security mistake you made in a toy project: hardcoded key, open bucket, no auth."),
    ("fail", "Show a schema change that would have lost data, caught before it shipped."),
    ("fail", "Describe a time you copied code you did not understand, and what it cost."),
    ("fail", "Post the test you deleted because it tested the mock, not the code."),
    ("fail", "Show the moment you realised your data was wrong, not your code."),
    ("fail", "Describe a deadline you missed and what you would cut earlier next time."),
    ("fail", "Post a review comment you received that stung and was correct."),
    ("fail", "Show a config value you changed in production by accident, and the guard you added."),
    ("fail", "Describe a time you argued for the wrong design and changed your mind."),
    ("fail", "Post the smallest bug that took the longest to find, with the time split."),
    ("fail", "Show a broken build caused by a version pin, and the lock file that fixed it."),
    ("fail", "Describe a time you ignored a warning that later became an outage."),
    ("fail", "Post an estimate you gave and the real number, with the reason for the gap."),
    ("fail", "Show a UI bug only one browser had, and how you found it."),
    ("fail", "Describe a data migration you rehearsed on a copy first, and what the rehearsal caught."),
    ("fail", "Post the thing you would tell yourself at the start of this course."),
    ("fail", "Show a bug report you wrote badly, and the version a maintainer could act on."),

    # --- numbers, essays, people (126–150) ---------------------------------
    ("numbers", "Post your study hours by category for the month: video, building, reading, exams."),
    ("numbers", "Show your test count over four weeks as a single line of numbers."),
    ("numbers", "Post the number of commits per course and what the distribution says."),
    ("numbers", "Show the size of your largest file and the plan to split it."),
    ("numbers", "Post how many hours you spent stuck versus building, honestly estimated."),
    ("numbers", "Show the percentage of your course work that is deployed versus local."),
    ("numbers", "Post your lab scores against the rubric, all of them, including the low one."),
    ("numbers", "Show the one metric you track that is not hours or lines of code."),
    ("essay", "Argue that tutorials are useful, then name the exact point where they stop being useful."),
    ("essay", "Describe what 'forward deployed' means to you now, versus when you started."),
    ("essay", "Argue against your own favourite tool, in 200 words."),
    ("essay", "Explain why you are learning in public, and what you will not post."),
    ("essay", "Describe the difference between finishing a course and being able to do the job."),
    ("essay", "Argue that the hardest part of engineering is writing, not maths."),
    ("essay", "Describe a time you chose the boring solution and were right."),
    ("essay", "Explain what you would tell a beginner who has eight hours a week, not fifteen."),
    ("people", "Tag one person whose work helped you this month, and say specifically what they did."),
    ("people", "Ask for a code review of one file, with the link and what you want looked at."),
    ("people", "Summarise a conversation you had with a working engineer: one thing you kept."),
    ("people", "Post the question you would ask a hiring manager if you had one minute."),
    ("people", "Describe a mentor-shaped gap in your learning and how you are filling it."),
    ("people", "Share someone else's post with your own added context, not just a reshare."),
    ("people", "Post a thank-you to the maintainer of a tool you use daily, with the issue you filed."),
    ("people", "Ask for one piece of feedback on your portfolio, and name the part you are unsure about."),
    ("people", "Introduce yourself again, six months in: what you can do now that you could not then."),
]
