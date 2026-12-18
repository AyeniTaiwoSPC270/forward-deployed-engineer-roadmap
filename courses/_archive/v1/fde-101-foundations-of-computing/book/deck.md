!!! title

---

# Foundations

!!! section Weeks 7–8 · 1 credit

---

# Why this course exists

- Most people quit programming here
- They learn syntax before they learn what the machine does
- Then a container cannot reach a database and nothing in their head connects
- Two weeks to build the model everything else attaches to
> note: Set the expectation: this is 24 hours, not a computer science degree. It is
> the minimum viable mental model.

---

# Four parts inside every box

- CPU — executes, billions of instructions per second
- Memory — what is happening now, gone on power off
- Disk — what survives, thousands of times slower
- OS — shares all three and stops corruption
> note: Every performance complaint is about one of the four.

---

# A process is

- its own memory
- its own file handles
- its own ID
- started and killed by the OS
- invisible to every other process
> note: Two copies of one program are two processes. This becomes containers in
> FDE-210.

---

# Why a program hangs

- Waiting on the network — no timeout set
- Waiting on disk — a network drive that went away
- Waiting on a lock — somebody never released it
- Waiting on a human — a prompt nobody answers
- Almost never waiting on the CPU
> note: This is assignment A2 and the first question a customer asks you.

---

# Binary is not trivia

- One bit: current or no current
- Eight bits: one byte, 256 values
- Hex: four bits per character, so one byte is always two symbols
- 65 is A because a committee said so in 1963
- UTF-8: one to four bytes per character
> note: Encoding bugs are real production bugs — the csv that opens with Ã©.

---

# Files and permissions

!!! section Week 2

---

# A file is three things

- a name in a directory
- a set of bytes on disk
- metadata: owner, mode, timestamps
> note: A directory is a file that lists names — that is why paths are lookups.

---

# Read, write, execute

- 4 read · 2 write · 1 execute
- 755 — a directory you can enter, others cannot change
- 644 — a document everyone can read
- For a directory, x means "pass through"
- chmod +x does not make the script correct
> note: The two commands that end careers: chmod -R 777 and rm -rf.

---

# The path of a page

!!! section Week 3

---

# Six steps, in this order

- DNS turns a name into an address
- TCP opens the connection
- TLS encrypts it and proves who answered
- HTTP sends method, path, headers
- The server runs your code against a database
- The browser parses, lays out, paints
> note: Draw it on the board from memory while they name each step.

---

# Read the exchange

!!! code

- HTTP/1.1 200 OK
- Content-Type: text/html; charset=utf-8
- Cache-Control: max-age=3600
> note: Three things to check: method and path, status code, headers.

---

# Status codes as a diagnostic alphabet

- 200 fine · 301 moved
- 400 you sent nonsense · 401 who are you · 403 I know, and no
- 404 not there · 429 too fast · 500 their code threw
- Connection refused: nobody listening
- Timed out: a firewall ate it
> note: 401 versus 403 saves an hour of password resets.

---

# Null is not zero

- Missing data and zero are different facts
- A report that prints 0 for unknown is worse than one that refuses
- A timestamp without Z has invented a timezone
- "south" and "SOUTH" are two regions to a computer
> note: Every data bug in FDE-410 starts as one of these three.

---

# What you leave with

- A diagram you drew three times, improving each time
- A 600-word explainer a non-technical person can follow
- Notes from three real failed requests
- The vocabulary to argue with an IT team about a port
> note: That diagram is the seed of the portfolio artefact.

---

# Next

- FDE-110 — Programming I: Python, week 9
- Eight weeks, four credits, the language of the job
- Install Python 3.11+ before Monday
