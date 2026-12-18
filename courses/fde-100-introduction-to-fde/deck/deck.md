# Introduction to Forward Deployed Engineering
!!! title

---

# Three weeks, one job
!!! section
> note: Set the frame: this is not a coding course yet. It is orientation, a mental model, and one small shipped thing.

---

# What the job is
- A software engineer who works **inside the customer's environment**
- Measured on whether the problem moved, not on lines written
- Four verbs: listen, build, deploy, teach
- The loop runs every two weeks, not every two quarters
> note: Ask the learner to name a task they have watched someone do badly. That story becomes their first post.

---

# The uncomfortable parts
- You will often be the only engineer in the room
- You will be blamed for things you did not cause
- You will have to say no, and say it well
- Non-engineers will read your output, your errors and your docs
> note: This slide exists to prevent the week-8 disillusionment. Name it now.

---

# A week of the work
- 6 h talking to people and watching them work
- 9 h writing code
- 5 h fighting time zones, scheduling, environments
- 4 h deploying and testing in their world
- 4 h writing docs, notes, a six-minute video
> note: Roughly a third of the week is not code. If that repels them, better to know now.

---

# Three questions that save a project
- Who does this today, and how long does it take them?
- What happens if this is wrong?
- Who owns it when I leave?
> note: These three questions are reused in FDE-325 and FDE-610.

---

# The machine
!!! section

---

# Three parts
- Processor: does the work, billions of steps a second
- Memory: holds what is live, fast, forgets on power-off
- Disk: remembers, thousands of times slower, thousands of times bigger
- Every operation moves bytes between these three
> note: The rule that makes performance intuitive: find the movement, not the CPU.

---

# Bits, bytes, and the 8 GB problem
- 8 bits = 1 byte = one character
- 4–8 GB of RAM is why Docker Desktop, a cluster and three databases cannot coexist
- Heavy labs run on free cloud machines from Term 4
- A 500 MB file loaded into a list will swap; stream it instead
> note: This is the constraint the whole programme is designed around.

---

# Files, processes, streams
- A file is bytes with a name; the extension is a convention
- A process is a program loaded into memory, with a PID
- stdin, stdout, stderr — errors do not belong in stdout
- Exit code 0 means success; anything else is failure
> note: Exit codes are how CI knows a test failed. Two sentences now saves confusion in Term 2.

---

# The network
!!! section

---

# Five moves
- DNS: name → IP address
- TCP: open a connection to a port
- TLS: agree a secret, verify the certificate
- HTTP: request and response
- Render: HTML → pixels
> note: Every bug they debug for three years sits in one of these five.

---

# Failure fingerprints
- Name not resolved: DNS, or a typo, or a captive portal
- Timeout, no response: firewall or a dead port
- Fast 401 vs 403: not authenticated vs not permitted
- 502: the proxy reached nothing behind it
- Page loads, placeholder shows: the application, not the network
> note: Make them say the fingerprint before the fix. Diagnosis first.

---

# The code
!!! section

---

# Three kinds of error
- Syntax: nothing ran; the caret is often one line late
- Runtime: valid code, impossible situation; read the traceback bottom-up
- Logic: no message, wrong answer; only a test or a hand calculation catches it
> note: The logic error is the one that ships. That is why Lab 3 has them write a test.

---

# The report loop
!!! code
```
rows = read_rows("orders.csv")
records, problems = [], []
for i, row in enumerate(rows, start=2):
    rec, problem = parse_row(row, i)
    if problem:
        problems.append(problem)
    else:
        records.append(rec)

for day, t in summarise(records).items():
    print(day, t["orders"], t["revenue"])
```
> note: Point at the three structural decisions: validate without crashing, report rejections, keep money out of display rounding.

---

# Three weeks
- Week 1: the job, the machine, Lab 1 — trace a request
- Week 2: networks, programs, Lab 2 — break it on purpose
- Week 3: Lab 3 — the orders report, public, with a test
- Fifteen hours a week, 7 of them video at most
> note: The rule: no video without the same-day build block.

---

# What good looks like at week 3
- Explains the loop without notes
- Describes five stages of a request, with a failure for each
- Reads a traceback and names the kind of error
- Has a public repository a stranger can run
> note: If any of these is missing, fix it before FDE-105. Everything later assumes publishing.

---

# The measure of the work
!!! quote
What changed for the person using it — not what you shipped.
