# Reading code you did not write

> You will spend more of your career reading code than writing it. Most beginners never practise this, then freeze in week one of a job when handed a repository with 4,000 files.

## The wrong way

The wrong way is to open the first file and read from line one, trying to understand
everything. A real codebase has more detail than your memory can hold, so you lose the thread
by file three and conclude you are not smart enough. You are; the method is wrong.

The right way is to arrive with a question and leave when it is answered.

## A method that works

**1. Run it before you read it.** Find the README, follow the setup, get it running. A running
system tells you more in ten minutes than a thousand lines of reading. If it will not run,
that is your first bug, and fixing it teaches you the architecture.

**2. Find the entry point.** Every program has one: `main()` in Python, `package.json`'s
`scripts` for a Node project, a `Dockerfile`'s `CMD`, or a web framework's route table. Start
where execution starts, not where the file list starts.

**3. Follow one value end to end.** Pick a single thing — a username, an order ID, a price —
and trace it from where it enters to where it is stored or displayed. This gives you a
vertical slice of the system, which is worth more than a horizontal skim of every file.

**4. Read the tests.** Tests are the only documentation guaranteed to be true, because they
fail when they are not. A test named `test_rejects_negative_quantity` tells you a business
rule that no README mentions.

**5. Use the history.** `git log --oneline -- path/to/file` shows what changed and when. The
commit message for a strange line often explains it. `git blame` shows who wrote it and in
which commit; the surrounding diff is usually the answer to "why is this here".

**6. Change one thing and watch what happens.** Rename a function badly, add a `print`, break
a condition on purpose, run it, see what fails. This is faster than reasoning, because the
machine is honest.

:::box amber "The five-minute rule"
If you cannot answer your question in five minutes by reading, stop reading and start
experimenting. Add a print, run a test, comment a line out. Reading is for structure;
running is for truth.
:::

## A worked example

Here is a file you have never seen. Do not read it top to bottom; answer the question *what
does it do to a request it does not recognise?*

```python
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ROUTES = {
    "/health": lambda body: {"ok": True},
    "/echo": lambda body: {"you_sent": body},
}

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length else ""
        handler = ROUTES.get(self.path)
        if handler is None:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"no such route"}')
            return
        payload = json.dumps(handler(body)).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
```

Trace the path: `do_POST` reads the body, looks up `self.path` in `ROUTES`, and if the lookup
returns `None` sends `404` with a JSON error. Answer found in ninety seconds, without
understanding `BaseHTTPRequestHandler` at all.

Now the follow-up questions, each cheap to answer:

- What happens on a `GET`? Nothing is defined, so the base class answers `501`.
- What if `Content-Length` is missing? `length` is 0, body is empty, and `/echo` returns an
  empty string.
- What if the body is not UTF-8? `.decode` raises, the handler crashes, the client sees a
  dropped connection. That is a real bug in ten lines of learning code.

This is what reading code looks like in practice: a question, a path, an answer, a follow-up.

## Reading your own code from last week

The hardest repository to read is one you wrote a month ago. Mitigations, in order of value:

1. **A README that says how to run it** — three commands, and what success looks like.
2. **A test that proves it works** — so you can change things without fear.
3. **A `NOTES.md` with decisions** — "we reject rows with blank price because the accountant
   said they are always typos".
4. **Commit messages that explain why**, not what. "Fix bug" is useless; "reject blank price
   rows, accountant confirmed they are typos (ticket 41)" survives.

You are not writing for an employer yet. You are writing for the person who will maintain
this: you, in eight weeks, with no memory of today.

## Asking for help without wasting anyone's time

You will need help. The difference between a beginner who progresses and one who stalls is
usually how they ask.

A good question contains four things:

1. **What you expected.**
2. **What happened instead**, including the exact error text.
3. **What you already tried**, and what that ruled out.
4. **A minimal reproduction** — the smallest snippet that still shows the problem.

"There's an error" costs the helper ten minutes of guessing. The four-part question usually
gets an answer in one message, and often you solve it yourself while writing it down. That is
not a coincidence: rubber-ducking works because explaining forces you to check your
assumptions.

:::pullquote The bug is almost always in the thing you were sure about and did not check.
:::

## Exercises that build the skill

:::practice "Read three programs this week"
1. Pick three small Python projects from GitHub (under 300 lines, with tests). For each,
   answer in five lines: what is the entry point, how is data stored, what does it do when
   input is invalid, what would break first under load, and which file would you change to
   add a feature.
2. For one of them, run the test suite, then break one line of source and confirm a test
   fails. That proves the tests are real.
3. Write one paragraph describing the project to a non-technical person. If you cannot, you
   do not understand it yet.
:::

:::resources
WATCH | "How to read code" — any senior engineer walkthrough | https://www.youtube.com/results?search_query=how+to+read+code+senior+engineer | 20–30 min; watch how they navigate, not what they conclude
READ | The Missing Semester, lecture on debugging and profiling | https://missing.csail.mit.edu/ | The whole course is worth a weekend, but this lecture is the one for now
READ | Julia Evans, "How to get better at debugging" | https://jvns.ca/blog/2022/11/22/how-to-get-better-at-debugging/ | Ten minutes; adopt two of her habits
:::
